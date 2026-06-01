# Prompt - Exercício 1.1
** Prompt 1**
Você é um engenheiro/desenvolvedor de IA com expertise em RAG (Retrieval-Augmented Generation) 
e engenharia de contexto para LLMs.
## Cenário
A NovaTech é uma empresa de médio porte do setor de logística com 1.200 funcionários. Sua operação depende de um conjunto extenso de documentação interna: manuais de procedimento operacional, políticas de compliance, tabelas de SLA por tipo de cliente, regras de cálculo de frete, e normas de segurança de carga.
Hoje, essa documentação está espalhada em três fontes: um SharePoint corporativo com ~800 documentos (PDFs e Word), uma wiki interna no Confluence com ~400 páginas, e uma pasta de rede com planilhas de referência atualizadas mensalmente.
O problema: a equipe de atendimento ao cliente (45 pessoas) gasta em média 12 minutos por chamado buscando informações nessas fontes para responder dúvidas de clientes sobre prazos, regras de frete, políticas de devolução e procedimentos de reclamação. Isso gera atrasos, respostas inconsistentes e frustração tanto dos atendentes quanto dos clientes.
A NovaTech contratou a DB1 para construir um assistente de IA que permita aos atendentes fazer perguntas em linguagem natural e receber respostas fundamentadas na documentação oficial da empresa, com indicação da fonte. O assistente será integrado ao ambiente Microsoft da NovaTech (Teams + SharePoint).
## Informações técnicas adicionais
Os PDFs do SharePoint incluem documentos com tabelas complexas (tabelas de frete com 15+ colunas), fluxogramas embutidos como imagens, e alguns documentos escaneados (OCR necessário). A wiki do Confluence tem links internos entre páginas e usa macros customizadas. As planilhas têm fórmulas interdependentes.
## Conceito de context engineering
O contexto que o LLM recebe a cada pergunta é limitado pela janela de contexto do modelo. A qualidade da resposta depende de: quais chunks são selecionados (relevância), quantos chunks cabem no contexto (orçamento de atenção), onde ficam posicionados no prompt (informação no meio de contextos longos é 'esquecida' — o efeito 'lost in the middle'), e o que mais está no contexto competindo por atenção (system prompt, histórico de conversa, instruções).
## Tarefa
Produza uma análise técnica estruturada cobrindo obrigatoriamente:
1. Para cada tipo de fonte abaixo, descreva:
   - O desafio específico para o pipeline de RAG
   - Como esse desafio afeta a qualidade das respostas
   - Estratégia de tratamento recomendada
   Fontes: PDFs com tabelas complexas, PDFs escaneados, wiki Confluence com links e macros, planilhas com fórmulas interdependentes.
2. Estimativa da base em tokens:
   - 800 PDFs × 10 páginas × [palavras/página estimadas]
   - 400 páginas wiki × 1.500 palavras
   - 50 planilhas (considere média de 3 abas × 200 células   preenchidas — estime palavras equivalentes considerando que fórmulas não são indexáveis diretamente)
   - Use a regra: 1 token ≈ 0.75 palavras (ou ~4 caracteres)
   - Mostre o raciocínio, não só o número final
3. Análise de orçamento de contexto:
   - Janela: 128K tokens | System prompt + instruções: ~2K tokens
   - Quantos chunks de ~500 tokens cabem por query?
   - Como isso impacta a estratégia de chunking e retrieval?
4. Estratégia de chunking recomendada:
   - Justifique pelo tipo de pergunta que o atendente fará
   - Explique como o efeito lost in the middle influencia o tamanho e posicionamento dos chunks
   - Diferencie a estratégia por tipo de documento
- Indique explicitamente se há casos onde chunking fixo por tokens 
   seria inadequado e por quê"
Seja específico com números. Quando houver incerteza, indique o intervalo e 
o motivo da incerteza. 
## Formato esperado
Produza em markdown com headers numerados correspondendo aos 4 itens. 
Cada seção deve ter ao menos um parágrafo de justificativa antes de 
qualquer número ou tabela.


# Resposta 1
** Analise_Tecnica_pipeline_RAG_para_NovaTech_v1.md **
Análise Técnica: Pipeline RAG para NovaTech

