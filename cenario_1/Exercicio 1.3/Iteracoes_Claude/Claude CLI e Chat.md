# CLAUDE.md
## Projeto: PoC RAG NovaTech

## Stack
- Python 3.11
- ChromaDB (vector store local)
- sentence-transformers (modelo: all-MiniLM-L6-v2)
- LangChain opcional para orquestração

## Estrutura
/novatech-rag-poc
  /docs        → arquivos .md fonte
  /pipeline    → scripts
  /tests       → resultados

## Decisões de chunking já tomadas
- Chunking semântico por seção (não fixo por tokens)
- Overlap de 50 tokens entre chunks
- Metadados obrigatórios por chunk: fonte, versão, seção
- PROC-042-v1 e v2 indexados com metadado de versão separado

## Restrições
- Não usar chunking fixo sem justificativa
- Não misturar v1 e v2 no retrieval sem filtro de versão

**Obs: arquivos md extraídos do Anexo A e colocado na pasta /docs**

# Prompt 1
Implemente o script de ingestão em /pipeline/ingest.py.

O script deve:
1. Ler cada arquivo .md de /docs
2. Dividir em chunks semânticos por seção 
   (separar pelo padrão de headers markdown ## e ###)
3. Para cada chunk, preservar metadados:
   - fonte: nome do arquivo
   - versão: extrair do conteúdo se houver (ex: "v1", "v2", "2024")
   - seção: título do header pai
   - chunk_id: gerado como "FONTE-SECAO-INDEX"
4. Gerar embeddings com sentence-transformers 
   (modelo: all-MiniLM-L6-v2)
5. Armazenar no ChromaDB em /pipeline/chroma_db

Mostre o raciocínio da estratégia de chunking escolhida 
antes do código.

# Prompt 2
Implemente /pipeline/search.py com uma função:

def search(query: str, n_results: int = 5) -> list[dict]:

A função deve:
1. Gerar embedding da query com o mesmo modelo da ingestão
2. Buscar os N chunks mais similares no ChromaDB
3. Retornar lista de dicts com:
   - chunk_id
   - texto
   - score de similaridade
   - metadados (fonte, versão, seção)
4. Incluir filtro opcional por versão de documento
   (para isolar PROC-042-v1 vs v2 quando necessário)

Adicione também uma função search_with_version_guard() que:
- Detecta se a query envolve cálculo de frete
- Se sim, retorna apenas chunks da versão mais recente da PROC-042

# Prompt 3
Implemente /pipeline/prompt_builder.py com:

def build_prompt(query: str, chunks: list[dict]) -> str:

A função deve montar o prompt completo seguindo esta estrutura:

[SYSTEM PROMPT]
{system prompt do exercício 1.2 v2}

[DOCUMENTAÇÃO RECUPERADA]
{para cada chunk: identificador + texto + fonte}

[PERGUNTA DO ATENDENTE]
{query}

Regras de montagem:
1. Chunks mais relevantes (maior score) vão no início e no fim
   — nunca no meio (efeito lost in the middle)
2. Se o total de tokens ultrapassar 6.000, descartar os chunks 
   de menor score até caber
3. Estimar tokens como len(texto) / 4
4. Incluir aviso explícito no prompt quando houver chunks 
   de versões conflitantes

# Prompt 4
Execute o pipeline completo para estas 5 perguntas do gabarito:

1. "Qual o prazo de devolução?"
2. "Posso devolver carga perigosa?"
3. "Qual o SLA do cliente Gold?"
4. "Qual o SLA do cliente Platinum?"
5. "Frete para 600kg para Manaus?"

Para cada pergunta, mostre:
- Chunks recuperados (chunk_id + score)
- Chunks esperados pelo gabarito do Anexo B
- ✅ ou ❌ para cada chunk recuperado
- O prompt montado completo

Formato de saída em markdown para usar como test_results.md

# Resposta dos 4 prompts
/novatech-rag-poc
  /docs
    pol-001.md
    proc-042-v1.md
    proc-042-v2.md
    sla-2024.md
    faq-atendimento.md
  /pipeline
    ingest.py
    search.py
    prompt_builder.py
  /tests
    test_results.md


# Prompt 5 - Chat do Claude
[anexado o CLAUDE.md]
[anexado o test_results.md do Chat 4]

O exercício exige identificar ao menos 2 problemas reais 
encontrados nos testes.

Para cada problema:
1. Descreva o que aconteceu
2. Identifique a causa raiz (chunking? embedding? retrieval? prompt?)
3. Proponha a correção com código

Problemas para investigar especificamente:
- Algum chunk da PROC-042-v1 apareceu quando não deveria?
- A pergunta sobre "cliente Platinum" retornou alucinação 
  ou o chunk correto dizendo que não existe?
- Alguma tabela foi cortada no meio por um chunk?

# Resposta 5
Tenho todos os dados necessários. Deixa eu agora escrever a análise completa dos problemas encontrados.Agora tenho o suficiente para fazer a análise completa. Vou escrever o relatório e um diagrama.

---

## Análise de problemas — NovaTech RAG PoC

Analisei o `test_results.md` em detalhe. Os três problemas que você pediu para investigar estão todos presentes — aqui vai a análise completa com causa raiz e correção para cada um.

---

## Problema 1 — Chunk da PROC-042-v1 aparecendo sem filtro de versão

**O que aconteceu**

Na Pergunta 1 ("Qual o prazo de devolução?"), o chunk `PROC-042-frete-especial-v1-4-condicoes-especiais-5` apareceu na posição #5 com score 0.515. Na Pergunta 2 ("Posso devolver carga perigosa?"), o mesmo chunk **voltou em posição #1** com score 0.523 — acima de todos os chunks da v2.

O CLAUDE.md é explícito: *"nunca misturar v1 e v2 no retrieval sem filtro de versão"*. A retrieval está ignorando completamente essa instrução.

**Causa raiz: retrieval**

O `search.py` não aplica `where={"versao": "v2"}` na query ao ChromaDB. Ambas as versões da PROC-042 coexistem no índice com metadados `versao: v1` e `versao: v2`, mas a busca não filtra. Como os textos são semanticamente similares (falam de frete especial e condições), o embedding os considera quase equivalentes — e a v1 compete diretamente com a v2.

**Correção**

```python
# pipeline/search.py — versão corrigida

def search(query: str, n_results: int = 5, versao_proc042: str = "v2"):
    results = collection.query(
        query_texts=[query],
        n_results=n_results,
        where={
            "$or": [
                {"fonte": {"$not_contains": "PROC-042"}},   # documentos que não são PROC-042 passam livre
                {"versao": versao_proc042}                   # PROC-042 só na versão solicitada
            ]
        }
    )
    return results
```

> **Atenção:** o operador `$or` com `$not_contains` exige ChromaDB ≥ 0.4.10. Se a versão do ambiente for anterior, a alternativa é fazer duas queries separadas e reunir os resultados em Python, excluindo manualmente os chunks com `fonte contains "PROC-042"` e `versao != versao_proc042`.

---

## Problema 2 — "Cliente Platinum" retornou resposta correta mas pela fonte errada

**O que aconteceu**

A Pergunta 4 ("Qual o SLA do cliente Platinum?") foi marcada como `✅ PASS` com 1/1 chunk crítico encontrado. Mas ao olhar os chunks recuperados para perguntas relacionadas, o chunk que "respondeu" essa query foi `FAQ-atendimento-perguntas-selecionadas-das-47-do-documen-1` — o FAQ informal não validado.

O FAQ (Item 15) diz: *"Não existe tier Platinum na NovaTech"* — o que é correto. Mas o CLAUDE.md e o próprio system prompt deixam claro que o FAQ **não é fonte primária** para informações de compliance. O risco aqui é estrutural: a resposta certa veio da fonte errada, e em outra pergunta poderia vir uma resposta **errada** pela mesma rota.

O problema real é que o FAQ é um chunk **monolítico de 883 tokens** cobrindo 8 perguntas distintas (itens 3, 8, 15, 22, 27, 32, 38, 41, 45). Ele aparece em praticamente todas as queries porque contém vocabulário de quase todos os assuntos do domínio.

**Causa raiz: chunking**

O FAQ foi ingerido como um único chunk, não por item. Isso viola o princípio do chunking semântico definido no CLAUDE.md (seções delimitadas por `##`, `###`, `####`). Cada item do FAQ (`**Item N —**`) deveria ser um chunk próprio — assim o retrieval traria apenas o item relevante, não os 8 de uma vez, e o LLM não precisaria fazer triagem dentro de um bloco de 883 tokens.

**Correção**

```python
# pipeline/ingest.py — função de chunking para o FAQ

import re

def chunk_faq(text: str, metadata_base: dict) -> list[dict]:
    """
    Divide o FAQ por item numerado (**Item N —**).
    Cada item vira um chunk independente com metadado `item_faq`.
    """
    padrao = r'(\*\*Item (\d+) — ".+?"\*\*)'
    partes = re.split(padrao, text)
    
    chunks = []
    i = 0
    while i < len(partes):
        bloco = partes[i].strip()
        if not bloco or re.match(r'\*\*Item \d+', bloco):
            i += 1
            continue
        
        # Captura o cabeçalho do item anterior se existir
        header = partes[i - 1] if i > 0 and re.match(r'\*\*Item \d+', partes[i - 1]) else ""
        numero = partes[i - 2] if i > 1 else "0"
        
        chunk_texto = f"{header}\n{bloco}".strip()
        meta = {
            **metadata_base,
            "secao": f"Item {numero}",
            "item_faq": int(numero) if numero.isdigit() else 0,
            "nivel_header": "item",
        }
        chunks.append({"text": chunk_texto, "metadata": meta})
        i += 1
    
    return chunks
```

Após rechunkear o FAQ, o índice deve ser **recriado do zero** para o documento `FAQ-atendimento` (delete + re-ingest), já que os IDs dos chunks antigos estarão obsoletos.

---

## Problema 3 — Tabela da seção 2.1 cortada no meio de um chunk

**O que aconteceu**

O chunk `PROC-042-v2-frete-especial-revisado-21-multiplicadores-regionais-atualizados-3` começa com o final da fórmula de cálculo (texto de overlap da seção anterior) e só então apresenta a tabela de multiplicadores regionais:

```
base** = tarifa publicada na tabela mensal de fretes... 
- Fator de peso = 1.0 para...

#### 2.1. Multiplicadores regionais (atualizados em novembro/2023)

| Região | Multiplicador |
|--------|--------------|
| Sul    | 1.3          |
...
```

O overlap de 50 tokens trouxe a fórmula inteira da seção 2 para dentro do chunk da seção 2.1. O problema oposto aparece no chunk da seção 2 (`PROC-042-v2-...-2-formula-de-calculo-2`): ele contém texto da seção 1 no início, depois a fórmula, mas **a tabela da seção 2.1 não está nele** — a tabela só existe no chunk seguinte. Para uma query como "Qual o multiplicador para o Norte?", o LLM recebe a fórmula sem a tabela, ou a tabela sem a fórmula — nunca ambas juntas de forma limpa.

**Causa raiz: chunking — overlap mal posicionado em boundary de tabela**

O overlap de 50 tokens é calculado por contagem de tokens, não por conteúdo semântico. Quando o limite de chunk cai no meio de uma tabela markdown, os 50 tokens de overlap capturam as últimas linhas da tabela anterior — quebrando a tabela no meio — em vez de prefixar um contexto de cabeçalho.

A regra do CLAUDE.md diz que o overlap deve prefixar os *últimos 50 tokens do chunk anterior*. Mas para tabelas, isso frequentemente resulta em linhas orphaned (`| Norte | 1.8 |` sem o cabeçalho da tabela).

**Correção**

```python
# pipeline/ingest.py — chunking com proteção de tabela

def split_with_table_guard(text: str, overlap_tokens: int = 50) -> list[str]:
    """
    Divide texto por headers markdown.
    Se um chunk começa no meio de uma tabela (primeira linha não é cabeçalho),
    inclui o cabeçalho completo da tabela como prefixo no lugar do overlap genérico.
    """
    # Divide por headers ## ### ####
    pattern = r'(?=^#{2,4} )'
    secoes = re.split(pattern, text, flags=re.MULTILINE)
    
    chunks_finais = []
    for i, secao in enumerate(secoes):
        if i == 0:
            chunks_finais.append(secao)
            continue
        
        overlap_anterior = _extrair_overlap_inteligente(
            secoes[i - 1], overlap_tokens
        )
        chunks_finais.append(overlap_anterior + secao)
    
    return chunks_finais


def _extrair_overlap_inteligente(chunk_anterior: str, n_tokens: int) -> str:
    """
    Extrai os últimos n_tokens do chunk anterior como overlap.
    Se o final do chunk contém uma tabela, inclui o cabeçalho completo
    da tabela (linha de header + linha separadora) em vez de linhas soltas.
    """
    linhas = chunk_anterior.strip().splitlines()
    
    # Detecta se o fim do chunk é uma tabela
    linhas_tabela = [l for l in linhas[-10:] if l.strip().startswith("|")]
    if linhas_tabela:
        # Sobe até encontrar o cabeçalho da tabela (linha com |---|)
        header_tabela = []
        for l in reversed(linhas):
            header_tabela.insert(0, l)
            if re.match(r'\|[-| ]+\|', l):  # linha separadora |---|
                # Inclui também a linha de título acima do separador
                idx = linhas.index(l)
                if idx > 0:
                    header_tabela.insert(0, linhas[idx - 1])
                break
        return "\n".join(header_tabela) + "\n"
    
    # Sem tabela: overlap padrão por tokens
    tokens = chunk_anterior.split()
    return " ".join(tokens[-n_tokens:]) + "\n"
```

---

## Resumo visual---
![alt text](image.png)

**Observação final importante:** os testes marcaram Pergunta 4 como `✅ PASS` porque o chunk do FAQ continha a informação certa sobre Platinum. Mas isso é um **falso positivo de gabarito** — a resposta viria de uma fonte não normativa, e o system prompt instrui o LLM a não tratar o FAQ como fonte primária para compliance. Se o LLM seguir as regras do system prompt corretamente, ele deveria escalar para o supervisor em vez de responder pelo FAQ. Vale adicionar uma validação no gabarito que verifique não só *se o chunk foi encontrado*, mas *qual é a fonte do chunk crítico*.




