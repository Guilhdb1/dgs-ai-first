# Análise Técnica: Pipeline RAG para NovaTech

---

## 1. Desafios por Tipo de Fonte

### 1.1 PDFs com Tabelas Complexas

**Desafio específico:** Tabelas de frete com 15+ colunas representam o caso mais crítico do pipeline. Quando um PDF é convertido para texto plano (pela maioria dos parsers padrão como PyPDF2 ou pdfminer), a estrutura bidimensional da tabela é serializada linha por linha, destruindo as relações entre cabeçalhos de coluna e células de dados. Uma célula que significa "prazo de entrega para cliente Gold na região Sul com carga acima de 500kg" perde completamente esse significado quando extraída isoladamente como `"3 dias úteis"`. Além disso, tabelas que ocupam múltiplas páginas têm seus cabeçalhos repetidos apenas na primeira, tornando chunks das páginas seguintes semanticamente incompletos.

**Impacto na qualidade:** O modelo recebe fragmentos de tabela sem contexto estrutural, o que gera respostas com valores corretos mas atribuições erradas ("prazo é 3 dias" quando o correto seria "prazo é 3 dias *para esse perfil específico*"). Em casos de tabelas multidimensionais de frete, isso pode gerar erros diretos de cotação — exatamente o tipo de pergunta mais frequente da equipe de atendimento.

**Estratégia recomendada:**

| Etapa | Técnica | Ferramenta sugerida |
|---|---|---|
| Extração estrutural | Detectar tabelas via layout analysis | `pdfplumber`, `camelot` (lattice mode) |
| Serialização semântica | Converter cada linha em sentença com cabeçalhos | Template: `"{col1}: {val1}; {col2}: {val2}…"` |
| Chunking de tabelas | Manter tabela inteira se ≤ 400 tokens; subdividir por grupo de colunas semanticamente coesos se maior | Divisão manual por domínio semântico |
| Metadados | Preservar: nome do documento, número da tabela, contexto da seção-pai | No payload do vector store |

Para tabelas grandes (ex.: matriz frete × região × tipo × peso × cliente), considerar indexar cada *linha* como um documento independente com todos os cabeçalhos embutidos no texto. Isso eleva o recall em queries específicas ao custo de redundância controlada.

---

### 1.2 PDFs Escaneados (OCR)

**Desafio específico:** Documentos escaneados introduzem ruído em dois pontos do pipeline: na extração (erros de OCR como `"0" → "O"`, `"l" → "1"`, quebras de linha indevidas) e na indexação (tokens ruidosos fragmentam embeddings, distorcendo a representação semântica no espaço vetorial). Documentos de logística têm terminologia técnica específica (ex.: "RNTRC", "CTE-e", "ANTT") que OCRs genéricos erram com frequência por ausência de vocabulário de domínio.

**Impacto na qualidade:** Erros de OCR degradam o recall: uma query sobre "CTE-e" não recupera um chunk onde o OCR transcreveu "CTE-e" como "CTEe" ou "CTF-e". O efeito é invisível — o sistema parece funcionar, mas silenciosamente falha em recuperar documentos relevantes. Em documentos com tabelas escaneadas, o problema é composto: estrutura destruída *e* texto com ruído.

**Estratégia recomendada:**

1. **OCR de alta qualidade:** Usar Azure AI Document Intelligence (nativo ao ecossistema Microsoft da NovaTech) com modelo `prebuilt-layout`, que preserva estrutura de tabelas e tem modelos fine-tunáveis por domínio.
2. **Pós-processamento com LLM leve:** Passar chunks OCR por um modelo (ex.: GPT-4o-mini) com prompt de correção ortográfica contextual *antes* da indexação. Custo único, benefício permanente.
3. **Dicionário de termos do domínio:** Alimentar o pipeline de OCR com glossário logístico (termos regulatórios, siglas do setor) para reduzir erros sistemáticos.
4. **Flag de confiança:** Preservar o score de confiança do OCR como metadado. Chunks com confiança < 0.85 devem ser sinalizados no response ao usuário: *"Esta informação vem de um documento escaneado com confiança moderada — confirme na fonte original."*