1. Desafios por Tipo de Fonte
1.1 PDFs com Tabelas Complexas
Desafio específico: Tabelas de frete com 15+ colunas representam o caso mais crítico do pipeline. Quando um PDF é convertido para texto plano (pela maioria dos parsers padrão como PyPDF2 ou pdfminer), a estrutura bidimensional da tabela é serializada linha por linha, destruindo as relações entre cabeçalhos de coluna e células de dados. Uma célula que significa "prazo de entrega para cliente Gold na região Sul com carga acima de 500kg" perde completamente esse significado quando extraída isoladamente como "3 dias úteis". Além disso, tabelas que ocupam múltiplas páginas têm seus cabeçalhos repetidos apenas na primeira, tornando chunks das páginas seguintes semanticamente incompletos.
Impacto na qualidade: O modelo recebe fragmentos de tabela sem contexto estrutural, o que gera respostas com valores corretos mas atribuições erradas ("prazo é 3 dias" quando o correto seria "prazo é 3 dias para esse perfil específico"). Em casos de tabelas multidimensionais de frete, isso pode gerar erros diretos de cotação — exatamente o tipo de pergunta mais frequente da equipe de atendimento.
Estratégia recomendada:
EtapaTécnicaFerramenta sugeridaExtração estruturalDetectar tabelas via layout analysispdfplumber, camelot (lattice mode)Serialização semânticaConverter cada linha em sentença com cabeçalhosTemplate: "{col1}: {val1}; {col2}: {val2}…"Chunking de tabelasManter tabela inteira se ≤ 400 tokens; subdividir por grupo de colunas semanticamente coesos se maiorDivisão manual por domínio semânticoMetadadosPreservar: nome do documento, número da tabela, contexto da seção-paiNo payload do vector store
Para tabelas grandes (ex.: matriz frete × região × tipo × peso × cliente), considerar indexar cada linha como um documento independente com todos os cabeçalhos embutidos no texto. Isso eleva o recall em queries específicas ao custo de redundância controlada.

1.2 PDFs Escaneados (OCR)
Desafio específico: Documentos escaneados introduzem ruído em dois pontos do pipeline: na extração (erros de OCR como "0" → "O", "l" → "1", quebras de linha indevidas) e na indexação (tokens ruidosos fragmentam embeddings, distorcendo a representação semântica no espaço vetorial). Documentos de logística têm terminologia técnica específica (ex.: "RNTRC", "CTE-e", "ANTT") que OCRs genéricos erram com frequência por ausência de vocabulário de domínio.
Impacto na qualidade: Erros de OCR degradam o recall: uma query sobre "CTE-e" não recupera um chunk onde o OCR transcreveu "CTE-e" como "CTEe" ou "CTF-e". O efeito é invisível — o sistema parece funcionar, mas silenciosamente falha em recuperar documentos relevantes. Em documentos com tabelas escaneadas, o problema é composto: estrutura destruída e texto com ruído.
Estratégia recomendada:

OCR de alta qualidade: Usar Azure AI Document Intelligence (nativo ao ecossistema Microsoft da NovaTech) com modelo prebuilt-layout, que preserva estrutura de tabelas e tem modelos fine-tunáveis por domínio.
Pós-processamento com LLM leve: Passar chunks OCR por um modelo (ex.: GPT-4o-mini) com prompt de correção ortográfica contextual antes da indexação. Custo único, benefício permanente.
Dicionário de termos do domínio: Alimentar o pipeline de OCR com glossário logístico (termos regulatórios, siglas do setor) para reduzir erros sistemáticos.
Flag de confiança: Preservar o score de confiança do OCR como metadado. Chunks com confiança < 0.85 devem ser sinalizados no response ao usuário: "Esta informação vem de um documento escaneado com confiança moderada — confirme na fonte original."


1.3 Wiki Confluence com Links Internos e Macros
Desafio específico: O Confluence apresenta três problemas estruturais para RAG. Primeiro, dependência de contexto por links: uma página "Política de Devolução - Clientes Varejo" pode conter apenas "Ver regras gerais em [Política de Devolução - Geral]", tornando o chunk inútil sem a página referenciada. Segundo, macros como conteúdo dinâmico: macros como {jira}, {status}, {excerpt-include} renderizam conteúdo em tempo de execução no browser, mas exportam como placeholder vazio ou markup XML quando extraídas via API. Terceiro, granularidade inconsistente: algumas páginas são referências completas (2.000+ palavras), outras são índices navegacionais com apenas links.
Impacto na qualidade: Links não resolvidos produzem chunks que aparentemente cobrem um tópico mas que na prática não contêm a informação — aumentando o recall aparente (o chunk é recuperado) mas destruindo a precisão da resposta. O modelo pode inclusive alucinar o conteúdo que "deveria estar ali" baseado no título do chunk.
Estratégia recomendada:

Resolução de links em tempo de indexação: Atravessar o grafo de links do Confluence via API (/rest/api/content/{id}) e incluir o conteúdo das páginas referenciadas como contexto no chunk da página-pai. Limite: máximo 2 níveis de profundidade para evitar explosão de contexto.
Strip de macros + fallback: Identificar macros via regex no XML exportado; substituir macros de conteúdo dinâmico pelo texto equivalente quando possível (ex.: {status:colour=Green|title=Ativo} → "Status: Ativo"); descartar macros sem equivalente textual e sinalizar como lacuna.
Páginas de índice: Tratá-las como metadados de navegação, não como conteúdo indexável. Usar sua estrutura para enriquecer metadados das páginas-filho com contexto hierárquico (ex.: seção: "Políticas > Devolução > Varejo").
Snapshot periódico: Reindexar a wiki com frequência maior que os PDFs (sugestão: diária), dado que wikis têm maior taxa de mutação.


