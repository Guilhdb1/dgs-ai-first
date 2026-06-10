# Prompt 1
Você é um arquiteto de sistemas de IA especializado em Model Context Protocol (MCP).

  ## Cenário do projeto

  O projeto NovaTech foi aprovado. O discovery está concluído e a fase de entendimento produziu artefatos concretos: ADRs com decisões arquiteturais (modelo LLM, estratégia de contexto, tratamento de documentos contraditórios, build vs buy), uma spec de requisitos de produto para o pipeline de RAG, um protótipo funcional de RAG com ferramentas open-source, cenários de falha mapeados pelo QA, e um plano de testes inicial. Agora o time precisa estruturar o ambiente, os padrões e os artefatos que vão governar o desenvolvimento.

  ## Documentação de negócio da NovaTech (Anexo A)

  ## Corpus de recuperação (Anexo B)

  ## Estrutura do repositório e exemplo de mcp.json (Anexo C)

  ## Starter Repo — árvore e configuração inicial (Anexo D)

  ---

  ## Conceito de MCP (para referência)

  MCP (Model Context Protocol) padroniza como modelos de IA se conectam a ferramentas externas. Um MCP server expõe:

  - Tools — ações que o modelo pode invocar (ex: ler arquivo, buscar)

  - Resources — dados read-only que o modelo pode acessar

  - Prompts — templates reutilizáveis

  Servers podem rodar localmente — não precisam ser serviços na nuvem.

  ## Reference servers disponíveis (gratuitos e locais)

  Os únicos servers que posso usar são os MCP reference servers oficiais:

  - @modelcontextprotocol/server-filesystem

  - @modelcontextprotocol/server-git

  - @modelcontextprotocol/server-memory

  - @modelcontextprotocol/server-everything

  ## Necessidades do projeto

  O sistema precisa de acesso via MCP para:

  1. Código, specs e skills — ler e escrever arquivos do repositório (src/, specs/, skills/)

  2. Documentação de negócio — ler os documentos da NovaTech em docs/novatech/

  3. Corpus de recuperação — ler os chunks em data/retrieval-corpus/

  4. Histórico e branches — acessar o histórico git do repositório

  5. Memória persistente — armazenar e recuperar decisões de arquitetura e linguagem ubíqua do projeto

  ## Tarefa

  Para cada necessidade acima, faça o mapeamento para o reference server mais adequado. Produza uma tabela com as seguintes colunas:

  | Necessidade | Server | O que ele expõe (Tools / Resources / Prompts) | Quem consome | Pasta / Escopo configurado |

  Depois da tabela, gere o conteúdo completo do arquivo .mcp/mcp.json com todos os servers configurados, usando caminhos relativos ao repositório (ex: ./docs/novatech). Siga o formato e convenções que aparecem no Anexo C como referência.

  Seja preciso: informe os nomes reais das tools expostas por cada server (ex: read_file, write_file, git_log, create_entities). Não invente tools que não existem nesses servers oficiais.

# Prompt 2
Use o servidor filesystem para listar todos os arquivos disponíveis em docs/novatech/ e exibir o nome de cada um.

  Em seguida, escolha o primeiro arquivo da lista, leia seu conteúdo completo com read_file e exiba:
  1. O caminho completo do arquivo lido
  2. As primeiras 200 palavras do conteúdo

  Não resuma nem parafraseie — mostre o texto exatamente como está no arquivo.

# Prompt 3
O que acontece com carga danificada?

# Prompt 4
 Use o servidor git para ler o histórico do repositório e exibir os últimos 5 commits com:
  - Hash curto do commit
  - Autor
  - Data
  - Mensagem do commit

  Em seguida, liste todas as branches existentes no repositório.

# Prompt 5
os  mcps estão configurados para instalar pacotes automaticamente ou precisam de confirmação? se sim, como mitigar?

# Prompt 6
O ./specs e ./skills no mesmo servidor que .src pode estar sujeito a pompt injection? se sim, como mitigar?