---

### 1.3 Wiki Confluence com Links Internos e Macros

**Desafio específico:** O Confluence apresenta três problemas estruturais para RAG. Primeiro, **dependência de contexto por links**: uma página "Política de Devolução - Clientes Varejo" pode conter apenas `"Ver regras gerais em [Política de Devolução - Geral]"`, tornando o chunk inútil sem a página referenciada. Segundo, **macros como conteúdo dinâmico**: macros como `{jira}`, `{status}`, `{excerpt-include}` renderizam conteúdo em tempo de execução no browser, mas exportam como placeholder vazio ou markup XML quando extraídas via API. Terceiro, **granularidade inconsistente**: algumas páginas são referências completas (2.000+ palavras), outras são índices navegacionais com apenas links.

**Impacto na qualidade:** Links não resolvidos produzem chunks que aparentemente cobrem um tópico mas que na prática não contêm a informação — aumentando o *recall aparente* (o chunk é recuperado) mas destruindo a *precisão da resposta*. O modelo pode inclusive alucinar o conteúdo que "deveria estar ali" baseado no título do chunk.

**Estratégia recomendada:**

- **Resolução de links em tempo de indexação:** Atravessar o grafo de links do Confluence via API (`/rest/api/content/{id}`) e incluir o conteúdo das páginas referenciadas como contexto no chunk da página-pai. Limite: máximo 2 níveis de profundidade **e** tamanho total do chunk resultante de no máximo 1.500 tokens após resolução — o que ocorrer primeiro. A resolução deve ser unidirecional: incluir conteúdo das páginas *referenciadas pela página*, não das páginas *que referenciam a página*. Sem esse limite de tamanho, páginas centrais (ex.: "Política Geral de Devoluções") que são referenciadas por dezenas de outras podem gerar chunks que ultrapassam o orçamento de contexto calculado na seção 3.
- **Strip de macros + fallback:** Identificar macros via regex no XML exportado; substituir macros de conteúdo dinâmico pelo texto equivalente quando possível (ex.: `{status:colour=Green|title=Ativo}` → `"Status: Ativo"`); descartar macros sem equivalente textual e sinalizar como lacuna.
- **Páginas de índice:** Tratá-las como metadados de navegação, não como conteúdo indexável. Usar sua estrutura para enriquecer metadados das páginas-filho com contexto hierárquico (ex.: `seção: "Políticas > Devolução > Varejo"`).
- **Snapshot periódico:** Reindexar a wiki com frequência maior que os PDFs (sugestão: diária), dado que wikis têm maior taxa de mutação.

---

### 1.4 Planilhas com Fórmulas Interdependentes

**Desafio específico:** Planilhas de referência de logística tipicamente contêm dois tipos de conteúdo misturados: dados de referência (tabelas de CEP × prazo, tabelas de peso × valor de frete) e lógica computacional (fórmulas `=VLOOKUP`, `=INDEX/MATCH`, regras condicionais). O problema central para RAG é que **fórmulas não são informação — são procedimentos**. Indexar `=SE(C2>500; D2*0.8; D2)` não comunica nada ao modelo sem o contexto de o que C2 e D2 representam. Pior: fórmulas interdependentes entre abas (`=Aba2!C5*Aba3!D12`) tornam o significado de um valor completamente opaco sem rastrear toda a cadeia de dependência.

**Impacto na qualidade:** O modelo recebe células com valores calculados sem entender as condições que os geraram, ou recebe fórmulas sem conseguir interpretá-las como regras de negócio. Perguntas do tipo *"qual o desconto para frete acima de 500kg?"* não serão respondidas corretamente se a regra está codificada em `=SE(C2>500; D2*0.8; D2)` sem documentação textual adjacente.

**Estratégia recomendada:**

A abordagem mais eficaz não é indexar fórmulas — é **materializar os valores calculados** e **traduzir regras para linguagem natural** antes da indexação.