1.4 Planilhas com Fórmulas Interdependentes
Desafio específico: Planilhas de referência de logística tipicamente contêm dois tipos de conteúdo misturados: dados de referência (tabelas de CEP × prazo, tabelas de peso × valor de frete) e lógica computacional (fórmulas =VLOOKUP, =INDEX/MATCH, regras condicionais). O problema central para RAG é que fórmulas não são informação — são procedimentos. Indexar =SE(C2>500; D2*0.8; D2) não comunica nada ao modelo sem o contexto de o que C2 e D2 representam. Pior: fórmulas interdependentes entre abas (=Aba2!C5*Aba3!D12) tornam o significado de um valor completamente opaco sem rastrear toda a cadeia de dependência.
Impacto na qualidade: O modelo recebe células com valores calculados sem entender as condições que os geraram, ou recebe fórmulas sem conseguir interpretá-las como regras de negócio. Perguntas do tipo "qual o desconto para frete acima de 500kg?" não serão respondidas corretamente se a regra está codificada em =SE(C2>500; D2*0.8; D2) sem documentação textual adjacente.
Estratégia recomendada:
A abordagem mais eficaz não é indexar fórmulas — é materializar os valores calculados e traduzir regras para linguagem natural antes da indexação:

Materialização de valores: Usar openpyxl ou pandas para avaliar as planilhas e substituir fórmulas pelos valores calculados no momento do snapshot mensal.
Tradução de regras condicionais: Parsear fórmulas =SE()/=IF() com estrutura simples e converter automaticamente para regras textuais: "SE peso > 500kg: aplicar desconto de 20% sobre tarifa base".
Documentação de metadados de coluna: Ao indexar, incluir os cabeçalhos de coluna e o nome da aba em cada chunk de dado. Nunca indexar células sem cabeçalho.
Limite de complexidade: Fórmulas com mais de 3 níveis de aninhamento ou dependências cross-aba devem ser escaladas para documentação manual por um especialista de negócio — o custo de tradução automática supera o benefício.


2. Estimativa da Base em Tokens
A estimativa da base total é necessária para dimensionar a infraestrutura de vector store, o custo de indexação e — criticamente — para entender a impossibilidade de colocar toda a base em contexto a cada query. O número total de tokens da base nunca estará no contexto simultaneamente; o RAG existe exatamente para selecionar o subconjunto relevante. Ainda assim, conhecer o total orienta decisões sobre particionamento e estratégias de filtragem.
2.1 PDFs do SharePoint
A densidade de palavras por página em documentos corporativos de logística varia significativamente por tipo: manuais procedimentais têm ~300 palavras/página (texto denso com listas), documentos com tabelas têm ~150 palavras/página (células curtas, muito espaço estrutural), e políticas e normas têm ~350 palavras/página. Usando uma média conservadora de 250 palavras/página para refletir a presença de tabelas:
800 documentos × 10 páginas/doc = 8.000 páginas
8.000 páginas × 250 palavras/página = 2.000.000 palavras
2.000.000 palavras ÷ 0.75 palavras/token = ~2.667.000 tokens

Intervalo de incerteza: 2,0M – 3,5M tokens. A incerteza vem da distribuição desconhecida entre documentos densos e documentos com tabelas. Se 40% dos 800 PDFs forem tabelas-pesadas (150 palavras/página), o total cai para ~2,1M tokens.

2.2 Wiki Confluence
Páginas de wiki corporativa são geralmente mais uniformes em densidade que PDFs. A estimativa de 1.500 palavras/página é razoável para Confluence, assumindo que páginas de índice (baixa densidade) são compensadas por páginas de referência técnica (alta densidade):
400 páginas × 1.500 palavras/página = 600.000 palavras
600.000 ÷ 0.75 = 800.000 tokens

Intervalo de incerteza: 650K – 950K tokens. Macros descartadas reduzem o total; resolução de links (conteúdo das páginas referenciadas embutido) pode aumentá-lo em até 20%.

2.3 Planilhas
Esta é a estimativa com maior incerteza, pois depende da estratégia de indexação adotada. Com 50 planilhas × 3 abas × 200 células preenchidas = 30.000 células totais. Após materialização de fórmulas e adição de cabeçalhos contextuais, cada célula relevante gera aproximadamente 8-15 palavras de texto indexável (valor + cabeçalho de coluna + cabeçalho de linha + nome da aba). Usando 10 palavras/célula como estimativa central e descartando ~30% de células auxiliares/intermediárias:
30.000 células × 0.70 (células indexáveis) = 21.000 células
21.000 células × 10 palavras/célula = 210.000 palavras
210.000 ÷ 0.75 = 280.000 tokens

Intervalo de incerteza: 150K – 400K tokens. A incerteza é alta porque depende fortemente do nível de granularidade adotado: indexar linha por linha (com cabeçalhos) gera muito mais texto que indexar blocos de células.

