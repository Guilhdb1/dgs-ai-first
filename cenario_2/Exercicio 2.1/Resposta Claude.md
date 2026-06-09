## MCP Server: GitHub

**Propósito**: Permitir que agentes de IA (Copilot, Claude Code) e o pipeline de CI/CD interajam com o repositório `db1/novatech-assistant` — lendo código, criando issues, abrindo PRs e consultando ADRs sem sair do contexto de trabalho.

**Status**: `público — instalar e configurar`
> Usar `@modelcontextprotocol/server-github` (já referenciado no exemplo do `.mcp/mcp.json`).

**Tools expostas**:

| Tool | Descrição | Quem usa |
|------|-----------|----------|
| `create_issue` | Cria issues no repositório com título, corpo e labels | Copilot / Claude Code |
| `create_pull_request` | Abre PR com base, head, título e descrição | Claude Code / CI |
| `get_file_contents` | Lê conteúdo de qualquer arquivo do repo (ADRs, specs, skills) | Copilot / Claude Code |
| `list_issues` | Lista issues abertas, filtrando por label ou assignee | Claude Code / CI |
| `update_issue` | Atualiza status, labels ou corpo de uma issue existente | Claude Code |
| `search_code` | Busca trechos de código no repositório por string ou regex | Copilot / Claude Code |
| `create_or_update_file` | Cria ou edita arquivo (útil para gerar `tasks.md` e atualizar `prompt-changelog.md`) | Claude Code |

**Resources expostos**:

| Resource | URI de exemplo | Conteúdo |
|----------|----------------|----------|
| `adr` | `mcp://github/docs/adr/0001-escolha-azure-openai.md` | Texto de cada ADR — decisões arquiteturais do projeto |
| `spec` | `mcp://github/specs/query-endpoint/requirements.md` | Requirements, plans e tasks de cada módulo |
| `system_prompt` | `mcp://github/prompts/system-prompt.md` | Versão atual do system prompt versionado |
| `skill` | `mcp://github/skills/domain/azure-ai-search-integration.md` | Skills de domínio para orientar geração de código |

**Prompts reutilizáveis**:

| Prompt | Finalidade |
|--------|-----------|
| `draft_tasks_md` | Gerar rascunho de `tasks.md` a partir de `requirements.md` + `plan.md` de um módulo |
| `review_adr` | Revisar um ADR existente e sugerir seções faltantes ou inconsistências |
| `summarize_open_issues` | Resumir issues abertas agrupadas por label para daily/planning |

**Dependências e riscos**:
- Requer `GITHUB_PERSONAL_ACCESS_TOKEN` com escopos `repo` e `read:org` (armazenar em secret do repositório, nunca em `.env` comitado).
- A tool `create_or_update_file` pode sobrescrever arquivos — restringir uso ao Claude Code do Tech Lead via configuração de permissão no `mcp.json`.
- Rate limit da API do GitHub: 5.000 req/h para PATs clássicos; monitorar uso em pipelines de CI com múltiplos agentes simultâneos.

---

## MCP Server: Azure AI Search (RAG)

**Propósito**: Expor o índice de documentos corporativos da NovaTech para que o pipeline de RAG execute buscas vetoriais e híbridas, e para que o Tech Lead inspecione e gerencie o estado do índice (documentos obsoletos, contradições pendentes) diretamente do Claude Code.

**Status**: `custom — construir`
> Não existe server público oficial para Azure AI Search. O MCP server da Microsoft para Azure ainda não cobre AI Search com a granularidade necessária para o pipeline de RAG.
> **Esforço estimado: médio (1–2 sprints)** — inclui autenticação via Managed Identity, lógica de busca híbrida (vetorial + keyword) e testes de integração.

**Tools expostas**:

