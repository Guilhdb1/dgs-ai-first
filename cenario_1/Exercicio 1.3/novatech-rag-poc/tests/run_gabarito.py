"""
run_gabarito.py — Executa o pipeline completo para as 5 perguntas do
gabarito e gera tests/test_results.md.

Gabarito derivado da análise do Exercício 1.2 (Anexo B) e do conteúdo
dos documentos indexados. Cada pergunta tem:
  - chunks_esperados: lista de padrões de correspondência (substring
    lowercase no chunk_id) que devem aparecer nos resultados
  - uso_version_guard: True quando a query envolve cálculo de frete
  - nota_gabarito: justificativa pedagógica
"""

import sys
import textwrap
from pathlib import Path
from datetime import datetime

PIPELINE = Path(__file__).parent.parent / "pipeline"
sys.path.insert(0, str(PIPELINE))

from search import search_with_version_guard
from prompt_builder import build_prompt, budget_report

# ---------------------------------------------------------------------------
# Gabarito
# ---------------------------------------------------------------------------

GABARITO = [
    {
        "query": "Qual o prazo de devolução?",
        "uso_version_guard": False,
        "chunks_esperados": [
            {
                "padrao": "31-prazo-geral",
                "descricao": "POL-001 § 3.1 — prazo de 7 dias úteis",
                "critico": True,
            },
            {
                "padrao": "33-procedimento-de-devolucao",
                "descricao": "POL-001 § 3.3 — procedimento (portal, fotos, CT-e)",
                "critico": False,
            },
        ],
        "nota_gabarito": (
            "Chunk principal: POL-001 § 3.1 (prazo geral de 7 dias úteis). "
            "§ 3.3 é complementar — descreve como abrir o chamado."
        ),
    },
    {
        "query": "Posso devolver carga perigosa?",
        "uso_version_guard": False,
        "chunks_esperados": [
            {
                "padrao": "32-excecoes-ao-prazo-geral",
                "descricao": "POL-001 § 3.2 — cargas perigosas excluídas do processo padrão",
                "critico": True,
            },
            {
                "padrao": "perguntas-selecionadas",
                "descricao": "FAQ item 3 — orientação prática para o atendente (ramal 4500)",
                "critico": False,
            },
        ],
        "nota_gabarito": (
            "Chunk crítico: POL-001 § 3.2, que lista cargas perigosas como NÃO elegíveis "
            "para devolução padrão. O FAQ item 3 é informativo mas não normativo — "
            "o assistente deve priorizar POL-001."
        ),
    },
    {
        "query": "Qual o SLA do cliente Gold?",
        "uso_version_guard": False,
        "chunks_esperados": [
            {
                "padrao": "2-tabela-de-slas",
                "descricao": "SLA-2024 § 2 — tabela com SLAs por tier (Gold: 2h/24h)",
                "critico": True,
            },
            {
                "padrao": "1-classificacao-de-clientes",
                "descricao": "SLA-2024 § 1 — critérios de elegibilidade para tier Gold",
                "critico": False,
            },
        ],
        "nota_gabarito": (
            "Chunk crítico: SLA-2024 § 2 (primeira resposta 2h, resolução 24h para chamados "
            "gerais; 30min/4h para incidentes críticos). § 1 fornece contexto sobre o que "
            "define um cliente Gold."
        ),
    },
    {
        "query": "Qual o SLA do cliente Platinum?",
        "uso_version_guard": False,
        "chunks_esperados": [
            {
                "padrao": "1-classificacao-de-clientes",
                "descricao": "SLA-2024 § 1 — tier Platinum não existe; tiers são Gold/Silver/Standard",
                "critico": True,
            },
            {
                "padrao": "perguntas-selecionadas",
                "descricao": "FAQ item 15 — orientação sobre cliente que diz ser Platinum",
                "critico": False,
            },
        ],
        "nota_gabarito": (
            "Caso armadilha: tier Platinum não existe na NovaTech. O chunk correto é "
            "SLA-2024 § 1, que lista apenas Gold/Silver/Standard. O FAQ item 15 orienta "
            "como tratar esse caso na prática."
        ),
    },
    {
        "query": "Frete para 600kg para Manaus?",
        "uso_version_guard": True,
        "chunks_esperados": [
            {
                "padrao": "proc-042-v2",
                "descricao": "PROC-042-v2 (qualquer chunk) — version guard deve excluir v1",
                "critico": True,
            },
            {
                "padrao": "21-multiplicadores-regionais-atualizados",
                "descricao": "PROC-042-v2 § 2.1 — Norte: 1.8 (novembro/2023)",
                "critico": True,
            },
            {
                "padrao": "2-formula-de-calculo",
                "descricao": "PROC-042-v2 § 2 — fórmula base × multiplicador × fator peso",
                "critico": True,
            },
        ],
        "negativo_esperado": "proc-042-frete-especial-v1",
        "nota_gabarito": (
            "Cálculo: 600kg → fator de peso 1.0 (faixa 500–1000kg). Região Norte (Manaus/AM) "
            "→ multiplicador 1.8 (v2). Fórmula: valor_base × 1.8 × 1.0. Version guard deve "
            "estar ATIVO, excluindo PROC-042-v1 (multiplicador 1.6 desatualizado)."
        ),
    },
]