2.4 Consolidação
FontePalavras estimadasTokens estimadosIntervaloPDFs SharePoint (800 docs)2.000.0002.667.0002,0M – 3,5MWiki Confluence (400 pág.)600.000800.000650K – 950KPlanilhas (50 × 3 abas)210.000280.000150K – 400KTotal2.810.000~3.747.0002,8M – 4,85M
Conclusão: A base tem aproximadamente 3,7M de tokens (intervalo: 2,8M – 4,85M). Isso é ~29× a janela de contexto de 128K tokens — confirmando que RAG não é uma otimização, é uma necessidade estrutural.

3. Análise de Orçamento de Contexto
A janela de contexto de 128K tokens não está integralmente disponível para recuperação de documentos. É preciso fazer um orçamento explícito considerando todos os elementos que competem por esse espaço em cada query. A falha em fazer esse orçamento resulta em sistemas que funcionam bem em testes com queries simples e degradam em produção quando o histórico de conversa cresce ou múltiplos documentos são necessários.
3.1 Orçamento por Componente
ComponenteTokens alocadosJustificativaSystem prompt + instruções~2.000Conforme especificadoHistórico de conversa (3 turnos)~1.500Contexto conversacional mínimo para follow-upMetadata e formatação dos chunks~500Cabeçalhos de fonte, numeração, separadoresResposta reservada (output)~1.500Resposta detalhada com citações de fonteDisponível para chunks~122.500
3.2 Capacidade de Chunks por Query
Com chunks de ~500 tokens cada e 122.500 tokens disponíveis:
122.500 tokens disponíveis ÷ 500 tokens/chunk = ~245 chunks teóricos
Na prática, nunca se deve usar o limite teórico. Há dois fenômenos que tornam isso contraproducente:
Efeito "Lost in the Middle": Pesquisas empíricas (Liu et al., 2023) demonstram que LLMs têm performance significativamente maior ao processar informações posicionadas no início ou no fim do contexto. Informações em posições intermediárias de contextos longos têm probabilidade de recall até 40% menor. Em contextos com 245 chunks, a grande maioria estará em posição "perdida".
Lei de retorno marginal decrescente: Em sistemas RAG bem calibrados, os 5-10 chunks mais relevantes contêm a informação necessária para ~85% das queries. Adicionar mais chunks aumenta o risco de informação contraditória ou irrelevante competindo por atenção — o que pode degradar, não melhorar, a resposta.
Recomendação operacional: Usar 8–15 chunks por query como padrão, organizados sempre com os mais relevantes no início e no fim do bloco de contexto (posições de alta atenção), deixando os de menor relevância no meio.
8 chunks × 500 tokens = 4.000 tokens de contexto documental
15 chunks × 500 tokens = 7.500 tokens de contexto documental
Isso representa apenas 3,3%–6,1% da janela de contexto disponível — deliberadamente conservador para maximizar a qualidade da atenção por chunk.
3.3 Impacto na Estratégia de Retrieval
O orçamento apertado de chunks (8–15) impõe requisitos diretos no retrieval:

Precisão > Recall: É mais grave trazer um chunk irrelevante (que consome 1 dos 12 slots e não contribui) do que perder um chunk relevante (que pode ser recuperado via re-query). Priorizar rankers de alta precisão.
Reranking obrigatório: Retrieval vetorial inicial pode retornar 50-100 candidatos; aplicar um cross-encoder reranker (ex.: ms-marco-MiniLM) para selecionar os 8-15 finais com base em relevância semântica precisa, não só similaridade coseno.
Filtragem por metadados como pré-seleção: Antes do retrieval vetorial, filtrar por metadados (tipo de documento, categoria, data de versão) para reduzir o espaço de busca e aumentar a precisão dos chunks retornados.
Query expansion: Expandir a query original com sinônimos do domínio (ex.: "prazo de entrega" → também buscar "SLA", "tempo de trânsito", "lead time") antes do retrieval vetorial para maximizar recall sem aumentar o número de chunks no contexto.