> ⚠️ **Limitação crítica:** `openpyxl` — frequentemente citado para essa tarefa — **não executa fórmulas**. Com `data_only=True`, ele lê o valor em cache da última vez que o arquivo foi salvo no Excel. Esse cache pode ser `None` (arquivos criados ou editados programaticamente, nunca abertos no Excel), estar desatualizado (arquivo editado sem resalvar no Excel), ou ausente para fórmulas cross-aba (referências entre abas são frequentemente `None` mesmo com cache presente). O resultado é silencioso: o pipeline processa sem erros e indexa `None` ou valores obsoletos. Isso invalida a materialização sem que nenhuma exceção seja lançada.

As opções viáveis para materialização, a depender das restrições de infraestrutura da NovaTech, são:

**Opção A — Exportação manual "só valores" (menor custo técnico):**
Solicitar que a equipe da NovaTech exporte as planilhas como versões sem fórmulas antes da ingestão (Excel: *Copiar → Colar especial → Valores*). O pipeline recebe um `.xlsx` com apenas números reais, sem fórmulas. `openpyxl` lê perfeitamente. A desvantagem é dependência de processo manual e risco de esquecimento nas atualizações mensais.

**Opção B — `xlwings` para recálculo programático (mais confiável, requer Excel):**
`xlwings` controla uma instância real do Excel para abrir, recalcular e exportar os valores. Garante que todos os caches estejam atualizados, incluindo fórmulas cross-aba. A desvantagem é a necessidade de Excel instalado no servidor de ingestão — viável se a NovaTech opera em VMs Windows no Azure.

**Opção C — biblioteca `formulas` para fórmulas simples (sem dependência de Excel):**
A biblioteca `formulas` (Python) executa um subconjunto de fórmulas Excel sem Excel instalado: `SE/IF`, `PROCV/VLOOKUP`, operações aritméticas e referências entre abas simples. Cobre a maioria das tabelas de frete com lógica condicional. Falha em fórmulas muito complexas ou específicas do Excel. Recomendada quando a Opção B não for viável e as planilhas tiverem complexidade moderada.

**Independente da opção escolhida para materialização:**

1. **Tradução de regras condicionais:** Parsear fórmulas `=SE()`/`=IF()` com estrutura simples e converter automaticamente para regras textuais: `"SE peso > 500kg: aplicar desconto de 20% sobre tarifa base"`.
2. **Documentação de metadados de coluna:** Ao indexar, incluir os cabeçalhos de coluna e o nome da aba em cada chunk de dado. Nunca indexar células sem cabeçalho.
3. **Limite de complexidade:** Fórmulas com mais de 3 níveis de aninhamento ou dependências cross-aba complexas devem ser escaladas para documentação manual por um especialista de negócio — o custo de tradução automática supera o benefício.

---

## 2. Estimativa da Base em Tokens

A estimativa da base total é necessária para dimensionar a infraestrutura de vector store, o custo de indexação e — criticamente — para entender a impossibilidade de colocar toda a base em contexto a cada query. O número total de tokens da base nunca estará no contexto simultaneamente; o RAG existe exatamente para selecionar o subconjunto relevante. Ainda assim, conhecer o total orienta decisões sobre particionamento e estratégias de filtragem.

### 2.1 PDFs do SharePoint

A densidade de palavras por página em documentos corporativos de logística varia significativamente por tipo: manuais procedimentais têm ~300 palavras/página (texto denso com listas), documentos com tabelas têm ~150 palavras/página (células curtas, muito espaço estrutural), e políticas e normas têm ~350 palavras/página. Usando uma média conservadora de **250 palavras/página** para refletir a presença de tabelas:

```
800 documentos × 10 páginas/doc = 8.000 páginas
8.000 páginas × 250 palavras/página = 2.000.000 palavras
2.000.000 palavras ÷ 0.75 palavras/token = ~2.667.000 tokens
```