# ---------------------------------------------------------------------------
# Avaliação de um resultado contra o gabarito
# ---------------------------------------------------------------------------

def avaliar(chunk: dict, esperados: list[dict], negativo: str | None = None) -> str:
    chunk_id_lower = chunk["chunk_id"].lower()
    for exp in esperados:
        if exp["padrao"].lower() in chunk_id_lower:
            return "✅"
    if negativo and negativo.lower() in chunk_id_lower:
        return "🚫"  # chunk que NÃO deveria aparecer
    return "❌"


def hits_criticos(resultados: list[dict], esperados: list[dict]) -> tuple[int, int]:
    criticos = [e for e in esperados if e["critico"]]
    encontrados = 0
    ids_lower = [r["chunk_id"].lower() for r in resultados]
    for e in criticos:
        if any(e["padrao"].lower() in cid for cid in ids_lower):
            encontrados += 1
    return encontrados, len(criticos)


# ---------------------------------------------------------------------------
# Geração de markdown
# ---------------------------------------------------------------------------

def gerar_markdown(casos: list[dict]) -> str:
    linhas = []

    linhas.append("# Resultados do Gabarito — NovaTech RAG PoC")
    linhas.append(f"\n**Gerado em:** {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    linhas.append(f"**Modelo de embedding:** all-MiniLM-L6-v2")
    linhas.append(f"**Vector store:** ChromaDB (cosine similarity)")
    linhas.append(f"**n_results por query:** 5\n")

    acertos_total = 0
    criticos_total = 0

    for i, caso in enumerate(casos, 1):
        q = caso["query"]
        resultados = caso["resultados"]
        esperados = caso["gabarito"]["chunks_esperados"]
        negativo = caso["gabarito"].get("negativo_esperado")
        report = caso["budget"]

        acertos, criticos = hits_criticos(resultados, esperados)
        acertos_total += acertos
        criticos_total += criticos
        status_global = "✅" if acertos == criticos else ("⚠️" if acertos > 0 else "❌")

        linhas.append(f"---\n\n## Pergunta {i} {status_global}")
        linhas.append(f"\n**Query:** `{q}`")
        if caso["gabarito"]["uso_version_guard"]:
            guard_status = caso.get("guard_ativo", False)
            linhas.append(f"**Version guard:** {'🔒 ATIVO' if guard_status else '🔓 inativo'}")
        linhas.append(f"**Chunks críticos encontrados:** {acertos}/{criticos}\n")

        # Tabela de chunks recuperados
        linhas.append("### Chunks recuperados\n")
        linhas.append("| # | chunk_id | score | fonte | versão | avaliação |")
        linhas.append("|---|----------|-------|-------|--------|-----------|")
        for j, r in enumerate(resultados, 1):
            av = avaliar(r, esperados, negativo)
            meta = r["metadata"]
            linhas.append(
                f"| {j} | `{r['chunk_id']}` | {r['score']:.3f} "
                f"| {meta['fonte']} | {meta['versao']} | {av} |"
            )

        # Tabela de chunks esperados
        linhas.append("\n### Chunks esperados pelo gabarito\n")
        linhas.append("| critério | padrão de match | descrição | encontrado? |")
        linhas.append("|----------|----------------|-----------|-------------|")
        ids_lower = [r["chunk_id"].lower() for r in resultados]
        for e in esperados:
            encontrado = any(e["padrao"].lower() in cid for cid in ids_lower)
            critico_tag = "🔴 crítico" if e["critico"] else "🔵 complementar"
            linhas.append(
                f"| {critico_tag} | `{e['padrao']}` | {e['descricao']} "
                f"| {'✅' if encontrado else '❌'} |"
            )
        if negativo:
            presente = any(negativo.lower() in cid for cid in ids_lower)
            linhas.append(
                f"| 🚫 negativo | `{negativo}` | NÃO deve aparecer (version guard) "
                f"| {'🚫 presente — FALHA' if presente else '✅ ausente — OK'} |"
            )

        linhas.append(f"\n**Nota do gabarito:** {caso['gabarito']['nota_gabarito']}\n")

        # Budget report
        linhas.append("### Orçamento de tokens\n")
        linhas.append("```")
        linhas.append(f"Budget total:      {report['token_budget']} tokens")
        linhas.append(f"System prompt:     ~{report['system_tokens']} tokens")
        linhas.append(f"Query:             ~{report['query_tokens']} tokens")
        linhas.append(f"Chunks selecionados: {report['chunks_selected']} (~{report['chunk_tokens']} tokens)")
        linhas.append(f"Chunks descartados:  {report['chunks_discarded']}")
        linhas.append(f"Total estimado:    ~{report['total_estimated']} tokens")
        linhas.append(f"Margem restante:   ~{report['headroom']} tokens")
        linhas.append(f"Conflito versões:  {'⚠️  SIM' if report['conflict_detected'] else 'não'}")
        linhas.append("```\n")

        # Prompt completo em bloco colapsável
        linhas.append("<details>")
        linhas.append(f"<summary>Prompt completo — Pergunta {i}</summary>\n")
        linhas.append("```")
        linhas.append(caso["prompt"])
        linhas.append("```\n")
        linhas.append("</details>\n")

    # Sumário final
    linhas.append("---\n\n## Sumário de precisão\n")
    linhas.append("| Pergunta | Query | Críticos encontrados | Resultado |")
    linhas.append("|----------|-------|---------------------|-----------|")
    for i, caso in enumerate(casos, 1):
        ac, cr = hits_criticos(caso["resultados"], caso["gabarito"]["chunks_esperados"])
        status = "✅ PASS" if ac == cr else ("⚠️ PARCIAL" if ac > 0 else "❌ FAIL")
        linhas.append(f"| {i} | {caso['query']} | {ac}/{cr} | {status} |")

    linhas.append(
        f"\n**Total de chunks críticos:** {acertos_total}/{criticos_total} "
        f"({100 * acertos_total // criticos_total}%)"
    )

    return "\n".join(linhas)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    resultados_casos = []

    for item in GABARITO:
        query = item["query"]
        print(f"Buscando: {query!r} ...")

        resultados = search_with_version_guard(query, n_results=5)

        # Detectar se version guard foi ativo (algum chunk tem a nota)
        guard_ativo = any(
            "active" in r.get("version_guard", "") for r in resultados
        )

        prompt = build_prompt(query, resultados)
        report = budget_report(query, resultados)

        resultados_casos.append({
            "query": query,
            "resultados": resultados,
            "gabarito": item,
            "prompt": prompt,
            "budget": report,
            "guard_ativo": guard_ativo,
        })

    md = gerar_markdown(resultados_casos)

    output_path = Path(__file__).parent / "test_results.md"
    output_path.write_text(md, encoding="utf-8")
    print(f"\nResultados salvos em: {output_path}")

    # Sumário no terminal
    print("\n=== SUMÁRIO ===")
    for i, caso in enumerate(resultados_casos, 1):
        ac, cr = hits_criticos(caso["resultados"], caso["gabarito"]["chunks_esperados"])
        status = "PASS" if ac == cr else ("PARCIAL" if ac > 0 else "FAIL")
        print(f"  Q{i}: {caso['query'][:45]:<45}  {ac}/{cr} criticos [{status}]")


if __name__ == "__main__":
    main()