| Tool | Descrição | Quem usa |
|------|-----------|----------|
| `search_documents` | Executa busca híbrida (vetorial + BM25) no índice; aceita `query`, `top_k`, `filter` por metadados (vigência, status) | CI / Claude Code |
| `get_document_by_id` | Retorna documento completo por ID, incluindo metadados de vigência e status de contradição | Claude Code |
| `list_documents_by_status` | Lista documentos filtrados por status (`valid`, `obsolete`, `contradicted`) | Claude Code |
| `mark_document_obsolete` | Atualiza metadado `status` de um documento para `obsolete` (não exclui, conforme ADR-0003) | Claude Code |
| `reindex_document` | Força reindexação de um documento específico após atualização na fonte | CI / Claude Code |
| `get_index_stats` | Retorna contagens por status (847 válidos, 63 obsoletos, 12 com contradições) | Claude Code |

**Resources expostos**:

| Resource | URI de exemplo | Conteúdo |
|----------|----------------|----------|
| `index_schema` | `mcp://azure-search/schema` | Definição dos campos do índice (campos, tipos, analyzers configurados) |
| `document_metadata` | `mcp://azure-search/docs/{id}/metadata` | Metadados de um documento: vigência, status, fonte original |
| `contradiction_report` | `mcp://azure-search/reports/contradictions` | Lista dos 12 documentos com contradições pendentes e detalhes |

**Prompts reutilizáveis**:

| Prompt | Finalidade |
|--------|-----------|
| `diagnose_chunk_quality` | Avaliar qualidade de chunking de um documento recuperado (problema identificado no ADR-0004 para tabelas) |
| `resolve_contradiction` | Dado um par de documentos contraditórios, propor qual deve ser marcado como obsoleto com base em metadados de vigência |

**Dependências e riscos**:
- Autenticação: usar Managed Identity em produção; Service Principal com `AZURE_SEARCH_API_KEY` em dev (nunca comitar a chave).
- O endpoint e o nome do índice variam por ambiente (`dev` / `staging` / `prod`) — parametrizar via variáveis de ambiente lidas do `config.ts`.
- A tool `mark_document_obsolete` é mutação de dados em produção — proteger com confirmação explícita e log auditável.
- Rate limit: plano Standard S1 do Azure AI Search suporta ~32 req/s por índice; burstos do pipeline de ingestão podem atingir esse limite.
- O problema de chunking em tabelas (ADR-0004) deve ser coberto com testes de fixture em `tests/fixtures/chunks.ts` antes de colocar o server em produção.

---

## MCP Server: Azure OpenAI (Completion + Embeddings)

**Propósito**: Centralizar as chamadas ao GPT-4o (geração de respostas) e ao modelo de embeddings (text-embedding-3-large ou equivalente) dentro do pipeline de RAG, expondo tools que respeitam o context budget definido no ADR-0002 e permitindo avaliação de prompts diretamente pelo Tech Lead.

**Status**: `custom — construir`
> Não existe MCP server público oficial para Azure OpenAI com suporte a streaming, controle de context budget e integração com o harness de avaliação do projeto. Agrupar completion e embeddings em um único server é justificado porque ambos compartilham o mesmo recurso Azure OpenAI, as mesmas credenciais e o mesmo padrão de retry/throttling.
> **Esforço estimado: médio (1–2 sprints)** — inclui lógica de montagem do prompt com budget, streaming e harness de eval.

**Tools expostas**:

| Tool | Descrição | Quem usa |
|------|-----------|----------|
| `generate_completion` | Chama GPT-4o com system prompt + chunks + histórico; respeita o budget do ADR-0002 (4K system + 8K chunks + 3 turnos); retorna resposta com metadados de tokens usados | CI / Claude Code |
| `generate_embedding` | Gera embedding vetorial de um texto (usado no pipeline de ingestão e na query) | CI |
| `evaluate_prompt` | Executa golden queries (`/prompts/eval/golden-queries.json`) contra o prompt atual e retorna métricas de acerto | Claude Code |
| `count_tokens` | Conta tokens de um texto usando o tokenizador do GPT-4o (util para validar chunks antes de indexar) | Claude Code / CI |
| `compare_prompt_versions` | Roda as golden queries contra duas versões de system prompt e compara métricas lado a lado | Claude Code |

