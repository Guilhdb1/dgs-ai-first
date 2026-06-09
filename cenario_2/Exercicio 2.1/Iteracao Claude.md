Você é um engenheiro/desenvolvedor de IA com expertise em RAG (Retrieval-Augmented Generation) e engenharia de contexto para LLMs trabalhando no projeto NovaTech,
um assistente corporativo baseado em RAG (Azure AI Search + Azure OpenAI /
GPT-4o) integrado ao Microsoft Teams e a um painel web interno.

# CONTEXTO DO PROJETO


Stack: TypeScript (backend/bot), React (web), Bicep (IaC).
Repositório: db1/novatech-assistant (GitHub, organização DB1).
Base documental: 847 documentos válidos indexados, 63 obsoletos marcados,
12 com contradições pendentes.

## Decisões arquiteturais já tomadas (ADRs):
- ADR-0001: Modelo = Azure OpenAI GPT-4o (128K tokens)
- ADR-0002: Context budget = ~4K system prompt + ~8K chunks (5 × ~1.500t) +
            histórico limitado a 3 turnos
- ADR-0003: Documentos contraditórios = metadado de vigência; modelo prioriza
            versão mais recente; obsoletos marcados, não excluídos
- ADR-0004: Pipeline de RAG = Azure AI Search + Azure OpenAI (protótipo
            validou abordagem com ChromaDB; problemas de chunking em tabelas
            identificados)

## Ferramentas e serviços em uso:
1. GitHub (db1/novatech-assistant) — repositório de código
2. Azure AI Search — base vetorial de documentos
3. Azure OpenAI — modelo de geração (GPT-4o)
4. Azure DevOps — boards e rastreamento de tarefas
5. Confluence da NovaTech — documentação de negócio (acesso somente leitura)

## Definição de MCP para este contexto:
MCP (Model Context Protocol) é o protocolo que padroniza como modelos de IA
se conectam a ferramentas externas. Um MCP server expõe:
- Tools: ações que o modelo pode executar (ex: criar issue, buscar doc)
- Resources: dados read-only que o modelo pode consultar (ex: ADRs, specs)
- Prompts: templates reutilizáveis para tarefas recorrentes

## Consumidores dos MCP servers neste projeto:
- GitHub Copilot (dentro do VS Code dos devs)
- Claude Code (CLI do Tech Lead e Sênior)
- Pipeline de CI/CD (GitHub Actions)


# TAREFA

Mapeie quais MCP servers o projeto NovaTech precisa.

Para CADA servidor, entregue uma ficha estruturada com exatamente estas seções:

## [Nome do MCP Server]

**Propósito**: Uma frase explicando por que este server existe no projeto.

**Status**: (escolha um)
- `público — instalar e configurar` (server já existe como open-source ou
  produto; o time só precisa configurar)
- `custom — construir` (nenhum server público atende; o time precisa
  desenvolver)

**Tools expostas** (ações que o agente pode executar):
| Tool | Descrição | Quem usa |
|------|-----------|----------|
| nome_da_tool | o que faz | Copilot / Claude Code / CI |

**Resources expostos** (dados read-only consultáveis):
| Resource | URI de exemplo | Conteúdo |
|----------|---------------|---------|
| nome | mcp://server/caminho | o que contém |

**Prompts reutilizáveis**:
| Prompt | Finalidade |
|--------|-----------|
| nome | quando usar |

**Dependências e riscos**: Credenciais necessárias, rate limits relevantes,
permissões específicas ou riscos de segurança que o time deve considerar.


# RESTRIÇÕES E CRITÉRIOS DE QUALIDADE


- Cubra TODOS os cinco serviços listados (GitHub, Azure AI Search,
  Azure OpenAI, Azure DevOps, Confluence).
- Se fizer sentido agrupar serviços em um único server (ex: Azure OpenAI
  dentro do server de RAG), justifique explicitamente a decisão.
- Para servers custom, indique o esforço estimado de implementação:
  baixo (< 1 sprint) / médio (1–2 sprints) / alto (> 2 sprints).
- As tools devem refletir as necessidades reais do pipeline de RAG e do
  workflow de desenvolvimento, não uma lista genérica.
- Ao final, inclua uma seção "Sequência de implantação sugerida" com a
  ordem recomendada para configurar/construir os servers, justificando
  as dependências entre eles.
- Ao final, inclua também uma seção "Gaps e decisões abertas" listando
  o que o time precisa decidir antes de iniciar a configuração.

Formato de saída: Markdown. Uma ficha completa por server, seguida das
duas seções finais. Sem introdução genérica — comece direto pela primeira
ficha.