> ⚠️ **Premissa não auditada:** A média de **10 páginas/doc** é uma estimativa não verificada. Documentos de logística corporativa (manuais operacionais, contratos, tabelas consolidadas) frequentemente têm 20–80 páginas. Se a média real for 20 páginas, o total de tokens dos PDFs dobra — e toda a infraestrutura de vector store precisa ser redimensionada. **Esta estimativa deve ser validada antes de qualquer decisão de dimensionamento:** amostrar 50–100 documentos reais do SharePoint e calcular a média empírica de páginas por documento.

> **Intervalo de incerteza:** 2,0M – 3,5M tokens (assumindo a premissa de 10 pág/doc). A incerteza adicional vem da distribuição desconhecida entre documentos densos e documentos com tabelas. Se 40% dos 800 PDFs forem tabelas-pesadas (150 palavras/página), o total cai para ~2,1M tokens.

### 2.2 Wiki Confluence

Páginas de wiki corporativa são geralmente mais uniformes em densidade que PDFs. A estimativa de 1.500 palavras/página é razoável para Confluence, assumindo que páginas de índice (baixa densidade) são compensadas por páginas de referência técnica (alta densidade):

```
400 páginas × 1.500 palavras/página = 600.000 palavras
600.000 ÷ 0.75 = 800.000 tokens
```

> ⚠️ **Premissa não verificada:** A compensação entre páginas de índice e páginas técnicas é uma suposição. Em wikis corporativos reais, 30–50% das páginas podem ser stubs, índices ou placeholders — o que reduziria não apenas o total de tokens mas, mais criticamente, a qualidade do conteúdo indexável. Recomenda-se auditar a distribuição de tamanho das 400 páginas via API do Confluence antes de fechar a estimativa: `GET /rest/api/content?limit=200&expand=body.storage`.

> **Intervalo de incerteza:** 650K – 950K tokens. Macros descartadas reduzem o total; resolução de links (conteúdo das páginas referenciadas embutido) pode aumentá-lo em até 20%.

### 2.3 Planilhas

Esta é a estimativa com maior incerteza, pois depende da estratégia de indexação adotada. Com 50 planilhas × 3 abas × 200 células preenchidas = 30.000 células totais. Após materialização de fórmulas e adição de cabeçalhos contextuais, cada célula relevante gera aproximadamente **8-15 palavras** de texto indexável (valor + cabeçalho de coluna + cabeçalho de linha + nome da aba). Usando 10 palavras/célula como estimativa central e descartando ~30% de células auxiliares/intermediárias:

```
30.000 células × 0.70 (células indexáveis) = 21.000 células
21.000 células × 10 palavras/célula = 210.000 palavras
210.000 ÷ 0.75 = 280.000 tokens
```

> **Intervalo de incerteza:** 150K – 400K tokens. A incerteza é alta porque depende fortemente do nível de granularidade adotado: indexar linha por linha (com cabeçalhos) gera muito mais texto que indexar blocos de células.

### 2.4 Consolidação

| Fonte | Palavras estimadas | Tokens estimados | Intervalo |
|---|---|---|---|
| PDFs SharePoint (800 docs) | 2.000.000 | **2.667.000** | 2,0M – 3,5M |
| Wiki Confluence (400 pág.) | 600.000 | **800.000** | 650K – 950K |
| Planilhas (50 × 3 abas) | 210.000 | **280.000** | 150K – 400K |
| **Total** | **2.810.000** | **~3.747.000** | **2,8M – 4,85M** |

**Conclusão:** A base tem aproximadamente **3,7M de tokens** (intervalo: 2,8M – 4,85M). Isso é **~29× a janela de contexto de 128K tokens** — confirmando que RAG não é uma otimização, é uma necessidade estrutural.

> ⚠️ **Este total está sujeito à validação das premissas nas seções 2.1 e 2.2.** Se a média de páginas por PDF for 20 (não 10), o total sobe para ~6M–7M tokens — o que muda decisões sobre particionamento do índice e estratégia de filtragem por metadados, mas não invalida a conclusão de que RAG é necessário.

---

## 3. Análise de Orçamento de Contexto