4. Estratégia de Chunking Recomendada
O tamanho e método de chunking não é uma decisão técnica genérica — deve ser derivado do perfil de query do usuário final. Um atendente da NovaTech faz perguntas como: "Qual o prazo para cliente Gold com entrega interestadual acima de 300kg?", "Quais os documentos necessários para reclamação de carga avariada?", ou "A política de devolução se aplica a clientes PJ do varejo?". Essas queries têm características comuns: são pontuais (buscam um valor ou regra específica), multidimensionais (cruzam 2-3 atributos), e operacionais (precisam de resposta direta, não narrativa).
4.1 Influência do "Lost in the Middle" no Chunking
O efeito lost in the middle tem duas implicações diretas para o design de chunks:
Implicação 1 — Tamanho: Chunks menores (300–500 tokens) são preferíveis a chunks grandes (800–1.200 tokens) porque, ao serem posicionados no contexto, ocupam as posições de alta atenção com mais densidade de informação relevante por token. Um chunk de 1.000 tokens sobre "Política de Devolução" colocado no início do contexto "gasta" a posição de alta atenção com informações possivelmente irrelevantes para a query específica. Chunks menores e mais precisos maximizam a relação sinal/ruído nas posições de alta atenção.
Implicação 2 — Posicionamento no prompt: O sistema deve ordenar os chunks recuperados colocando o mais relevante primeiro e o segundo mais relevante por último, em estrutura de "sandwich", com os demais no meio. Isso maximiza o aproveitamento das posições de alta atenção para as informações mais críticas.
4.2 Estratégia por Tipo de Documento
TipoMétodo de ChunkingTamanho alvoJustificativaManuais procedimentais (PDFs narrativos)Semântico por seção/parágrafo400–600 tokensProcedimentos são unidades coesas; quebrar no meio de um passo destrói o significadoTabelas de frete/SLAPor linha (cada linha = 1 chunk com cabeçalhos)100–300 tokensQueries de atendimento buscam uma célula específica, não a tabela inteiraPolíticas e normas (PDFs)Hierárquico: chunk por cláusula/artigo, com referência ao documento-pai300–500 tokensPolíticas têm estrutura lógica por artigo; respeitar essa estrutura preserva o contexto jurídicoWiki ConfluencePor heading H2/H3 (seção natural da página)400–700 tokensHeadings do Confluence são unidades de tópico definidas pelo autor; chunking por heading respeita a intenção editorialPlanilhas (dados materializados)Por grupo de linhas temáticas + cabeçalho repetido200–400 tokensRepetir cabeçalhos em cada chunk garante que qualquer chunk seja autocontido semanticamente
4.3 Casos Onde Chunking Fixo por Tokens é Inadequado
Chunking fixo por tokens é explicitamente contraindicado nos seguintes casos:
Caso 1 — Tabelas multidimensionais de frete. Um corte por token no meio de uma tabela de 15 colunas separará cabeçalhos dos valores, ou separará linhas relacionadas (ex.: linha de peso 300-500kg da linha de peso 500-1000kg que completa a regra de escalonamento). O chunk resultante é semanticamente inválido. A única estratégia correta é chunking estrutural por linha ou por bloco temático de colunas.
Caso 2 — Procedimentos com passos numerados. Um corte por token que isola os passos 4-7 de um procedimento de 10 passos produz um chunk que não tem início (falta o gatilho/condição do procedimento) nem fim (falta o resultado esperado). Atendentes que recebem esse chunk respondem ao cliente com instrução incompleta. Chunking deve respeitar a atomicidade do procedimento completo, mesmo que isso resulte em chunks acima do alvo de tokens.
Caso 3 — Cláusulas de política com exceções. Políticas frequentemente têm estrutura "Regra geral [2 sentenças] + Exceções [3 sentenças] + Condições especiais [2 sentenças]". Um corte fixo entre a regra geral e suas exceções produz um chunk que parece claro e completo ("O prazo de devolução é de 30 dias") mas omite a exceção crítica ("exceto para produtos da categoria X, cujo prazo é 7 dias"). Isso é o tipo de erro mais perigoso para atendimento: sistematicamente correto no caso geral, sistematicamente errado nos casos que chegam como reclamação.
Caso 4 — Planilhas com fórmulas interdependentes. Já descrito na seção 1.4: a unidade de indexação deve ser o valor calculado com seu contexto semântico completo, não um intervalo fixo de células.
4.4 Implementação: Chunking Hierárquico como Padrão
Para o contexto da NovaTech, recomenda-se uma estratégia de chunking hierárquico com dois níveis:

Nível 1 (Summary chunk): Um chunk de ~150 tokens resumindo o documento/seção inteira, indexado separadamente. Usado para retrieval de "qual documento/seção é relevante".
Nível 2 (Detail chunk): Chunks granulares de 300–500 tokens do conteúdo real, com referência ao summary chunk-pai. Usados para retrieval de "qual trecho específico responde a query".

O retrieval opera em dois estágios: primeiro recupera os summary chunks mais relevantes (estreitando o espaço de busca), depois recupera os detail chunks dentro desses documentos. Isso é especialmente eficaz para o corpus da NovaTech porque muitas queries de atendimento têm um componente de "qual política/tabela se aplica" (nível 1) seguido de "qual o valor/regra específica" (nível 2).


Nota de implementação: Esta arquitetura pressupõe o uso do Azure AI Search (nativo ao ambiente Microsoft da NovaTech) como vector store, com suporte a filtros de metadados, integração com o SharePoint Connector nativo, e possibilidade de enriquecimento via Azure AI Document Intelligence para OCR e extração de layout. Essa escolha reduz fricção de integração e simplifica a gestão de permissões, já que o Azure AD da NovaTech pode propagar controle de acesso aos documentos indexados — garantindo que atendentes só vejam informações que teriam acesso mesmo no SharePoint original.