**Resources expostos**:

| Resource | URI de exemplo | Conteúdo |
|----------|----------------|----------|
| `model_config` | `mcp://azure-openai/config` | Deployment name, max tokens (128K), temperatura configurada, modelo de embedding |
| `eval_results` | `mcp://azure-openai/eval/{run_id}` | Resultados de uma rodada de avaliação de prompt salva em `/prompts/eval/eval-results/` |
| `token_budget` | `mcp://azure-openai/budget` | Breakdown do context budget (ADR-0002): system, chunks, histórico, resposta reservada |

**Prompts reutilizáveis**:

| Prompt | Finalidade |
|--------|-----------|
| `run_eval_suite` | Executar suite completa de avaliação com golden queries e salvar resultado em `eval-results/` |
| `diagnose_hallucination` | Dado uma resposta gerada e os chunks usados, avaliar se a resposta extrapola o contexto recuperado |
| `optimize_chunk_prompt` | Sugerir ajustes no system prompt para melhorar respostas sobre documentos com tabelas (problema ADR-0004) |

**Dependências e riscos**:
- Credenciais: `AZURE_OPENAI_API_KEY` + `AZURE_OPENAI_ENDPOINT` — gerenciar via Azure Key Vault em produção; `.env.local` em dev (no `.gitignore`).
- A tool `evaluate_prompt` consome tokens reais — cada rodada completa com 847 documentos pode custar centenas de tokens por query; estimar custo antes de rodar em CI.
- Throttling: cotas de TPM (tokens per minute) variam por deployment; implementar retry com exponential backoff no server.
- A tool `generate_completion` deve logar tokens usados por chamada para rastreamento de custo no painel web.
- Separar deployments por ambiente (`novatech-dev`, `novatech-prod`) para evitar que evals em dev consumam cota de produção.

---

## MCP Server: Azure DevOps

**Propósito**: Permitir que Claude Code e o Copilot consultem e atualizem work items do board do projeto, rastreando tasks de desenvolvimento, bugs do pipeline de RAG e itens do backlog sem sair do contexto de código.

**Status**: `público — instalar e configurar`
> Usar o server oficial `@microsoft/mcp-server-azure-devops` (disponível via npm, mantido pela Microsoft).

**Tools expostas**:

| Tool | Descrição | Quem usa |
|------|-----------|----------|
| `get_work_item` | Retorna detalhes de um work item por ID (título, status, assignee, descrição) | Copilot / Claude Code |
| `create_work_item` | Cria novo work item (Bug, Task, User Story) com campos padrão do projeto | Claude Code |
| `update_work_item` | Atualiza estado, assignee ou campos de um work item existente | Claude Code |
| `list_work_items_by_query` | Executa WIQL para listar itens por sprint, estado ou tag | Copilot / Claude Code |
| `add_comment` | Adiciona comentário a um work item (ex: resultado de análise de erro do RAG) | Claude Code / CI |
| `link_work_items` | Cria relação entre work items (ex: linkar bug ao task de correção) | Claude Code |

**Resources expostos**:

| Resource | URI de exemplo | Conteúdo |
|----------|----------------|----------|
| `current_sprint` | `mcp://azure-devops/sprints/current` | Work items do sprint ativo com status |
| `backlog` | `mcp://azure-devops/backlog` | Itens do backlog priorizados |
| `work_item` | `mcp://azure-devops/items/{id}` | Detalhes completos de um work item específico |

**Prompts reutilizáveis**:

| Prompt | Finalidade |
|--------|-----------|
| `generate_bug_report` | Criar work item de bug a partir de stack trace ou log de erro do pipeline de RAG |
| `sprint_summary` | Resumir estado do sprint atual para standup (itens concluídos, bloqueados, em progresso) |
| `link_task_to_spec` | Sugerir tasks do DevOps a linkar com módulo de spec correspondente no repositório |