A janela de contexto de 128K tokens não está integralmente disponível para recuperação de documentos. É preciso fazer um orçamento explícito considerando todos os elementos que competem por esse espaço em cada query. A falha em fazer esse orçamento resulta em sistemas que funcionam bem em testes com queries simples e degradam em produção quando o histórico de conversa cresce ou múltiplos documentos são necessários.

### 3.1 Orçamento por Componente

| Componente | Tokens alocados | Justificativa |
|---|---|---|
| System prompt + instruções | ~2.000 | Conforme especificado |
| Histórico de conversa (3 turnos) | ~4.500 | 3 turnos × ~1.500 tokens/turno (pergunta + resposta); consistente com a alocação de resposta abaixo |
| Metadata e formatação dos chunks | ~500 | Cabeçalhos de fonte, numeração, separadores |
| Resposta reservada (output) | ~1.500 | Resposta detalhada com citações de fonte |
| **Disponível para chunks** | **~119.500** | |

> **Nota de correção:** A versão anterior alocava ~1.500 tokens para o histórico de 3 turnos, enquanto a linha de resposta reservada alocava 1.500 tokens *por turno individual*. Os dois parâmetros usavam padrões inconsistentes para a mesma grandeza. O valor correto para 3 turnos completos (pergunta + resposta cada) é ~4.500 tokens. O espaço disponível para chunks é ~119.500 tokens — diferença de ~3.000 tokens em relação à estimativa anterior, sem impacto relevante na recomendação operacional de 8–15 chunks.

### 3.2 Capacidade de Chunks por Query

Com chunks de ~500 tokens cada e 119.500 tokens disponíveis:

```
119.500 tokens disponíveis ÷ 500 tokens/chunk = ~239 chunks teóricos
```

Na prática, **nunca** se deve usar o limite teórico. Há dois fenômenos que tornam isso contraproducente:

**Efeito "Lost in the Middle":** Pesquisas empíricas (Liu et al., 2023, com modelos como GPT-3.5 e Claude 1.3) demonstram que LLMs têm performance significativamente maior ao processar informações posicionadas no **início** ou no **fim** do contexto. Informações em posições intermediárias de contextos longos têm probabilidade de recall até 40% menor em contextos muito extensos. Em contextos com 239 chunks, a grande maioria estará em posição "perdida".

> ⚠️ **Escopo da evidência:** O efeito lost in the middle foi documentado predominantemente em modelos de 2023 com janelas de contexto menores. Modelos mais recentes (GPT-4o, Claude 3.5+) têm esse efeito atenuado por melhorias arquiteturais. O dado de "40% menor" não deve ser tratado como constante universal — a magnitude varia por modelo. **Recomenda-se validar com benchmarks internos no modelo específico escolhido pela NovaTech** antes de fixar o orçamento de chunks com base nesse número. A recomendação de limitar chunks continua válida, mas a calibração exata deve ser empírica.

**Lei de retorno marginal decrescente:** Em sistemas RAG bem calibrados, os 5-10 chunks mais relevantes contêm a informação necessária para ~85% das queries. Adicionar mais chunks aumenta o risco de informação contraditória ou irrelevante competindo por atenção — o que pode degradar, não melhorar, a resposta.

**Recomendação operacional:** Usar como ponto de partida **8–15 chunks por query** para queries pontuais (valor ou regra específica), e **15–25 chunks menores (100–200 tokens)** para queries que envolvem tabelas de frete multidimensionais — onde o recall sobre múltiplas dimensões é crítico e reranking agressivo compensa o volume maior. Em ambos os casos, organizar sempre com os chunks mais relevantes no início e no fim do bloco de contexto (posições de alta atenção), deixando os de menor relevância no meio.

```
8 chunks × 500 tokens  = 4.000 tokens de contexto documental
15 chunks × 500 tokens = 7.500 tokens de contexto documental
25 chunks × 150 tokens = 3.750 tokens de contexto documental (tabelas)
```

### 3.3 Impacto na Estratégia de Retrieval