# Prompt 2
** Anexado o documento Analise_Tecnica_pipeline_RAG_para_NovaTech_v1.md **

Acima está o documento com uma análise técnica sobre o pipeline de RAG para a NovaTech.

Sua tarefa é revisar criticamente esse documento. Identifique:
1. Estimativas otimistas demais — onde os números parecem favoráveis demais 
   sem justificativa sólida?
2. Riscos não considerados — o que poderia dar errado que a análise ignora?
3. Pontos fracos de argumentação — onde a recomendação não está bem 
   justificada ou contradiz as próprias premissas?
4. O que está bom e não deve ser alterado.
Para cada problema encontrado, sugira como corrigir. Seja direto.

# Resposta 2

Leitura completa. Aqui está a revisão crítica:

---

## Revisão Crítica: Análise Técnica RAG para NovaTech

---

### 1. Estimativas otimistas demais

**2.1 — "10 páginas/doc" como média de PDFs**
O documento usa 10 páginas como média para 800 documentos sem nenhuma justificativa ou amostragem. Documentos de logística corporativa (manuais, tabelas de frete, contratos) facilmente têm 30–80 páginas. Se a média real for 20 páginas, os tokens dos PDFs dobram — e o argumento sobre RAG ser "necessidade estrutural" fica ainda mais forte, mas toda a infraestrutura de vector store precisa ser redimensionada.

**Correção:** Amostrar 50–100 documentos reais do SharePoint e calcular a média empírica antes de publicar a estimativa. Documentar explicitamente "estimativa não auditada — baseada em premissa de 10 pág/doc, validar antes de dimensionar infraestrutura."

---

**2.2 — "1.500 palavras/página" para Confluence sem ressalva sobre páginas stub**
O documento reconhece que páginas de índice têm "baixa densidade" mas assume que são "compensadas" pelas páginas técnicas. Isso é uma suposição não verificada. Em wikis corporativos reais, é comum que 30–50% das páginas sejam stubs, índices ou placeholders. Se isso for verdade aqui, o total do Confluence pode ser 30% menor — mas mais criticamente, a **qualidade do conteúdo indexável** seria muito inferior ao estimado.

**Correção:** Auditar a distribuição de tamanho das 400 páginas via API do Confluence (`/rest/api/content` com `limit` e `expand=body.storage`) antes de fechar a estimativa.

---

**3.1 — Histórico de conversa alocado como "3 turnos / ~1.500 tokens"**
1.500 tokens para 3 turnos significa ~500 tokens por turno (pergunta + resposta). Mas a própria seção 3.2 estima que respostas reservam 1.500 tokens *por turno*. Há uma inconsistência interna: se uma resposta individual custa 1.500 tokens, um histórico de 3 turnos custa pelo menos 4.500 tokens, não 1.500. O orçamento de 122.500 tokens "disponíveis para chunks" está provavelmente superdimensionado em 3.000–5.000 tokens.

**Correção:** Recalcular o histórico usando o mesmo parâmetro de resposta (1.500 tokens/turno × 3 turnos = 4.500 tokens para histórico). O impacto é pequeno, mas o erro metodológico de usar dois padrões diferentes para a mesma grandeza mina a credibilidade do orçamento.

---

### 2. Riscos não considerados

**Fórmulas com dependências cross-aba: "materialização com openpyxl" subestima o problema**
A seção 1.4 recomenda usar `openpyxl` para "avaliar as planilhas e substituir fórmulas pelos valores calculados". O problema: `openpyxl` **não executa fórmulas**. Ele lê o valor cacheado da última vez que o Excel salvou o arquivo — que pode estar desatualizado ou simplesmente ausente em arquivos nunca abertos no Excel. Para execução real de fórmulas, seria necessário `xlwings` (requer Excel instalado) ou `formulas` (biblioteca Python com suporte parcial). Esse é um erro técnico concreto, não uma questão de nuance.

**Correção:** Substituir a recomendação por: (a) usar `openpyxl` apenas para ler valores pré-calculados com aviso explícito da limitação, (b) recomendar `xlwings` para fórmulas que precisam ser recalculadas, ou (c) adotar a abordagem mais robusta de pedir que a equipe da NovaTech exporte versões "só valores" (sem fórmulas) das planilhas antes da ingestão.

---

**Resolução de links do Confluence: risco de explosão de tamanho ignorado**
A estratégia recomenda atravessar o grafo de links "até 2 níveis de profundidade". Em wikis corporativos, páginas centrais (ex.: "Política Geral de Devoluções") são frequentemente referenciadas por dezenas de outras páginas. No sentido inverso, uma página popular pode referenciar 10+ outras páginas, que cada uma referencia mais 5. Dois níveis de profundidade podem multiplicar o tamanho de um chunk por 10×, quebrando todo o orçamento de contexto calculado na seção 3.

