"""
NovaTech RAG PoC — pipeline/prompt_builder.py

Monta o prompt completo (system + chunks + query) pronto para envio ao LLM.

Decisões de design:

  Orçamento de tokens (6.000):
    Sistema prompt + cabeçalhos estruturais + chunks + query.
    Chunks de menor score são descartados primeiro quando o orçamento
    estoura. Estimativa: len(texto) // 4.

  Ordenação sandwich (lost-in-the-middle):
    LLMs têm atenção mais alta no início e no fim do contexto.
    Ordenação: [rank-0, rank-2, rank-4, ..., rank-3, rank-1]
    — o chunk mais relevante vai na posição 0 e o segundo mais relevante
    vai na última posição, com os demais preenchendo o meio.

  Detecção de conflito de versões:
    Verifica se chunks de fontes distintas da mesma família de documentos
    aparecem com versões diferentes (ex: PROC-042-v1 e PROC-042-v2).
    Se detectado, injeta um aviso explícito antes dos chunks para que
    o LLM aplique a hierarquia de precedência do system prompt.
"""

import re
from pathlib import Path

# ---------------------------------------------------------------------------
# System prompt
# ---------------------------------------------------------------------------

_SYSTEM_PROMPT_PATH = Path(__file__).parent / "system_prompt.txt"
_SYSTEM_PROMPT: str = _SYSTEM_PROMPT_PATH.read_text(encoding="utf-8").strip()

# ---------------------------------------------------------------------------
# Constantes de orçamento
# ---------------------------------------------------------------------------

TOKEN_BUDGET = 6_000

# Tokens reservados para estrutura fixa do prompt
_SYSTEM_TOKENS: int = len(_SYSTEM_PROMPT) // 4
_STRUCTURAL_TOKENS: int = 80   # cabeçalhos de seção + separadores


def _estimate_tokens(text: str) -> int:
    return len(text) // 4


# ---------------------------------------------------------------------------
# Seleção de chunks dentro do orçamento
# ---------------------------------------------------------------------------

def _fit_to_budget(chunks: list[dict], query: str) -> tuple[list[dict], list[dict]]:
    """
    Retorna (selecionados, descartados).

    Itera pelos chunks em ordem decrescente de score (já esperada na entrada)
    e inclui cada um enquanto o orçamento de tokens disponível para chunks
    não for excedido. Chunks que não cabem são descartados.
    """
    query_tokens = _estimate_tokens(query)
    chunk_budget = TOKEN_BUDGET - _SYSTEM_TOKENS - _STRUCTURAL_TOKENS - query_tokens

    selected, discarded = [], []
    used = 0

    for c in chunks:
        t = c.get("tokens", _estimate_tokens(c["texto"]))
        if used + t <= chunk_budget:
            selected.append(c)
            used += t
        else:
            discarded.append(c)

    return selected, discarded


# ---------------------------------------------------------------------------
# Ordenação sandwich
# ---------------------------------------------------------------------------

def _sandwich_order(chunks: list[dict]) -> list[dict]:
    """
    Reordena chunks para mitigar o efeito lost-in-the-middle.

    Entrada: chunks ordenados por score decrescente (rank 0 = melhor).
    Saída:   [rank-0, rank-2, rank-4, ..., rank-3, rank-1]

    Os dois chunks de maior relevância ficam nas posições de maior atenção
    do LLM (início e fim); os demais ocupam o meio em ordem crescente de
    relevância.

    Com 5 chunks [A, B, C, D, E]:
      resultado → [A, C, E, D, B]   (A e B nos extremos)
    """
    if len(chunks) <= 2:
        return list(chunks)

    start, end = [], []
    for i, chunk in enumerate(chunks):
        if i % 2 == 0:
            start.append(chunk)
        else:
            end.append(chunk)

    return start + list(reversed(end))


# ---------------------------------------------------------------------------
# Detecção de conflito de versões
# ---------------------------------------------------------------------------