O orçamento apertado de chunks impõe requisitos diretos no retrieval:

- **Precisão > Recall:** É mais grave trazer um chunk irrelevante (que consome 1 dos 12 slots e não contribui) do que perder um chunk relevante (que pode ser recuperado via re-query). Priorizar rankers de alta precisão.
- **Reranking obrigatório:** Retrieval vetorial inicial pode retornar 50-100 candidatos; aplicar um **cross-encoder reranker** (ex.: `ms-marco-MiniLM`) para selecionar os chunks finais com base em relevância semântica precisa, não só similaridade coseno.
- **Filtragem por metadados como pré-seleção:** Antes do retrieval vetorial, filtrar por metadados (tipo de documento, categoria, data de versão) para reduzir o espaço de busca e aumentar a precisão dos chunks retornados.
- **Query expansion:** Expandir a query original com sinônimos do domínio (ex.: "prazo de entrega" → também buscar "SLA", "tempo de trânsito", "lead time") antes do retrieval vetorial para maximizar recall sem aumentar o número de chunks no contexto.

---

## 4. Estratégia de Chunking Recomendada

O tamanho e método de chunking não é uma decisão técnica genérica — deve ser derivado do **perfil de query do usuário final**. Um atendente da NovaTech faz perguntas como: *"Qual o prazo para cliente Gold com entrega interestadual acima de 300kg?"*, *"Quais os documentos necessários para reclamação de carga avariada?"*, ou *"A política de devolução se aplica a clientes PJ do varejo?"*. Essas queries têm características comuns: são **pontuais** (buscam um valor ou regra específica), **multidimensionais** (cruzam 2-3 atributos), e **operacionais** (precisam de resposta direta, não narrativa).

### 4.1 Influência do "Lost in the Middle" no Chunking

O efeito lost in the middle tem duas implicações diretas para o design de chunks:

**Implicação 1 — Tamanho:** Chunks menores (300–500 tokens) são preferíveis a chunks grandes (800–1.200 tokens) porque, ao serem posicionados no contexto, ocupam as posições de alta atenção com mais densidade de informação relevante por token. Um chunk de 1.000 tokens sobre "Política de Devolução" colocado no início do contexto "gasta" a posição de alta atenção com informações possivelmente irrelevantes para a query específica. Chunks menores e mais precisos maximizam a relação sinal/ruído nas posições de alta atenção.

**Implicação 2 — Posicionamento no prompt:** O sistema deve ordenar os chunks recuperados colocando o mais relevante primeiro e o segundo mais relevante por último, em estrutura de "sandwich", com os demais no meio. Isso maximiza o aproveitamento das posições de alta atenção para as informações mais críticas.

### 4.2 Estratégia por Tipo de Documento

| Tipo | Método de Chunking | Tamanho alvo | Justificativa |
|---|---|---|---|
| Manuais procedimentais (PDFs narrativos) | Semântico por seção/parágrafo | 400–600 tokens | Procedimentos são unidades coesas; quebrar no meio de um passo destrói o significado |
| Tabelas de frete/SLA | Por linha (cada linha = 1 chunk com cabeçalhos) | 100–300 tokens | Queries de atendimento buscam uma célula específica, não a tabela inteira |
| Políticas e normas (PDFs) | Hierárquico: chunk por cláusula/artigo, com referência ao documento-pai | 300–500 tokens | Políticas têm estrutura lógica por artigo; respeitar essa estrutura preserva o contexto jurídico |
| Wiki Confluence | Por heading H2/H3 (seção natural da página) | 400–700 tokens | Headings do Confluence são unidades de tópico definidas pelo autor; chunking por heading respeita a intenção editorial |
| Planilhas (dados materializados) | Por grupo de linhas temáticas + cabeçalho repetido | 200–400 tokens | Repetir cabeçalhos em cada chunk garante que qualquer chunk seja autocontido semanticamente |

### 4.3 Casos Onde Chunking Fixo por Tokens é Inadequado

**Chunking fixo por tokens é explicitamente contraindicado nos seguintes casos:**

