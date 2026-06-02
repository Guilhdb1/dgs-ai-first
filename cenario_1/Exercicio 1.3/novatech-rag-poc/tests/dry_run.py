"""Quick dry-run to verify chunking without running the full embedding pipeline."""
import re
import unicodedata
from pathlib import Path

OVERLAP_TOKENS = 50
DOCS_DIR = Path(__file__).parent.parent / "docs"


def extract_version(content: str, filename: str) -> str:
    match = re.search(r'\*\*Vers.o:\*\*\s*(v?\d[\w.]*)', content, re.IGNORECASE)
    if match:
        raw = match.group(1)
        if re.match(r'^20\d{2}', raw):
            return raw[:4]
        if re.match(r'^\d+\.\d+', raw):
            return f"v{raw.split('.')[0]}"
        return raw.lower()
    fn = re.search(r'-v(\d+)', filename, re.IGNORECASE)
    if fn:
        return f"v{fn.group(1)}"
    yr = re.search(r'(20\d{2})', filename)
    if yr:
        return yr.group(1)
    return "unknown"


def slugify(text: str) -> str:
    text = unicodedata.normalize('NFD', text.lower())
    text = ''.join(c for c in text if unicodedata.category(c) != 'Mn')
    text = re.sub(r'[^\w\s]', '', text)
    return re.sub(r'\s+', '-', text.strip())[:40]


def overlap_prefix(text: str, n: int) -> str:
    tokens = text.split()
    return ' '.join(tokens[-n:]) if len(tokens) > n else text


def chunk_document(filepath: Path) -> list[dict]:
    content = filepath.read_text(encoding='utf-8')
    fonte = filepath.stem
    version = extract_version(content, filepath.name)
    header_re = re.compile(r'^(#{2,4})\s+(.+)$', re.MULTILINE)
    boundaries = [
        (m.start(), m.group(1), m.group(2).strip())
        for m in header_re.finditer(content)
    ]
    boundaries.append((len(content), None, None))
    raw = []
    for i, (start, level, title) in enumerate(boundaries[:-1]):
        end = boundaries[i + 1][0]
        raw.append((level, title, content[start:end].strip()))
    chunks = []
    prev_body = ''
    for idx, (level, title, body) in enumerate(raw):
        prefix = overlap_prefix(prev_body, OVERLAP_TOKENS)
        text = (prefix + '\n\n' + body).strip() if prefix else body
        chunks.append({
            'id': f"{fonte}-{slugify(title)}-{idx}",
            'versao': version,
            'level': level,
            'secao': title,
            'tokens': len(text.split()),
        })
        prev_body = body
    return chunks


if __name__ == '__main__':
    for f in sorted(DOCS_DIR.glob("*.md")):
        chunks = chunk_document(f)
        ver = chunks[0]['versao'] if chunks else '?'
        print(f"\n{f.name}  (versao={ver})")
        for c in chunks:
            print(f"  {c['level']} | {c['secao'][:55]:<55} | ~{c['tokens']:>4} tok | {c['id']}")
    print(f"\nTotal docs: {len(list(DOCS_DIR.glob('*.md')))}")
