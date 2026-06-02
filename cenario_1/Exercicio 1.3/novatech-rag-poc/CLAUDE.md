# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Projeto: PoC RAG NovaTech

## Stack
- Python 3.11
- ChromaDB (vector store local)
- sentence-transformers (modelo: all-MiniLM-L6-v2)
- LangChain opcional para orquestração

## Estrutura
```
/novatech-rag-poc
  /docs        → arquivos .md fonte
  /pipeline    → scripts
  /tests       → resultados
```

## Comandos

```bash
# Instalar dependências
pip install -r requirements.txt

# Rodar a ingestão completa (lê /docs, gera embeddings, persiste no ChromaDB)
python pipeline/ingest.py

# Smoke-test de busca (requer ingestão prévia)
python pipeline/search.py

# Smoke-test do prompt builder (chunks sintéticos, sem ChromaDB)
python pipeline/prompt_builder.py

# Testes unitários do prompt builder
python tests/test_prompt_builder.py

# Validar chunking sem rodar embeddings
python tests/dry_run.py
```

## Decisões de chunking já tomadas
- Chunking semântico por seção — headers markdown `##`, `###` e `####` delimitam os chunks
- Overlap de 50 tokens entre chunks: os últimos 50 tokens do chunk anterior são prefixados ao seguinte
- Metadados obrigatórios por chunk: `fonte`, `versao`, `secao`, `nivel_header`, `filename`
- PROC-042-v1 e v2 indexados com metadado `versao` separado (`v1` / `v2`)

## Restrições
- Não usar chunking fixo por tokens sem justificativa explícita
- Nunca misturar v1 e v2 no retrieval sem filtro de versão — usar `where={"versao": "v2"}` no ChromaDB