**Dependências e riscos**:
- Requer Personal Access Token do Azure DevOps com escopos `Work Items (Read & Write)` e `Project and Team (Read)`.
- O PAT expira — configurar rotação automática ou alerta de expiração.
- A tool `update_work_item` muta estado de produção; restringir ao Claude Code do Tech Lead e Sênior no `mcp.json`.
- Organização e projeto do Azure DevOps devem ser parametrizados por variável de ambiente (`AZURE_DEVOPS_ORG`, `AZURE_DEVOPS_PROJECT`).
- Verificar se a organização DB1 usa Azure DevOps Cloud ou Server (on-premises) — a URL base do server muda.

---

## MCP Server: Confluence (NovaTech Docs)

**Propósito**: Expor a base documental de negócio do Confluence da NovaTech em modo read-only para que Claude Code e Copilot consultem políticas, processos e documentação de requisitos sem precisar abrir o browser, alimentando o contexto de desenvolvimento e o pipeline de ingestão de documentos.

**Status**: `público — instalar e configurar`
> Usar `@modelcontextprotocol/server-confluence` (Atlassian disponibiliza server oficial via MCP marketplace). O acesso é somente leitura, alinhado à restrição do projeto.

**Tools expostas**:

| Tool | Descrição | Quem usa |
|------|-----------|----------|
| `search_confluence` | Busca páginas por texto livre no espaço da NovaTech usando CQL | Copilot / Claude Code |
| `get_page` | Retorna conteúdo completo de uma página por ID ou título | Copilot / Claude Code |
| `list_space_pages` | Lista páginas de um space com metadados (título, última modificação, autor) | Claude Code / CI |
| `get_page_children` | Retorna páginas filhas de uma página (útil para navegar hierarquia de documentação) | Claude Code |

> **Nota**: Nenhuma tool de escrita (criar/editar página) é exposta, respeitando a restrição de acesso somente leitura do projeto.

**Resources expostos**:

| Resource | URI de exemplo | Conteúdo |
|----------|----------------|----------|
| `space_index` | `mcp://confluence/spaces/NOVATECH` | Índice do space NovaTech com lista de páginas raiz |
| `page` | `mcp://confluence/pages/{page_id}` | Conteúdo de uma página específica em markdown |
| `recently_updated` | `mcp://confluence/spaces/NOVATECH/recent` | Páginas modificadas nos últimos 30 dias (relevante para detectar docs desatualizados no índice do AI Search) |

**Prompts reutilizáveis**:

| Prompt | Finalidade |
|--------|-----------|
| `find_authoritative_source` | Dado um tópico, buscar a página mais recente e autoritativa no Confluence para usar como fonte no RAG |
| `detect_outdated_index` | Comparar data de última modificação de páginas do Confluence com data de indexação no AI Search para identificar docs defasados |
| `extract_requirements` | Extrair requisitos estruturados de uma página de negócio para rascunho de `requirements.md` |

**Dependências e riscos**:
- Requer API Token do Confluence (gerado pela conta de serviço da NovaTech, não pela conta pessoal do dev).
- O acesso é somente leitura — confirmar que o token de serviço tem permissão apenas de `read` no space `NOVATECH`.
- Conteúdo do Confluence pode incluir tabelas e macros que o MCP server converte imperfeitamente para texto — testar renderização antes de usar como fonte de ingestão.
- Páginas com restrição de visibilidade (Confluence permite restrição por página) podem não ser retornadas mesmo com token válido — documentar esse gap para o time de conteúdo.
- Se a NovaTech usa Confluence Data Center (on-premises) em vez de Cloud, a URL da API muda e o server pode precisar de ajuste de configuração.

---

## Sequência de implantação sugerida

```
1. GitHub MCP Server
2. Azure AI Search MCP Server
3. Azure OpenAI MCP Server
4. Confluence MCP Server
5. Azure DevOps MCP Server
```

**Justificativa das dependências**:

**1 → GitHub primeiro**: É o server sem dependências externas além do PAT. Desbloqueia imediatamente o Copilot e o Claude Code para ler ADRs, specs e skills do repositório — acelerando todas as etapas seguintes. Também permite versionar o `mcp.json` que será construído ao longo da sequência.