def _detect_version_conflict(chunks: list[dict]) -> str | None:
    """
    Detecta quando chunks de versões distintas da mesma família de
    documentos estão presentes no conjunto.

    Estratégia: extrai o código do documento (ex: "PROC-042", "POL-001",
    "SLA-2024") como chave de família. Isso é robusto ao fato de a versão
    aparecer em posições diferentes nos nomes de arquivo — ex:
      PROC-042-frete-especial-v1   →  família "PROC-042"
      PROC-042-v2-frete-especial-…  →  família "PROC-042"

    Retorna um aviso formatado pronto para inserção no prompt, ou None
    se não houver conflito.
    """
    from collections import defaultdict

    # Extrai o código do documento: sequência LETRAS-DÍGITOS no início da fonte.
    # Cobre "PROC-042", "POL-001", "SLA-2024". Para fontes sem esse padrão
    # (ex: "FAQ-atendimento") usa o próprio nome como família.
    _doc_code_re = re.compile(r'^([A-Z]+-\d+)', re.IGNORECASE)

    def _family(fonte: str) -> str:
        m = _doc_code_re.match(fonte)
        return m.group(1).upper() if m else fonte

    families: dict[str, dict] = defaultdict(lambda: {"fontes": set(), "versoes": set()})

    for c in chunks:
        fonte = c["metadata"].get("fonte", "")
        versao = c["metadata"].get("versao", "unknown")
        base = _family(fonte)
        families[base]["fontes"].add(fonte)
        families[base]["versoes"].add(versao)

    conflicts = []
    for base, info in families.items():
        if len(info["versoes"]) > 1:
            versoes_str = " e ".join(sorted(info["versoes"]))
            fontes_str = ", ".join(sorted(info["fontes"]))
            conflicts.append(
                f"· {base}: versões {versoes_str} presentes "
                f"({fontes_str})"
            )

    if not conflicts:
        return None

    lines = ["⚠️  CONFLITO DE VERSÕES DETECTADO nos chunks abaixo:"]
    lines.extend(conflicts)
    lines.append(
        "Aplique a hierarquia do system prompt: versão mais recente tem "
        "prioridade. Se o chamado foi aberto antes de 01/12/2023 e ainda "
        "está em processamento, verifique se a versão anterior se aplica "
        "(conforme PROC-042-v2, seção 5)."
    )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Formatação de cada chunk no prompt
# ---------------------------------------------------------------------------

def _format_chunk(chunk: dict, position: int, total: int) -> str:
    meta = chunk["metadata"]
    score = chunk["score"]
    fonte = meta.get("fonte", "desconhecido")
    versao = meta.get("versao", "?")
    secao = meta.get("secao", "?")
    chunk_id = chunk["chunk_id"]
    tokens = chunk.get("tokens", _estimate_tokens(chunk["texto"]))

    header = (
        f"--- [CHUNK {position}/{total} | score: {score:.3f} | ~{tokens} tokens] ---\n"
        f"Fonte: {fonte} | Versão: {versao} | Seção: {secao}\n"
        f"ID: {chunk_id}"
    )
    return f"{header}\n\n{chunk['texto']}"


# ---------------------------------------------------------------------------
# Função pública principal
# ---------------------------------------------------------------------------

def build_prompt(query: str, chunks: list[dict]) -> str:
    """
    Monta o prompt completo para envio ao LLM.

    Etapas:
      1. Garante que chunks estão ordenados por score decrescente.
      2. Descarta chunks de menor score que estourariam o orçamento de 6.000 tokens.
      3. Detecta conflito de versões nos chunks selecionados.
      4. Reordena em padrão sandwich (melhor no início e no fim).
      5. Formata prompt na estrutura: SYSTEM / DOCUMENTAÇÃO / PERGUNTA.

    Args:
        query:  Pergunta do atendente em linguagem natural.
        chunks: Lista de dicts retornada por search() ou
                search_with_version_guard(). Campos obrigatórios por chunk:
                chunk_id, texto, score, metadata (fonte, versao, secao).
                O campo `tokens` é lido se presente; caso contrário é estimado.

    Returns:
        String do prompt completo pronta para envio à API do LLM.
    """
    if not chunks:
        return _build_empty_prompt(query)

    # 1. Ordenar por score decrescente
    ranked = sorted(chunks, key=lambda c: c["score"], reverse=True)

    # 2. Selecionar chunks dentro do orçamento
    selected, discarded = _fit_to_budget(ranked, query)

    if not selected:
        return _build_empty_prompt(query)

    # 3. Detectar conflito de versões (antes de reordenar — lógica independe da ordem)
    conflict_warning = _detect_version_conflict(selected)

    # 4. Reordenar em sandwich
    ordered = _sandwich_order(selected)

    # 5. Formatar seção de documentação
    doc_section_parts = []

    if discarded:
        discarded_scores = ", ".join(f"{c['score']:.3f}" for c in discarded)
        doc_section_parts.append(
            f"[{len(discarded)} chunk(s) descartado(s) por orçamento de tokens — "
            f"scores descartados: {discarded_scores}]"
        )

    if conflict_warning:
        doc_section_parts.append(conflict_warning)

    total = len(ordered)
    for pos, chunk in enumerate(ordered, start=1):
        doc_section_parts.append(_format_chunk(chunk, pos, total))

    doc_section = "\n\n".join(doc_section_parts)

    # 6. Montar prompt final
    prompt = (
        f"[SYSTEM PROMPT]\n"
        f"{_SYSTEM_PROMPT}\n\n"
        f"[DOCUMENTAÇÃO RECUPERADA]\n"
        f"{doc_section}\n\n"
        f"[PERGUNTA DO ATENDENTE]\n"
        f"{query}"
    )

    return prompt


