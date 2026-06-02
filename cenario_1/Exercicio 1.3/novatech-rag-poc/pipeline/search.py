"""
NovaTech RAG PoC — pipeline/search.py

Two entry points:

  search()                   — busca genérica com filtro opcional por versão
  search_with_version_guard()— detecta queries de frete e exclui PROC-042-v1
                               automaticamente para evitar multiplicadores
                               desatualizados chegarem ao LLM

Conversão de distância coseno → score:
  ChromaDB com hnsw:space=cosine retorna distâncias no intervalo [0, 2]
  onde 0 = vetores idênticos. Score = 1 - distance produz similaridade
  coseno no intervalo [-1, 1]; na prática, resultados semânticos relevantes
  ficam em [0.3, 1.0].
"""

import re

from sentence_transformers import SentenceTransformer
import chromadb

try:
    from config import CHROMA_DIR, COLLECTION_NAME, EMBEDDING_MODEL, PROC_042_V1_FONTE
except ImportError:
    from pipeline.config import CHROMA_DIR, COLLECTION_NAME, EMBEDDING_MODEL, PROC_042_V1_FONTE

# ---------------------------------------------------------------------------
# Lazy singletons — modelo e coleção carregados uma única vez por processo
# ---------------------------------------------------------------------------

_model: SentenceTransformer | None = None
_collection = None


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)
    return _model


def _get_collection():
    global _collection
    if _collection is None:
        client = chromadb.PersistentClient(path=str(CHROMA_DIR))
        _collection = client.get_collection(name=COLLECTION_NAME)
    return _collection


# ---------------------------------------------------------------------------
# Detecção de query de frete
# ---------------------------------------------------------------------------

# Palavras-chave que indicam query sobre cálculo de frete especial.
# "frete" cobre "calcular frete", "frete especial", "custo do frete".
# "multiplicador" e "tarifa" são específicos o suficiente para não gerar
# falsos positivos em queries sobre devolução ou SLA.
_FRETE_RE = re.compile(
    r'\b(frete|multiplicador|proc[.\-]?042|tarifa\s+base|fator\s+de\s+peso)\b',
    re.IGNORECASE,
)


def _is_frete_query(query: str) -> bool:
    return bool(_FRETE_RE.search(query))


# ---------------------------------------------------------------------------
# Funções públicas
# ---------------------------------------------------------------------------

def search(
    query: str,
    n_results: int = 5,
    version_filter: str | None = None,
) -> list[dict]:
    """
    Busca os N chunks mais similares à query no ChromaDB.

    Args:
        query:          Pergunta em linguagem natural.
        n_results:      Número máximo de resultados.
        version_filter: Se informado (ex: "v2"), restringe a busca a chunks
                        com esse valor no metadado `versao`.

    Returns:
        Lista de dicts ordenada por score decrescente:
            chunk_id  — identificador único do chunk
            texto     — conteúdo do chunk (com overlap prefix se houver)
            score     — similaridade coseno [−1, 1]; maior = mais similar
            metadata  — fonte, versao, secao
    """
    model = _get_model()
    collection = _get_collection()

    embedding = model.encode(query).tolist()

    query_kwargs: dict = {
        "query_embeddings": [embedding],
        "n_results": n_results,
        "include": ["documents", "distances", "metadatas"],
    }
    if version_filter is not None:
        query_kwargs["where"] = {"versao": version_filter}

    results = collection.query(**query_kwargs)

    return _build_results(
        results,
        version_guard_note=None,
    )


def search_with_version_guard(
    query: str,
    n_results: int = 5,
) -> list[dict]:
    """
    Busca com proteção automática de versão para queries de frete.

    Detecta se a query envolve cálculo de frete inspecionando palavras-chave
    (frete, multiplicador, tarifa base, proc-042). Se sim, exclui chunks da
    PROC-042-v1 para garantir que apenas os multiplicadores regionais da
    versão mais recente (v2, nov/2023) cheguem ao LLM.

    Em queries não relacionadas a frete, comporta-se como search() padrão.

    O campo `version_guard` em cada resultado informa se o filtro foi
    ativado e qual fonte foi excluída, para fins de rastreabilidade.
    """
    model = _get_model()
    collection = _get_collection()

    embedding = model.encode(query).tolist()
    is_frete = _is_frete_query(query)

    query_kwargs: dict = {
        "query_embeddings": [embedding],
        "n_results": n_results,
        "include": ["documents", "distances", "metadatas"],
    }

    if is_frete:
        # Exclui a fonte v1 da PROC-042; todos os outros documentos passam.
        query_kwargs["where"] = {"fonte": {"$ne": PROC_042_V1_FONTE}}
        guard_note = f"active — '{PROC_042_V1_FONTE}' excluded"
    else:
        guard_note = "inactive"

    results = collection.query(**query_kwargs)

    return _build_results(results, version_guard_note=guard_note)


# ---------------------------------------------------------------------------
# Helper interno
# ---------------------------------------------------------------------------

def _build_results(raw: dict, version_guard_note: str | None) -> list[dict]:
    """Transforma a resposta bruta do ChromaDB na lista de dicts de saída."""
    ids = raw["ids"][0]
    docs = raw["documents"][0]
    distances = raw["distances"][0]
    metadatas = raw["metadatas"][0]

    output = []
    for chunk_id, text, distance, meta in zip(ids, docs, distances, metadatas):
        entry: dict = {
            "chunk_id": chunk_id,
            "texto": text,
            "score": round(1.0 - distance, 4),
            "tokens": len(text) // 4,
            "metadata": {
                "fonte": meta.get("fonte"),
                "versao": meta.get("versao"),
                "secao": meta.get("secao"),
            },
        }
        if version_guard_note is not None:
            entry["version_guard"] = version_guard_note
        output.append(entry)

    return output


# ---------------------------------------------------------------------------
# CLI rápido para smoke-test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    TEST_QUERIES = [
        ("Qual o prazo de devolução de mercadorias?",          False),
        ("Como calcular frete especial para 600 kg para Manaus?", True),
        ("Qual o SLA de resolução para clientes Gold?",        False),
        ("Qual o multiplicador regional para o Nordeste?",     True),
    ]

    for query, expect_guard in TEST_QUERIES:
        print(f"\n{'=' * 65}")
        print(f"Query : {query}")
        print(f"Guard expected: {expect_guard} | detected: {_is_frete_query(query)}")
        print("-" * 65)

        results = search_with_version_guard(query, n_results=3)
        for r in results:
            guard = r.get("version_guard", "—")
            print(
                f"  [{r['score']:+.3f}] {r['chunk_id']}\n"
                f"           fonte={r['metadata']['fonte']}  "
                f"versao={r['metadata']['versao']}\n"
                f"           secao: {r['metadata']['secao']}\n"
                f"           guard: {guard}\n"
                f"           texto: {r['texto'][:110].replace(chr(10), ' ')}…"
            )