**2 → Azure AI Search segundo**: O pipeline de RAG é o coração do produto. Construir e validar esse server cedo permite testar buscas reais com os 847 documentos já indexados e evidenciar o problema de chunking de tabelas (ADR-0004) com dados reais, antes de depender do layer de geração.

**3 → Azure OpenAI terceiro**: Depende do AI Search estar funcionando para que a tool `generate_completion` possa ser testada com chunks reais. Também depende do GitHub (para ler o system prompt versionado em `/prompts/system-prompt.md`) e das golden queries em `/prompts/eval/golden-queries.json`.

**4 → Confluence quarto**: Não é bloqueante para o pipeline de RAG operacional, mas viabiliza o prompt `detect_outdated_index` que compara Confluence com o AI Search — útil para resolver os 12 documentos com contradições pendentes. Configurar depois que o AI Search server estiver estável.

**5 → Azure DevOps por último**: Não bloqueia nenhum componente técnico. Pode ser configurado em paralelo com os servers 3 e 4, mas foi colocado por último porque o valor de negócio imediato (rastreamento de tasks) é menor do que a infraestrutura de RAG. O time pode usar o board manualmente enquanto os servers críticos são estabilizados.

---

## Gaps e decisões abertas

| # | Gap / Decisão | Impacto | Quem decide |
|---|---------------|---------|-------------|
| 1 | **Modelo de embedding não definido**: o ADR-0002 especifica o budget de chunks mas não nomeia o modelo de embedding usado no AI Search. A escolha afeta a dimensão vetorial do índice e a tool `generate_embedding`. | Alto — bloqueia construção do Azure OpenAI MCP Server | Tech Lead + time Azure |
| 2 | **Confluence Cloud vs. Data Center**: o server público do Confluence assume Cloud. Se a NovaTech usa Data Center, o server precisará de ajuste de URL e possivelmente autenticação diferente (OAuth vs. API Token). | Médio — muda configuração do server | Time de infraestrutura NovaTech |
| 3 | **Azure DevOps Cloud vs. Server (on-premises)**: análogo ao item 2. A URL base e o modelo de autenticação diferem entre as duas versões. | Médio — muda configuração e possivelmente esforço de implementação | Time de infraestrutura DB1 |
| 4 | **Estratégia de segredo para ambientes CI/CD**: os servers custom (AI Search, OpenAI) precisam de API Keys em tempo de execução no GitHub Actions. Definir se os secrets ficam no GitHub Secrets, Azure Key Vault, ou ambos (com referência cruzada). | Alto — risco de segurança se não definido antes da primeira configuração | Tech Lead + Security |
| 5 | **Escopo de permissão do PAT do GitHub**: a tool `create_or_update_file` exige escopo `repo` (leitura e escrita). O time precisa decidir se todos os consumidores (Copilot, Claude Code, CI) usam o mesmo PAT ou PATs com escopos diferenciados por consumidor. | Médio — princípio do menor privilégio | Tech Lead |
| 6 | **Conta de serviço para Confluence**: o acesso ao Confluence deve usar uma conta de serviço dedicada (não conta pessoal de dev) para que o token não expire com rotatividade de pessoas. Essa conta ainda não foi criada. | Médio — bloqueia configuração do Confluence MCP Server | Time de TI NovaTech |
| 7 | **Resolução dos 12 documentos com contradições**: o prompt `resolve_contradiction` pressupõe metadados de vigência populados. Verificar se todos os 12 documentos contraditórios têm o campo `vigência` preenchido no índice antes de colocar o AI Search server em produção. | Médio — afeta qualidade das respostas do RAG | Time de conteúdo + Tech Lead |
| 8 | **Política de uso da tool `evaluate_prompt` em CI**: rodar golden queries a cada PR pode custar tokens significativos. Definir se a avaliação roda em todo PR, apenas em PRs que tocam `/prompts/`, ou apenas manualmente via Claude Code. | Baixo/Médio — afeta custo operacional | Tech Lead + Product |