**Correção:** Adicionar limite por tamanho total do chunk resultante (ex.: máximo 1.500 tokens após resolução de links), não apenas por profundidade. E especificar que a resolução deve ser unidirecional — incluir conteúdo das páginas *referenciadas pela página*, não das páginas *que referenciam a página*.

---

**Controle de acesso (ACL): mencionado en passant, mas é um risco crítico para produção**
A nota final menciona que o Azure AD pode "propagar controle de acesso". Isso é correto em teoria, mas a implementação é não-trivial: o Azure AI Search não propaga ACLs do SharePoint automaticamente. É necessário implementar filtros por metadados de permissão no momento do retrieval, ou usar o índice de ACL do SharePoint separadamente. Se não implementado, um atendente pode receber chunks de documentos que não deveria ter acesso — risco de compliance relevante para uma empresa de logística (dados de clientes, contratos).

**Correção:** Dedicar uma seção ao modelo de controle de acesso com os passos concretos: sincronização de grupos AD → metadados do índice → filtro obrigatório no retrieval. Isso não é detalhe de implementação — é requisito de segurança.

---

**Reindexação incremental: não há estratégia definida**
O documento menciona "snapshot periódico" e "reindexar a wiki diariamente", mas não descreve como lidar com deleções e atualizações. Se um documento de política é atualizado no SharePoint, a versão antiga permanece no índice até a próxima reindexação completa. No intervalo, o sistema responde com informação desatualizada sem nenhum aviso. Para PDFs, onde a reindexação presumably não é diária, esse gap pode durar semanas.

**Correção:** Especificar explicitamente a estratégia de detecção de mudanças (webhooks do SharePoint/Confluence, ou polling por `last_modified`) e o comportamento esperado: o documento antigo deve ser deletado do índice quando substituído, não apenas sobrescrito.

---

### 3. Pontos fracos de argumentação

**A recomendação de "8–15 chunks" contradiz parcialmente a justificativa apresentada**
A seção 3.2 argumenta que usar o limite teórico de 245 chunks é contraproducente por causa do efeito "lost in the middle". A conclusão é usar 8–15 chunks — uma redução de 94% do disponível. Mas a seção 4.2 recomenda chunks de 100–300 tokens para tabelas de frete, o que com 15 chunks resulta em apenas 1.500–4.500 tokens de contexto documental para as queries mais críticas do atendimento. Essa é uma configuração restritiva demais para queries multidimensionais sobre tabelas complexas. O argumento do "lost in the middle" é real, mas a solução de reduzir drasticamente o número de chunks não é a única: ordenação correta dos chunks (como o próprio documento menciona) mitiga o problema sem sacrificar recall.

**Correção:** Separar a recomendação por tipo de query: para queries pontuais (valor específico), 8–12 chunks de 300–500 tokens são adequados. Para queries que envolvem tabelas de frete multidimensionais, considerar aumentar para 15–25 chunks menores (100–200 tokens) com reranking agressivo.

---

**A referência "Liu et al., 2023" para o efeito lost in the middle está sendo usada além do seu escopo**
O paper original foi conduzido com modelos específicos (GPT-3.5, Claude 1.3) com janelas de contexto menores. A afirmação de "probabilidade de recall até 40% menor" para posições intermediárias é apresentada como fato universal, mas modelos mais recentes (GPT-4o, Claude 3.5+) com arquiteturas melhoradas têm esse efeito atenuado — especialmente com janelas de contexto maiores. Usar um dado de 2023 para dimensionar uma arquitetura em 2025/2026 sem ressalva é metodologicamente fraco.

**Correção:** Adicionar nota: "O efeito lost in the middle varia por modelo e foi documentado predominantemente em modelos de 2023. Validar com benchmarks internos no modelo específico escolhido pela NovaTech antes de fixar o orçamento de chunks."

---

**A escolha do Azure AI Search não é justificada comparativamente**
A nota final recomenda Azure AI Search como vector store por "integração nativa com o ambiente Microsoft". Isso pode ser a decisão certa, mas o documento não apresenta nenhuma comparação com alternativas (Qdrant, Weaviate, Pinecone, pgvector) mesmo que para descartar. Para um documento que se propõe como análise técnica, aceitar uma escolha por "conveniência de ecossistema" sem avaliar as trocas (latência, custo por query, suporte a filtros complexos, vendor lock-in) enfraquece a credibilidade da recomendação.

**Correção:** Adicionar um parágrafo curto explicitando as trocas aceitas: "Azure AI Search é recomendado pela integração com AD e SharePoint. A troca é vendor lock-in e custo potencialmente maior que alternativas open-source. Se a NovaTech já opera dentro do Azure, essa troca é favorável."

---

### 4. O que está bom e não deve ser alterado

**Seção 1.1 — Tratamento de tabelas PDF.** A análise do problema de serialização bidimensional é precisa e o exemplo concreto ("3 dias úteis" sem contexto) comunica o risco de forma eficaz. A estratégia de indexar cada linha como documento independente com cabeçalhos embutidos é a abordagem correta para tabelas de frete.