**Caso 1 — Tabelas multidimensionais de frete.** Um corte por token no meio de uma tabela de 15 colunas separará cabeçalhos dos valores, ou separará linhas relacionadas (ex.: linha de peso 300-500kg da linha de peso 500-1000kg que completa a regra de escalonamento). O chunk resultante é semanticamente inválido. A única estratégia correta é chunking estrutural por linha ou por bloco temático de colunas.

**Caso 2 — Procedimentos com passos numerados.** Um corte por token que isola os passos 4-7 de um procedimento de 10 passos produz um chunk que não tem início (falta o gatilho/condição do procedimento) nem fim (falta o resultado esperado). Atendentes que recebem esse chunk respondem ao cliente com instrução incompleta. Chunking deve respeitar a atomicidade do procedimento completo, mesmo que isso resulte em chunks acima do alvo de tokens.

**Caso 3 — Cláusulas de política com exceções.** Políticas frequentemente têm estrutura `"Regra geral [2 sentenças] + Exceções [3 sentenças] + Condições especiais [2 sentenças]"`. Um corte fixo entre a regra geral e suas exceções produz um chunk que parece claro e completo ("O prazo de devolução é de 30 dias") mas omite a exceção crítica ("exceto para produtos da categoria X, cujo prazo é 7 dias"). Isso é o tipo de erro mais perigoso para atendimento: sistematicamente correto no caso geral, sistematicamente errado nos casos que chegam como reclamação.

**Caso 4 — Planilhas com fórmulas interdependentes.** Já descrito na seção 1.4: a unidade de indexação deve ser o valor calculado com seu contexto semântico completo, não um intervalo fixo de células.

### 4.4 Implementação: Chunking Hierárquico como Padrão

Para o contexto da NovaTech, recomenda-se uma estratégia de **chunking hierárquico com dois níveis**:

- **Nível 1 (Summary chunk):** Um chunk de ~150 tokens resumindo o documento/seção inteira, indexado separadamente. Usado para retrieval de "qual documento/seção é relevante".
- **Nível 2 (Detail chunk):** Chunks granulares de 300–500 tokens do conteúdo real, com referência ao summary chunk-pai. Usados para retrieval de "qual trecho específico responde a query".

O retrieval opera em dois estágios: primeiro recupera os summary chunks mais relevantes (estreitando o espaço de busca), depois recupera os detail chunks dentro desses documentos. Isso é especialmente eficaz para o corpus da NovaTech porque muitas queries de atendimento têm um componente de "qual política/tabela se aplica" (nível 1) seguido de "qual o valor/regra específica" (nível 2).

---

## 5. Controle de Acesso (ACL)

A propagação de permissões do SharePoint para o índice vetorial não é automática e requer implementação explícita. Sem isso, um atendente pode receber chunks de documentos aos quais não teria acesso no SharePoint original — risco de compliance relevante dado que o corpus pode conter contratos, dados de clientes e tabelas de preços diferenciadas por perfil.

**Modelo de implementação recomendado:**

1. **Sincronização de grupos AD → metadados do índice:** No momento da indexação, cada chunk deve receber como metadado a lista de grupos do Azure AD com permissão de leitura sobre o documento-fonte. Essa informação está disponível via Microsoft Graph API (`/sites/{site-id}/drive/items/{item-id}/permissions`).

2. **Filtro obrigatório no retrieval:** Toda query ao índice deve incluir um filtro de metadados que restringe os chunks retornados àqueles cujos grupos de acesso intersectam os grupos do usuário autenticado. No Azure AI Search, isso é implementado via `$filter` na query, combinado com o token do usuário propagado pelo Azure AD.

3. **Nenhum chunk sem ACL:** Chunks sem metadado de permissão associado devem ser rejeitados na indexação — não indexados como "públicos" por omissão. A ausência de ACL deve ser tratada como erro de pipeline, não como permissão irrestrita.

