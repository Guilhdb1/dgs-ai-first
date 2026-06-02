"""Smoke-test for prompt_builder: verifies conflict warning and sandwich ordering."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "pipeline"))
from prompt_builder import build_prompt, budget_report, _sandwich_order

FAKE_CHUNKS = [
    {
        "chunk_id": "PROC-042-v1-21-3",
        "texto": "#### 2.1. Multiplicadores regionais\n\n| Sul | 1.2 |\n| Norte | 1.6 |",
        "score": 0.721,
        "tokens": 40,
        "metadata": {
            "fonte": "PROC-042-frete-especial-v1",
            "versao": "v1",
            "secao": "2.1. Multiplicadores regionais",
        },
    },
    {
        "chunk_id": "PROC-042-v2-21-3",
        "texto": "#### 2.1. Multiplicadores regionais (nov/2023)\n\n| Sul | 1.3 |\n| Norte | 1.8 |",
        "score": 0.874,
        "tokens": 45,
        "metadata": {
            "fonte": "PROC-042-v2-frete-especial-revisado",
            "versao": "v2",
            "secao": "2.1. Multiplicadores regionais (nov/2023)",
        },
    },
    {
        "chunk_id": "PROC-042-v2-2-2",
        "texto": "### 2. Formula\n\nValor = base x multiplicador x fator peso",
        "score": 0.802,
        "tokens": 30,
        "metadata": {
            "fonte": "PROC-042-v2-frete-especial-revisado",
            "versao": "v2",
            "secao": "2. Formula de calculo",
        },
    },
]

QUERY = "Qual o multiplicador regional para o Norte para carga de 600kg?"


def test_budget_report():
    report = budget_report(QUERY, FAKE_CHUNKS)
    assert report["chunks_selected"] == 3
    assert report["chunks_discarded"] == 0
    assert report["conflict_detected"] is True
    assert report["total_estimated"] < 6000
    print("[OK] budget_report: conflict detected, all chunks fit")


def test_conflict_warning_in_prompt():
    prompt = build_prompt(QUERY, FAKE_CHUNKS)
    assert "CONFLITO DE VERSOES" in prompt.upper() or "CONFLITO DE VERS" in prompt.upper()
    assert "v1" in prompt
    assert "v2" in prompt
    print("[OK] conflict warning present in prompt")


def test_sandwich_order():
    chunks = [{"score": s} for s in [0.9, 0.8, 0.7, 0.6, 0.5]]
    ordered = _sandwich_order(chunks)
    assert ordered[0]["score"] == 0.9,  f"Best chunk should be first, got {ordered[0]['score']}"
    assert ordered[-1]["score"] == 0.8, f"2nd-best chunk should be last, got {ordered[-1]['score']}"
    print(f"[OK] sandwich order: {[c['score'] for c in ordered]}")


def test_prompt_structure():
    prompt = build_prompt(QUERY, FAKE_CHUNKS)
    assert "[SYSTEM PROMPT]" in prompt
    assert "[DOCUMENTACAO RECUPERADA]" in prompt.replace("Ç", "C").replace("Ã", "A") \
        or "DOCUMENTA" in prompt
    assert "[PERGUNTA DO ATENDENTE]" in prompt
    assert QUERY in prompt
    # Highest-score chunk (0.874) should appear before lowest-score (0.721)
    pos_best = prompt.find("PROC-042-v2-21-3")
    pos_worst = prompt.find("PROC-042-v1-21-3")
    assert pos_best < pos_worst, "Best chunk should appear before worst in sandwich"
    print("[OK] prompt structure and ordering correct")


def test_empty_chunks():
    prompt = build_prompt(QUERY, [])
    assert "Nenhum chunk" in prompt
    print("[OK] empty chunks handled gracefully")


if __name__ == "__main__":
    test_budget_report()
    test_conflict_warning_in_prompt()
    test_sandwich_order()
    test_prompt_structure()
    test_empty_chunks()
    print("\nAll tests passed.")