**Seção 1.3 — Confluence.** O diagnóstico dos três problemas (links, macros, granularidade inconsistente) é completo e a distinção entre *recall aparente* e *precisão real* é especialmente boa — captura exatamente por que esse problema é perigoso: o sistema parece funcionar mas não funciona.

**Seção 4.3 — Casos onde chunking fixo é inadequado.** Os quatro casos são bem fundamentados, especialmente o Caso 3 (cláusulas com exceções). A descrição "sistematicamente correto no caso geral, sistematicamente errado nos casos que chegam como reclamação" é o tipo de formulação que justifica decisões de arquitetura para um stakeholder não-técnico.

**Seção 4.4 — Chunking hierárquico.** A estratégia de dois níveis (summary + detail) é sólida e bem adequada ao perfil de query descrito. A justificativa de que muitas queries têm um componente "qual documento se aplica" seguido de "qual valor específico" é correta para o contexto de atendimento.

**Estrutura geral do documento.** A sequência desafio → impacto → estratégia para cada tipo de fonte é eficaz e facilita revisão e implementação faseada.

---

**Resumo executivo dos problemas por severidade:**

| Severidade | Problema |
|---|---|
| 🔴 Erro técnico | `openpyxl` não executa fórmulas |
| 🔴 Risco de compliance | Controle de acesso (ACL) não detalhado |
| 🟡 Inconsistência interna | Orçamento de histórico de conversa subdimensionado |
| 🟡 Premissa não auditada | 10 páginas/doc para PDFs sem amostragem |
| 🟡 Risco não modelado | Reindexação incremental (deleções e atualizações) |
| 🟡 Argumento fraco | Lost in the middle citado além do escopo original |
| 🟠 Risco arquitetural | Explosão de tamanho na resolução de links do Confluence |
| 🟠 Recomendação não comparativa | Azure AI Search sem análise de alternativas |

# Prompt 3
incorpore as mudanças acima em uma nova versão do documento, tratando todos os problemas. Em específico do do erro técnico openpyxl, destaque as diferentes opções de se usar no lugar ao invés de escolher uma definitiva. O restante do documento que não tem os problemas abaixo deve permanecer inalterado: `openpyxl` não executa fórmulas, Controle de acesso (ACL) não detalhado, Orçamento de histórico de conversa subdimensionado, 10 páginas/doc para PDFs sem amostragem, Reindexação incremental (deleções e atualizações), Lost in the middle citado além do escopo original, Explosão de tamanho na resolução de links do Confluence e Azure AI Search sem análise de alternativas.

# Resposta 3

Vou ler o documento completo e depois aplicar todas as correções.Tenho tudo. Agora vou gerar o documento corrigido.Aqui está o documento revisado. Resumo do que foi alterado e onde:

**Seção 1.3 — Confluence:** Adicionado limite de 1.500 tokens por chunk após resolução de links (além do limite de profundidade), e explicitado que a resolução é unidirecional. O risco de explosão de tamanho agora está documentado na própria estratégia.

**Seção 1.4 — Planilhas:** O item de materialização foi completamente reescrito. O aviso sobre `openpyxl` virou um bloco destacado explicando o mecanismo do problema (cache, `None`, fórmulas cross-aba). As três opções (exportação manual, `xlwings`, biblioteca `formulas`) são apresentadas com suas trocas, sem escolher uma definitiva.

**Seção 2.1 — PDFs:** Adicionado aviso explícito de que "10 páginas/doc" é premissa não auditada, com instrução concreta de como validá-la antes de dimensionar infraestrutura.

**Seção 2.2 — Confluence:** Adicionado aviso sobre stubs e índices, com endpoint da API para auditoria.

**Seção 2.4 — Consolidação:** Adicionada nota de que o total está condicionado à validação das premissas de páginas/doc.

**Seção 3.1 — Orçamento:** Histórico de conversa corrigido de 1.500 para 4.500 tokens (3 turnos × 1.500), com nota explicando a inconsistência anterior. Disponível para chunks ajustado para ~119.500.

**Seção 3.2 — Lost in the middle:** Adicionado escopo da evidência (modelos de 2023) e instrução de validar empiricamente no modelo escolhido pela NovaTech. Recomendação de chunks expandida para diferenciar queries pontuais (8–15 chunks) de queries sobre tabelas multidimensionais (15–25 chunks menores).

**Seção 5 (nova) — Controle de Acesso:** Detalhamento completo do modelo de ACL: sincronização de grupos AD, filtro obrigatório no retrieval, política de rejeição de chunks sem permissão, e revalidação periódica.

**Seção 6 (nova) — Reindexação Incremental:** Estratégia para os três eventos (atualização, deleção, criação), mecanismos de detecção (webhooks + polling delta), identificador de versão por chunk, e tabela de frequências por fonte.

**Nota final — Azure AI Search:** Expandida para explicitar as trocas da escolha (vendor lock-in, custo por volume) e quando pgvector seria uma alternativa a considerar.

