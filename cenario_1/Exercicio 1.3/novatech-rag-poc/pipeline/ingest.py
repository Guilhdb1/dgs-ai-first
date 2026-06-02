"""
NovaTech RAG PoC — pipeline/ingest.py

Estratégia de chunking: semântico por seção (headers ## / ### / ####)

Cada header de qualquer nível marca o início de um chunk independente.
Isso preserva a coesão temática de cada seção (fórmulas, tabelas, regras
ficam inteiras) e evita que o retrieval receba fragmentos sem contexto.

Overlap: os últimos 50 tokens do chunk anterior são prefixados ao chunk
seguinte para manter continuidade quando uma seção referencia a anterior
(ex.: "conforme seção 2.1").

Versão: extraída do campo **Versão:** no cabeçalho do documento; fallback
para o nome do arquivo (-v1, -v2, ano). Metadado crítico para filtrar
PROC-042-v1 vs v2 no retrieval sem misturar multiplicadores distintos.
"""

import re
import unicodedata
from pathlib import Path

from sentence_transformers import SentenceTransformer
import chromadb

try:
    from config import DOCS_DIR, CHROMA_DIR, COLLECTION_NAME, EMBEDDING_MODEL, OVERLAP_TOKENS
except ImportError:
    from pipeline.config import DOCS_DIR, CHROMA_DIR, COLLECTION_NAME, EMBEDDING_MODEL, OVERLAP_TOKENS

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def extract_version(content: str, filename: str) -> str:
    """
    Extract document version from content first, then filename.
    Handles: "1.0" -> "v1", "2024.1" -> "2024", "v2" -> "v2".
    Skips non-version values like "Não controlada".
    """
    # Only match numeric-looking version values (e.g. "1.0", "2024.1", "v2").
    # The Portuguese "Versão" has ã — use a broad char class to handle both encodings.
    match = re.search(r'\*\*Vers.o:\*\*\s*(v?\d[\w.]*)', content, re.IGNORECASE)
    if match:
        raw = match.group(1)
        # Four-digit year prefix → return just the year
        if re.match(r'^20\d{2}', raw):
            return raw[:4]
        # Numeric like "1.0" or "3.1" → "v<major>"
        if re.match(r'^\d+\.\d+', raw):
            return f"v{raw.split('.')[0]}"
        # Already in "v1" form
        return raw.lower()

    # Fallback: -v1 / -v2 in filename
    fn_match = re.search(r'-v(\d+)', filename, re.IGNORECASE)
    if fn_match:
        return f"v{fn_match.group(1)}"

    # Fallback: four-digit year in filename
    year_match = re.search(r'(20\d{2})', filename)
    if year_match:
        return year_match.group(1)

    return "unknown"


def slugify(text: str) -> str:
    """Convert section title to an ASCII-safe slug (max 40 chars)."""
    # Decompose unicode, strip combining marks (e.g. ã → a, ç → c)
    text = unicodedata.normalize('NFD', text.lower())
    text = ''.join(c for c in text if unicodedata.category(c) != 'Mn')
    text = re.sub(r'[^\w\s]', '', text)
    text = re.sub(r'\s+', '-', text.strip())
    return text[:40]


def overlap_prefix(text: str, n_tokens: int) -> str:
    """Return approximately the last n_tokens whitespace-split tokens of text."""
    tokens = text.split()
    return ' '.join(tokens[-n_tokens:]) if len(tokens) > n_tokens else text


# ---------------------------------------------------------------------------
# Chunking
# ---------------------------------------------------------------------------

def chunk_document(filepath: Path) -> list[dict]:
    """
    Split one markdown file into semantic chunks by section headers.

    Returns a list of dicts with keys:
        id        — "FONTE-SECAO-INDEX"
        text      — chunk body (with overlap prefix from previous chunk)
        metadata  — fonte, versao, secao, nivel_header, filename
    """
    content = filepath.read_text(encoding="utf-8")
    fonte = filepath.stem
    version = extract_version(content, filepath.name)

    # Collect all header positions: level, title, char offset
    header_re = re.compile(r"^(#{2,4})\s+(.+)$", re.MULTILINE)
    boundaries = [
        (m.start(), m.group(1), m.group(2).strip())
        for m in header_re.finditer(content)
    ]

    if not boundaries:
        # No headers — index the whole file as a single chunk
        return [{
            "id": f"{fonte}-document-0",
            "text": content.strip(),
            "metadata": {
                "fonte": fonte,
                "versao": version,
                "secao": fonte,
                "nivel_header": "##",
                "filename": filepath.name,
            },
        }]

    # Sentinel: end of file
    boundaries.append((len(content), None, None))

    raw_sections: list[tuple[str, str, str]] = []
    for i, (start, level, title) in enumerate(boundaries[:-1]):
        end = boundaries[i + 1][0]
        body = content[start:end].strip()
        raw_sections.append((level, title, body))

    # Build chunks with 50-token overlap from previous section body
    chunks: list[dict] = []
    prev_body = ""

    for idx, (level, title, body) in enumerate(raw_sections):
        prefix = overlap_prefix(prev_body, OVERLAP_TOKENS)
        text = (prefix + "\n\n" + body).strip() if prefix else body

        chunk_id = f"{fonte}-{slugify(title)}-{idx}"

        chunks.append({
            "id": chunk_id,
            "text": text,
            "metadata": {
                "fonte": fonte,
                "versao": version,
                "secao": title,
                "nivel_header": level,
                "filename": filepath.name,
            },
        })
        prev_body = body

    return chunks


# ---------------------------------------------------------------------------
# Main ingestion
# ---------------------------------------------------------------------------

def ingest() -> None:
    print(f"Loading sentence-transformer model ({EMBEDDING_MODEL})...")
    model = SentenceTransformer(EMBEDDING_MODEL)

    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Connecting to ChromaDB at {CHROMA_DIR} ...")
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )

    md_files = sorted(DOCS_DIR.glob("*.md"))
    if not md_files:
        raise FileNotFoundError(f"No .md files found in {DOCS_DIR}")

    print(f"\nIndexing {len(md_files)} document(s):\n")
    all_chunks: list[dict] = []

    for path in md_files:
        chunks = chunk_document(path)
        ver = chunks[0]["metadata"]["versao"] if chunks else "n/a"
        print(f"  {path.name}")
        print(f"    versao={ver}  chunks={len(chunks)}")
        for c in chunks:
            print(f"    [{c['metadata']['nivel_header']}] {c['metadata']['secao'][:60]}")
        print()
        all_chunks.extend(chunks)

    print(f"Generating embeddings for {len(all_chunks)} chunks...")
    texts = [c["text"] for c in all_chunks]
    embeddings = model.encode(texts, show_progress_bar=True, batch_size=32)

    print("\nUpserting into ChromaDB...")
    collection.upsert(
        ids=[c["id"] for c in all_chunks],
        embeddings=embeddings.tolist(),
        documents=texts,
        metadatas=[c["metadata"] for c in all_chunks],
    )

    count = collection.count()
    print(f"\nDone. {count} chunks in collection '{COLLECTION_NAME}'.")
    print(f"Vector store: {CHROMA_DIR.resolve()}")


if __name__ == "__main__":
    ingest()