4. **Revalidação periódica:** Permissões mudam. Um usuário que perde acesso a um documento no SharePoint deve ter esse acesso removido do índice na próxima sincronização. A frequência de revalidação de ACL deve ser igual ou maior que a frequência de reindexação (ver seção 6).

> **Nota:** O Azure AI Search suporta filtros de metadados nativamente e o SharePoint Connector do Azure AI Search tem suporte experimental a propagação de ACL. Avaliar a maturidade dessa integração antes de depender dela em produção — a implementação manual via metadados é mais trabalhosa mas mais confiável no curto prazo.

---

## 6. Estratégia de Reindexação Incremental

O documento até aqui trata a indexação como evento único ou snapshot periódico. Em produção, o corpus muda continuamente: políticas são atualizadas, tabelas de frete são revisadas, páginas do Confluence são editadas ou deletadas. Sem uma estratégia de reindexação incremental, o sistema acumula informação desatualizada silenciosamente — sem nenhum aviso ao usuário de que o chunk que está sendo citado corresponde a uma versão revogada.

**Três eventos que o pipeline precisa tratar:**

**Atualização de documento:** Um PDF substituído no SharePoint deve ter sua versão anterior removida do índice e a nova versão indexada. Indexar a nova versão sem remover a antiga resulta em duas versões do mesmo documento competindo no retrieval — com alta probabilidade de o modelo receber chunks contraditórios.

**Deleção de documento:** Um documento removido do SharePoint deve ser deletado do índice. Chunks órfãos de documentos deletados continuam sendo recuperados e citados indefinidamente.

**Criação de documento:** Novo documento deve entrar no índice sem aguardar o próximo snapshot completo, especialmente para políticas com vigência imediata.

**Mecanismo de detecção recomendado:**

- **SharePoint:** Usar webhooks do SharePoint (`/subscriptions`) para notificação em tempo real de criações, atualizações e deleções. Como fallback, polling periódico via `delta` da Microsoft Graph API, que retorna apenas os itens modificados desde a última chamada.
- **Confluence:** Usar webhooks do Confluence (`/rest/webhooks/1.0/webhook`) para eventos de criação/atualização/deleção de páginas. Como fallback, polling por `lastModified` via API.

**Identificador de versão:** Cada chunk no índice deve armazenar o identificador de versão do documento-fonte (SharePoint `eTag` ou Confluence `version.number`). Na detecção de uma atualização, comparar a versão do índice com a versão atual — se divergirem, reindexar e deletar os chunks da versão anterior.

**Frequências mínimas recomendadas:**

| Fonte | Frequência de sincronização | Justificativa |
|---|---|---|
| Wiki Confluence | Diária (webhooks + polling fallback) | Alta taxa de mutação |
| PDFs SharePoint | A cada atualização detectada (webhooks) + semanal completo | Menor frequência de mudança, mas impacto maior quando muda |
| Planilhas | Mensal (snapshot) + webhook em atualizações de planilhas-chave | Baixa frequência de mudança; materialização de fórmulas tem custo |

---

> **Nota de implementação:** Esta arquitetura pressupõe o uso do **Azure AI Search** como vector store, com suporte a filtros de metadados, integração com o SharePoint Connector nativo, e possibilidade de enriquecimento via Azure AI Document Intelligence para OCR e extração de layout. Essa escolha é justificada primariamente pela integração nativa com o ecossistema Microsoft já adotado pela NovaTech (Azure AD para ACL, SharePoint como fonte primária, VMs Azure para processamento) — o que reduz fricção operacional e simplifica a gestão de permissões.
>
> As trocas dessa escolha devem ser reconhecidas: Azure AI Search implica vendor lock-in no ecossistema Microsoft, e o custo por query pode ser superior ao de alternativas open-source (Qdrant, Weaviate, pgvector) para volumes altos. Se a NovaTech já opera predominantemente no Azure e não há restrição orçamentária severa por volume de queries, a integração nativa supera as desvantagens. Se houver restrição de custo por volume ou necessidade de portabilidade futura, avaliar pgvector (sobre PostgreSQL no Azure Database) como alternativa com menor lock-in e custo controlável.