def _build_empty_prompt(query: str) -> str:
    """Prompt para quando nenhum chunk foi recuperado ou todos foram descartados."""
    return (
        f"[SYSTEM PROMPT]\n"
        f"{_SYSTEM_PROMPT}\n\n"
        f"[DOCUMENTAÇÃO RECUPERADA]\n"
        f"[Nenhum chunk recuperado para esta consulta.]\n\n"
        f"[PERGUNTA DO ATENDENTE]\n"
        f"{query}"
    )


# ---------------------------------------------------------------------------
# Utilitário de diagnóstico
# ---------------------------------------------------------------------------

def budget_report(query: str, chunks: list[dict]) -> dict:
    """
    Retorna um dict com a análise do orçamento de tokens sem montar o prompt.
    Útil para debug e testes.
    """
    ranked = sorted(chunks, key=lambda c: c["score"], reverse=True)
    selected, discarded = _fit_to_budget(ranked, query)

    system_tokens = _SYSTEM_TOKENS
    query_tokens = _estimate_tokens(query)
    chunk_tokens = sum(c.get("tokens", _estimate_tokens(c["texto"])) for c in selected)
    total_used = system_tokens + _STRUCTURAL_TOKENS + chunk_tokens + query_tokens

    return {
        "token_budget": TOKEN_BUDGET,
        "system_tokens": system_tokens,
        "query_tokens": query_tokens,
        "structural_tokens": _STRUCTURAL_TOKENS,
        "chunk_tokens": chunk_tokens,
        "total_estimated": total_used,
        "headroom": TOKEN_BUDGET - total_used,
        "chunks_selected": len(selected),
        "chunks_discarded": len(discarded),
        "conflict_detected": _detect_version_conflict(selected) is not None,
    }


# ---------------------------------------------------------------------------
# CLI para smoke-test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Chunks sintéticos para testar sem depender do ChromaDB
    FAKE_CHUNKS = [
        {
            "chunk_id": "PROC-042-frete-especial-v1-21-multiplicadores-regionais-3",
            "texto": "#### 2.1. Multiplicadores regionais\n\n| Região | Multiplicador |\n|--------|-------------- |\n| Sul | 1.2 |\n| Sudeste | 1.0 |\n| Norte | 1.6 |",
            "score": 0.721,
            "tokens": 40,
            "metadata": {"fonte": "PROC-042-frete-especial-v1", "versao": "v1", "secao": "2.1. Multiplicadores regionais"},
        },
        {
            "chunk_id": "PROC-042-v2-frete-especial-revisado-21-multiplicadores-regionais-atualizados-3",
            "texto": "#### 2.1. Multiplicadores regionais (atualizados em novembro/2023)\n\n| Região | Multiplicador |\n|--------|-------------- |\n| Sul | 1.3 |\n| Sudeste | 1.1 |\n| Norte | 1.8 |",
            "score": 0.874,
            "tokens": 45,
            "metadata": {"fonte": "PROC-042-v2-frete-especial-revisado", "versao": "v2", "secao": "2.1. Multiplicadores regionais (atualizados em novembro/2023)"},
        },
        {
            "chunk_id": "PROC-042-v2-frete-especial-revisado-2-formula-de-calculo-2",
            "texto": "### 2. Fórmula de cálculo\n\nValor do frete = Valor base × Multiplicador regional × Fator de peso\n\nFator de peso: 1.0 (500–1000kg); 1.15 (1001–3000kg); 1.4 (>3000kg).",
            "score": 0.802,
            "tokens": 55,
            "metadata": {"fonte": "PROC-042-v2-frete-especial-revisado", "versao": "v2", "secao": "2. Fórmula de cálculo"},
        },
    ]

    QUERY = "Qual o multiplicador regional para o Norte para carga de 600kg?"

    print("=== BUDGET REPORT ===")
    report = budget_report(QUERY, FAKE_CHUNKS)
    for k, v in report.items():
        print(f"  {k}: {v}")

    print("\n\n=== PROMPT COMPLETO ===\n")
    prompt = build_prompt(QUERY, FAKE_CHUNKS)
    # Mostra apenas início + fim para não poluir o terminal
    lines = prompt.splitlines()
    preview = lines[:20] + ["...(truncado)..."] + lines[-10:]
    print("\n".join(preview))
