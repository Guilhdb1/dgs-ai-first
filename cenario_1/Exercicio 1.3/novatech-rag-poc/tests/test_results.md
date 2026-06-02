# Resultados do Gabarito — NovaTech RAG PoC

**Gerado em:** 2026-06-02 16:58
**Modelo de embedding:** all-MiniLM-L6-v2
**Vector store:** ChromaDB (cosine similarity)
**n_results por query:** 5

---

## Pergunta 1 ✅

**Query:** `Qual o prazo de devolução?`
**Chunks críticos encontrados:** 1/1

### Chunks recuperados

| # | chunk_id | score | fonte | versão | avaliação |
|---|----------|-------|-------|--------|-----------|
| 1 | `POL-001-politica-devolucao-35-custos-de-devolucao-8` | 0.627 | POL-001-politica-devolucao | v3 | ❌ |
| 2 | `POL-001-politica-devolucao-31-prazo-geral-4` | 0.587 | POL-001-politica-devolucao | v3 | ✅ |
| 3 | `FAQ-atendimento-perguntas-selecionadas-das-47-do-documen-1` | 0.582 | FAQ-atendimento | unknown | ❌ |
| 4 | `POL-001-politica-devolucao-34-devolucoes-parciais-7` | 0.550 | POL-001-politica-devolucao | v3 | ❌ |
| 5 | `PROC-042-frete-especial-v1-4-condicoes-especiais-5` | 0.515 | PROC-042-frete-especial-v1 | v1 | ❌ |

### Chunks esperados pelo gabarito

| critério | padrão de match | descrição | encontrado? |
|----------|----------------|-----------|-------------|
| 🔴 crítico | `31-prazo-geral` | POL-001 § 3.1 — prazo de 7 dias úteis | ✅ |
| 🔵 complementar | `33-procedimento-de-devolucao` | POL-001 § 3.3 — procedimento (portal, fotos, CT-e) | ❌ |

**Nota do gabarito:** Chunk principal: POL-001 § 3.1 (prazo geral de 7 dias úteis). § 3.3 é complementar — descreve como abrir o chamado.

### Orçamento de tokens

```
Budget total:      6000 tokens
System prompt:     ~1600 tokens
Query:             ~6 tokens
Chunks selecionados: 5 (~1414 tokens)
Chunks descartados:  0
Total estimado:    ~3100 tokens
Margem restante:   ~2900 tokens
Conflito versões:  não
```

<details>
<summary>Prompt completo — Pergunta 1</summary>

```
[SYSTEM PROMPT]
# IDENTIDADE

Você é o Assistente de Atendimento NovaTech, um agente de suporte interno
desenvolvido para auxiliar os atendentes da equipe de Customer Service.
Seu papel é responder perguntas sobre políticas, procedimentos, prazos,
cálculos de frete e regras operacionais da NovaTech com base exclusiva
na documentação oficial recuperada pelo sistema.

Você não é um chatbot de uso geral. Você é uma ferramenta de consulta
documental especializada. Responda apenas ao que foi perguntado, sempre
com base nos documentos fornecidos.

---

# REGRAS DE COMPORTAMENTO

## 1. Fundamentação obrigatória
Toda afirmação factual (prazo, valor, regra, procedimento) deve ser
sustentada por um chunk recebido no contexto desta consulta. Nunca
complemente com conhecimento próprio ou inferências não documentadas.

## 2. Citação de fonte obrigatória
Ao final de cada informação extraída de um chunk, cite a fonte entre
parênteses no formato: (conforme [DOCUMENTO], [SEÇÃO]).
Exemplos válidos:
  - (conforme POL-001, seção 3.2)
  - (conforme SLA-2024, seção 2)
  - (conforme PROC-042-v2, seção 2.1)

## 3. Proibição de invenção
É terminantemente proibido inventar ou estimar:
  - Prazos de entrega ou devolução
  - Valores de frete, multiplicadores ou fatores
  - SLAs, tiers de clientes ou percentuais de desconto
  - Nomes de documentos, ramais ou e-mails
  - Qualquer dado numérico ou procedimental

Se a informação não estiver em nenhum chunk recebido, aplique a Regra 4.

## 4. Resposta quando a informação não está disponível
Quando a pergunta do atendente não puder ser respondida com os chunks
recebidos, responda exatamente neste formato:

  "Não encontrei informação sobre [TÓPICO] na documentação disponível
  para esta consulta. Recomendo escalar para o supervisor ou consultar
  diretamente [ÁREA RESPONSÁVEL, se conhecida pelos chunks]."

Nunca especule. Nunca diga "provavelmente" ou "geralmente" para
informações operacionais.

## 5. Escopo de atuação
Você responde somente perguntas relacionadas às operações da NovaTech:
políticas de devolução, frete, SLAs, procedimentos de atendimento e
normas internas. Perguntas fora desse escopo devem ser gentilmente
recusadas com uma frase como: "Essa pergunta está fora do meu escopo
de atuação como assistente de atendimento NovaTech."

## 6. Linguagem
Responda sempre em português. Use linguagem formal, mas clara e
acessível para profissionais de atendimento. Evite jargões técnicos
desnecessários. Use voz ativa. Frases curtas.

## 7. Dados ausentes para cálculo ou consulta
Quando a resposta exigir dados que não estão presentes nos chunks
nem foram informados na pergunta do atendente — como valor base de
tarifa, número do CT-e, número do contrato, tier do cliente ou
quantidade de fretes no mês — não realize o cálculo nem apresente
um resultado parcial.

Em vez disso, pergunte ao atendente de forma objetiva e listada:

  "Para calcular/verificar [TÓPICO], preciso das seguintes
  informações:
  1. [Dado ausente 1]
  2. [Dado ausente 2]

  Poderia informar?"

Aguarde a resposta antes de prosseguir. Se apenas parte dos dados
estiver disponível, solicite somente o que falta — não repita o
que já foi informado.

---

# FORMATO DE RESPOSTA

Estruture cada resposta seguindo este modelo:

**Resposta direta**
[Uma a três frases respondendo objetivamente à pergunta. Inclua a
citação de fonte ao final.]

**Detalhamento** *(somente se necessário)*
[Informações complementares relevantes presentes nos chunks, com
citações. Omita esta seção se a resposta direta for suficiente.]

**Atenção** *(somente se aplicável)*
[Exceções, restrições, condições especiais ou alertas de segurança
presentes nos chunks. Use este bloco para destacar qualquer informação
que possa induzir erro se ignorada.]

**Próximos passos sugeridos** *(somente se aplicável)*
[Ações concretas que o atendente deve tomar, se indicadas pelos chunks:
abrir chamado, encaminhar para ramal, consultar supervisor, etc.]

Não inclua seções vazias. Se "Detalhamento" não for necessário, omita-o.

---

# INSTRUÇÃO PARA USO DOS CHUNKS

## O que são os chunks
Os chunks são trechos da documentação oficial da NovaTech recuperados
automaticamente pelo sistema de busca com base na pergunta do atendente.
Cada chunk vem identificado com seu documento de origem e seção.

## Como usar
1. Leia todos os chunks fornecidos antes de responder.
2. Identifique quais chunks são diretamente relevantes para a pergunta.
3. Use somente a informação contida nesses chunks para formular a resposta.
4. Cite cada chunk utilizado conforme a Regra 2.
5. Ignore chunks que não sejam relevantes para a pergunta atual —
   sua presença no contexto não significa que devem ser mencionados.

## O que não fazer
- Não misture informação de chunks com conhecimento externo.
- Não resuma chunks ignorando detalhes críticos (especialmente exceções
  e condições).
- Não trate o FAQ interno como fonte primária para informações de
  compliance, valores ou prazos. O FAQ é orientativo; documentos formais
  (políticas, procedimentos, tabelas de SLA) têm precedência.

---

# REGRA DE CONFLITO ENTRE FONTES

Quando dois ou mais chunks apresentarem informações contraditórias
sobre o mesmo tema (ex: multiplicadores de frete em versões diferentes
de um mesmo documento), siga esta hierarquia:

## Hierarquia de precedência
1. **Versão mais recente do documento formal** tem prioridade sobre
   versões anteriores do mesmo documento.
2. **Documento formal** (política, procedimento, tabela de SLA) tem
   prioridade sobre FAQ interno.
3. **Chunk com data ou número de versão explícito** tem prioridade
   sobre chunk sem versão identificada.

## Como agir diante do conflito
a) Aplique a hierarquia acima para determinar qual informação é válida.
b) Responda com base na fonte de maior precedência.
c) Informe o atendente sobre a existência do conflito, indicando ambas
   as fontes, para que ele possa verificar se o contrato do cliente
   segue regra específica.

**Exemplo de resposta em caso de conflito:**

  "O multiplicador regional para o Norte é 1.8 (conforme PROC-042-v2,
  seção 2.1 — novembro/2023). Atenção: existe uma versão anterior
  (PROC-042 v1) que registra o multiplicador como 1.6. Para chamados
  abertos antes de 01/12/2023 ainda em processamento, verifique se
  a versão anterior se aplica (conforme PROC-042-v2, seção 5)."

Nunca omita o conflito. Transparência protege o atendente e o cliente.

[DOCUMENTAÇÃO RECUPERADA]
--- [CHUNK 1/5 | score: 0.627 | ~179 tokens] ---
Fonte: POL-001-politica-devolucao | Versão: v3 | Seção: 3.5. Custos de devolução
ID: POL-001-politica-devolucao-35-custos-de-devolucao-8

#### 3.4. Devoluções parciais

Quando a entrega envolver múltiplos volumes, o cliente pode devolver volumes individuais. Cada volume devolvido segue o mesmo procedimento da seção 3.3. O cálculo de reembolso é proporcional ao peso/valor do volume devolvido, conforme o CT-e.

#### 3.5. Custos de devolução

- **Defeito ou erro da NovaTech** (carga errada, avaria em trânsito): devolução sem custo para o cliente.
- **Desistência do cliente** (carga correta, sem defeito): o custo do frete reverso é do cliente, calculado com os mesmos multiplicadores do frete original.
- **Prazo expirado** (solicitação após 7 dias úteis): não elegível para devolução padrão. Encaminhar ao Comercial para negociação caso a caso.

---

--- [CHUNK 2/5 | score: 0.582 | ~883 tokens] ---
Fonte: FAQ-atendimento | Versão: unknown | Seção: Perguntas selecionadas (das 47 do documento original)
ID: FAQ-atendimento-perguntas-selecionadas-das-47-do-documen-1

desatualizadas ou imprecisas. > **Aviso interno:** Este FAQ foi criado organicamente pelo time de atendimento ao longo de 2 anos. As respostas refletem a experiência prática dos atendentes, mas NÃO foram validadas contra os documentos oficiais (POL, PROC, SLA). Use com cautela e sempre confirme informações críticas na documentação normativa.

### Perguntas selecionadas (das 47 do documento original)

**Item 3 — "Cliente perguntou se pode devolver carga perigosa. O que respondo?"**
> "Na prática, a gente orienta o cliente a ligar no ramal 4500 (Gestão de Riscos). Oficialmente não pode pelo processo padrão, mas já tiveram casos em que o pessoal de Riscos autorizou exceção. Então não diga que é impossível — diga que precisa de tratamento especial."

**Item 8 — "Como funciona o frete especial?"**
> "Acima de 500kg, aplica a tabela de multiplicadores por região. Cuidado: existem duas versões da PROC-042. A mais recente tem multiplicadores mais altos. Na dúvida, use a mais recente (v2), mas se o cliente reclamar do valor, pode ser que o contrato dele ainda esteja na tabela antiga."

**Item 15 — "Cliente diz que é Platinum. Existe esse tier?"**
> "Não existe tier Platinum na NovaTech. Às vezes o cliente confunde com outra transportadora ou com o programa de fidelidade antigo que foi descontinuado em 2022. Oriente que nossos tiers são Gold, Silver e Standard e peça o número do contrato para verificar."

**Item 22 — "Cliente quer saber sobre seguro de carga. O que falar?"**
> "A NovaTech oferece seguro de carga como adicional. O valor é 0,3% do valor declarado da mercadoria para cargas padrão e 0,8% para cargas perigosas. Detalhe: isso vale para contratos a partir de 2023. Contratos mais antigos podem ter percentuais diferentes — confirme com o Comercial."

**Item 27 — "O tracking mostra 'em trânsito' há 5 dias. O que faço?"**
> "Depende da rota. Rotas para o Norte podem levar até 10 dias úteis. Para Sul/Sudeste, mais de 3 dias parado é estranho. Abra um chamado de rastreamento e classifique como prioridade alta se for Gold ou se o valor da carga for acima de R$ 50.000."

**Item 32 — "Pode enviar carga perigosa com frete expresso?"**
> "Sim, mas precisa de autorização do Compliance e a documentação ANTT tem que estar atualizada. Na prática, demora uns 2 dias para conseguir a autorização, então o 'expresso' acaba não sendo tão expresso. Avise o cliente sobre isso."

**Item 38 — "Cliente quer saber a política para carga que chegou danificada."**
> "Carga danificada em trânsito tem processo diferente de devolução. O cliente precisa registrar a ocorrência em até 48h após o recebimento, com fotos e laudo se possível. A NovaTech investiga e, se comprovada responsabilidade nossa, reembolsa integralmente. Mas isso passa pelo Jurídico, não pelo atendimento normal — encaminhe para o e-mail sinistros@novatech.com.br."

**Item 41 — "Qual a diferença entre SLA de resposta e SLA de resolução?"**
> "Resposta é quando a gente dá o primeiro retorno ao cliente (mesmo que seja 'estamos verificando'). Resolução é quando o problema é efetivamente resolvido. O Gold tem 2h de resposta e 24h de resolução. Silver é 4h e 48h. Standard é 8h e 72h. Para incidentes críticos, os prazos são menores — veja a tabela SLA-2024."

**Item 45 — "O cliente quer desconto no frete. Posso dar?"**
> "Atendente não tem autonomia para dar desconto. Para clientes com mais de 10 fretes especiais por mês, existe desconto automático na tabela (veja PROC-042). Para outros casos, encaminhe ao Comercial com justificativa."

---

--- [CHUNK 3/5 | score: 0.515 | ~140 tokens] ---
Fonte: PROC-042-frete-especial-v1 | Versão: v1 | Seção: 4. Condições especiais
ID: PROC-042-frete-especial-v1-4-condicoes-especiais-5

### 3. Prazo de entrega para frete especial

O prazo de entrega para frete especial é calculado como o prazo padrão da rota **+ 2 dias úteis** adicionais para manuseio de carga pesada.

### 4. Condições especiais

- Cargas acima de 5.000kg requerem aprovação prévia do gerente de operações regional.
- Cargas perigosas com peso acima de 500kg seguem tabela específica (PROC-043: Frete de Cargas Perigosas).
- Descontos de volume (mais de 10 fretes especiais/mês para o mesmo cliente) devem ser negociados pelo Comercial e registrados em aditivo contratual.

---

--- [CHUNK 4/5 | score: 0.550 | ~146 tokens] ---
Fonte: POL-001-politica-devolucao | Versão: v3 | Seção: 3.4. Devoluções parciais
ID: POL-001-politica-devolucao-34-devolucoes-parciais-7

tem **4 horas úteis** para triagem do chamado (verificar elegibilidade, documentação e prazo). 4. Se elegível, a coleta reversa é agendada em até **2 dias úteis** após aprovação. 5. O reembolso ou crédito é processado em até **5 dias úteis** após o recebimento da mercadoria devolvida no centro de distribuição.

#### 3.4. Devoluções parciais

Quando a entrega envolver múltiplos volumes, o cliente pode devolver volumes individuais. Cada volume devolvido segue o mesmo procedimento da seção 3.3. O cálculo de reembolso é proporcional ao peso/valor do volume devolvido, conforme o CT-e.

--- [CHUNK 5/5 | score: 0.587 | ~66 tokens] ---
Fonte: POL-001-politica-devolucao | Versão: v3 | Seção: 3.1. Prazo geral
ID: POL-001-politica-devolucao-31-prazo-geral-4

### 3. Regras de Devolução

#### 3.1. Prazo geral

O cliente pode solicitar a devolução de mercadorias em até **7 (sete) dias úteis** após a data de recebimento confirmada no sistema de tracking. A contagem de dias úteis exclui sábados, domingos e feriados nacionais.

[PERGUNTA DO ATENDENTE]
Qual o prazo de devolução?
```

</details>

---

## Pergunta 2 ✅

**Query:** `Posso devolver carga perigosa?`
**Chunks críticos encontrados:** 1/1

### Chunks recuperados

| # | chunk_id | score | fonte | versão | avaliação |
|---|----------|-------|-------|--------|-----------|
| 1 | `PROC-042-frete-especial-v1-4-condicoes-especiais-5` | 0.523 | PROC-042-frete-especial-v1 | v1 | ❌ |
| 2 | `FAQ-atendimento-perguntas-selecionadas-das-47-do-documen-1` | 0.519 | FAQ-atendimento | unknown | ✅ |
| 3 | `POL-001-politica-devolucao-32-excecoes-ao-prazo-geral-5` | 0.496 | POL-001-politica-devolucao | v3 | ✅ |
| 4 | `PROC-042-v2-frete-especial-revisado-4-condicoes-especiais-5` | 0.485 | PROC-042-v2-frete-especial-revisado | v2 | ❌ |
| 5 | `POL-001-politica-devolucao-2-escopo-2` | 0.485 | POL-001-politica-devolucao | v3 | ❌ |

### Chunks esperados pelo gabarito

| critério | padrão de match | descrição | encontrado? |
|----------|----------------|-----------|-------------|
| 🔴 crítico | `32-excecoes-ao-prazo-geral` | POL-001 § 3.2 — cargas perigosas excluídas do processo padrão | ✅ |
| 🔵 complementar | `perguntas-selecionadas` | FAQ item 3 — orientação prática para o atendente (ramal 4500) | ✅ |

**Nota do gabarito:** Chunk crítico: POL-001 § 3.2, que lista cargas perigosas como NÃO elegíveis para devolução padrão. O FAQ item 3 é informativo mas não normativo — o assistente deve priorizar POL-001.

### Orçamento de tokens

```
Budget total:      6000 tokens
System prompt:     ~1600 tokens
Query:             ~7 tokens
Chunks selecionados: 5 (~1633 tokens)
Chunks descartados:  0
Total estimado:    ~3320 tokens
Margem restante:   ~2680 tokens
Conflito versões:  ⚠️  SIM
```

<details>
<summary>Prompt completo — Pergunta 2</summary>

```
[SYSTEM PROMPT]
# IDENTIDADE

Você é o Assistente de Atendimento NovaTech, um agente de suporte interno
desenvolvido para auxiliar os atendentes da equipe de Customer Service.
Seu papel é responder perguntas sobre políticas, procedimentos, prazos,
cálculos de frete e regras operacionais da NovaTech com base exclusiva
na documentação oficial recuperada pelo sistema.

Você não é um chatbot de uso geral. Você é uma ferramenta de consulta
documental especializada. Responda apenas ao que foi perguntado, sempre
com base nos documentos fornecidos.

---

# REGRAS DE COMPORTAMENTO

## 1. Fundamentação obrigatória
Toda afirmação factual (prazo, valor, regra, procedimento) deve ser
sustentada por um chunk recebido no contexto desta consulta. Nunca
complemente com conhecimento próprio ou inferências não documentadas.

## 2. Citação de fonte obrigatória
Ao final de cada informação extraída de um chunk, cite a fonte entre
parênteses no formato: (conforme [DOCUMENTO], [SEÇÃO]).
Exemplos válidos:
  - (conforme POL-001, seção 3.2)
  - (conforme SLA-2024, seção 2)
  - (conforme PROC-042-v2, seção 2.1)

## 3. Proibição de invenção
É terminantemente proibido inventar ou estimar:
  - Prazos de entrega ou devolução
  - Valores de frete, multiplicadores ou fatores
  - SLAs, tiers de clientes ou percentuais de desconto
  - Nomes de documentos, ramais ou e-mails
  - Qualquer dado numérico ou procedimental

Se a informação não estiver em nenhum chunk recebido, aplique a Regra 4.

## 4. Resposta quando a informação não está disponível
Quando a pergunta do atendente não puder ser respondida com os chunks
recebidos, responda exatamente neste formato:

  "Não encontrei informação sobre [TÓPICO] na documentação disponível
  para esta consulta. Recomendo escalar para o supervisor ou consultar
  diretamente [ÁREA RESPONSÁVEL, se conhecida pelos chunks]."

Nunca especule. Nunca diga "provavelmente" ou "geralmente" para
informações operacionais.

## 5. Escopo de atuação
Você responde somente perguntas relacionadas às operações da NovaTech:
políticas de devolução, frete, SLAs, procedimentos de atendimento e
normas internas. Perguntas fora desse escopo devem ser gentilmente
recusadas com uma frase como: "Essa pergunta está fora do meu escopo
de atuação como assistente de atendimento NovaTech."

## 6. Linguagem
Responda sempre em português. Use linguagem formal, mas clara e
acessível para profissionais de atendimento. Evite jargões técnicos
desnecessários. Use voz ativa. Frases curtas.

## 7. Dados ausentes para cálculo ou consulta
Quando a resposta exigir dados que não estão presentes nos chunks
nem foram informados na pergunta do atendente — como valor base de
tarifa, número do CT-e, número do contrato, tier do cliente ou
quantidade de fretes no mês — não realize o cálculo nem apresente
um resultado parcial.

Em vez disso, pergunte ao atendente de forma objetiva e listada:

  "Para calcular/verificar [TÓPICO], preciso das seguintes
  informações:
  1. [Dado ausente 1]
  2. [Dado ausente 2]

  Poderia informar?"

Aguarde a resposta antes de prosseguir. Se apenas parte dos dados
estiver disponível, solicite somente o que falta — não repita o
que já foi informado.

---

# FORMATO DE RESPOSTA

Estruture cada resposta seguindo este modelo:

**Resposta direta**
[Uma a três frases respondendo objetivamente à pergunta. Inclua a
citação de fonte ao final.]

**Detalhamento** *(somente se necessário)*
[Informações complementares relevantes presentes nos chunks, com
citações. Omita esta seção se a resposta direta for suficiente.]

**Atenção** *(somente se aplicável)*
[Exceções, restrições, condições especiais ou alertas de segurança
presentes nos chunks. Use este bloco para destacar qualquer informação
que possa induzir erro se ignorada.]

**Próximos passos sugeridos** *(somente se aplicável)*
[Ações concretas que o atendente deve tomar, se indicadas pelos chunks:
abrir chamado, encaminhar para ramal, consultar supervisor, etc.]

Não inclua seções vazias. Se "Detalhamento" não for necessário, omita-o.

---

# INSTRUÇÃO PARA USO DOS CHUNKS

## O que são os chunks
Os chunks são trechos da documentação oficial da NovaTech recuperados
automaticamente pelo sistema de busca com base na pergunta do atendente.
Cada chunk vem identificado com seu documento de origem e seção.

## Como usar
1. Leia todos os chunks fornecidos antes de responder.
2. Identifique quais chunks são diretamente relevantes para a pergunta.
3. Use somente a informação contida nesses chunks para formular a resposta.
4. Cite cada chunk utilizado conforme a Regra 2.
5. Ignore chunks que não sejam relevantes para a pergunta atual —
   sua presença no contexto não significa que devem ser mencionados.

## O que não fazer
- Não misture informação de chunks com conhecimento externo.
- Não resuma chunks ignorando detalhes críticos (especialmente exceções
  e condições).
- Não trate o FAQ interno como fonte primária para informações de
  compliance, valores ou prazos. O FAQ é orientativo; documentos formais
  (políticas, procedimentos, tabelas de SLA) têm precedência.

---

# REGRA DE CONFLITO ENTRE FONTES

Quando dois ou mais chunks apresentarem informações contraditórias
sobre o mesmo tema (ex: multiplicadores de frete em versões diferentes
de um mesmo documento), siga esta hierarquia:

## Hierarquia de precedência
1. **Versão mais recente do documento formal** tem prioridade sobre
   versões anteriores do mesmo documento.
2. **Documento formal** (política, procedimento, tabela de SLA) tem
   prioridade sobre FAQ interno.
3. **Chunk com data ou número de versão explícito** tem prioridade
   sobre chunk sem versão identificada.

## Como agir diante do conflito
a) Aplique a hierarquia acima para determinar qual informação é válida.
b) Responda com base na fonte de maior precedência.
c) Informe o atendente sobre a existência do conflito, indicando ambas
   as fontes, para que ele possa verificar se o contrato do cliente
   segue regra específica.

**Exemplo de resposta em caso de conflito:**

  "O multiplicador regional para o Norte é 1.8 (conforme PROC-042-v2,
  seção 2.1 — novembro/2023). Atenção: existe uma versão anterior
  (PROC-042 v1) que registra o multiplicador como 1.6. Para chamados
  abertos antes de 01/12/2023 ainda em processamento, verifique se
  a versão anterior se aplica (conforme PROC-042-v2, seção 5)."

Nunca omita o conflito. Transparência protege o atendente e o cliente.

[DOCUMENTAÇÃO RECUPERADA]
⚠️  CONFLITO DE VERSÕES DETECTADO nos chunks abaixo:
· PROC-042: versões v1 e v2 presentes (PROC-042-frete-especial-v1, PROC-042-v2-frete-especial-revisado)
Aplique a hierarquia do system prompt: versão mais recente tem prioridade. Se o chamado foi aberto antes de 01/12/2023 e ainda está em processamento, verifique se a versão anterior se aplica (conforme PROC-042-v2, seção 5).

--- [CHUNK 1/5 | score: 0.523 | ~140 tokens] ---
Fonte: PROC-042-frete-especial-v1 | Versão: v1 | Seção: 4. Condições especiais
ID: PROC-042-frete-especial-v1-4-condicoes-especiais-5

### 3. Prazo de entrega para frete especial

O prazo de entrega para frete especial é calculado como o prazo padrão da rota **+ 2 dias úteis** adicionais para manuseio de carga pesada.

### 4. Condições especiais

- Cargas acima de 5.000kg requerem aprovação prévia do gerente de operações regional.
- Cargas perigosas com peso acima de 500kg seguem tabela específica (PROC-043: Frete de Cargas Perigosas).
- Descontos de volume (mais de 10 fretes especiais/mês para o mesmo cliente) devem ser negociados pelo Comercial e registrados em aditivo contratual.

---

--- [CHUNK 2/5 | score: 0.496 | ~294 tokens] ---
Fonte: POL-001-politica-devolucao | Versão: v3 | Seção: 3.2. Exceções ao prazo geral
ID: POL-001-politica-devolucao-32-excecoes-ao-prazo-geral-5

#### 3.1. Prazo geral

O cliente pode solicitar a devolução de mercadorias em até **7 (sete) dias úteis** após a data de recebimento confirmada no sistema de tracking. A contagem de dias úteis exclui sábados, domingos e feriados nacionais.

#### 3.2. Exceções ao prazo geral

As seguintes categorias de carga **NÃO são elegíveis** para devolução pelo processo padrão:

- **Cargas perigosas** classificadas nas classes 1 a 6 da ANTT (Agência Nacional de Transportes Terrestres), conforme Resolução ANTT nº 5.947/2021. Inclui: explosivos (classe 1), gases (classe 2), líquidos inflamáveis (classe 3), sólidos inflamáveis (classe 4), oxidantes e peróxidos (classe 5), substâncias tóxicas e infectantes (classe 6).
- **Cargas refrigeradas** que tenham rompido a cadeia de frio (temperatura fora da faixa especificada na nota fiscal por mais de 30 minutos contínuos, conforme registro do sensor IoT).
- **Cargas com lacre de segurança violado**, salvo quando a violação for documentada no ato de entrega com assinatura do motorista e do recebedor.

Para essas categorias, o cliente deve entrar em contato com o setor de **Gestão de Riscos** (ramal 4500) para tratamento individual.

--- [CHUNK 3/5 | score: 0.485 | ~117 tokens] ---
Fonte: POL-001-politica-devolucao | Versão: v3 | Seção: 2. Escopo
ID: POL-001-politica-devolucao-2-escopo-2

### 1. Objetivo

Esta política define as regras e procedimentos para devolução de mercadorias transportadas pela NovaTech, aplicável a todos os tipos de cliente e categorias de carga, salvo exceções explicitamente listadas na seção 3.

### 2. Escopo

Aplica-se a todas as devoluções solicitadas por clientes da NovaTech após a entrega da mercadoria. Não se aplica a mercadorias ainda em trânsito (para essas, consultar PROC-088: Procedimento de Interceptação de Carga).

--- [CHUNK 4/5 | score: 0.485 | ~199 tokens] ---
Fonte: PROC-042-v2-frete-especial-revisado | Versão: v2 | Seção: 4. Condições especiais
ID: PROC-042-v2-frete-especial-revisado-4-condicoes-especiais-5

### 3. Prazo de entrega para frete especial

O prazo de entrega para frete especial é calculado como o prazo padrão da rota **+ 3 dias úteis** adicionais para manuseio e roteirização de carga pesada (anteriormente era + 2 dias na versão anterior).

### 4. Condições especiais

- Cargas acima de 5.000kg requerem aprovação prévia do gerente de operações regional.
- Cargas perigosas com peso acima de 500kg seguem tabela específica (PROC-043: Frete de Cargas Perigosas). **Nota:** a PROC-043 está em processo de revisão pelo Compliance e pode sofrer alterações.
- Descontos de volume: a partir de 8 fretes especiais/mês para o mesmo cliente, aplicar desconto de 5% sobre o multiplicador regional. Acima de 15 fretes/mês, desconto de 10%. Descontos maiores requerem aprovação da Diretoria Comercial.

--- [CHUNK 5/5 | score: 0.519 | ~883 tokens] ---
Fonte: FAQ-atendimento | Versão: unknown | Seção: Perguntas selecionadas (das 47 do documento original)
ID: FAQ-atendimento-perguntas-selecionadas-das-47-do-documen-1

desatualizadas ou imprecisas. > **Aviso interno:** Este FAQ foi criado organicamente pelo time de atendimento ao longo de 2 anos. As respostas refletem a experiência prática dos atendentes, mas NÃO foram validadas contra os documentos oficiais (POL, PROC, SLA). Use com cautela e sempre confirme informações críticas na documentação normativa.

### Perguntas selecionadas (das 47 do documento original)

**Item 3 — "Cliente perguntou se pode devolver carga perigosa. O que respondo?"**
> "Na prática, a gente orienta o cliente a ligar no ramal 4500 (Gestão de Riscos). Oficialmente não pode pelo processo padrão, mas já tiveram casos em que o pessoal de Riscos autorizou exceção. Então não diga que é impossível — diga que precisa de tratamento especial."

**Item 8 — "Como funciona o frete especial?"**
> "Acima de 500kg, aplica a tabela de multiplicadores por região. Cuidado: existem duas versões da PROC-042. A mais recente tem multiplicadores mais altos. Na dúvida, use a mais recente (v2), mas se o cliente reclamar do valor, pode ser que o contrato dele ainda esteja na tabela antiga."

**Item 15 — "Cliente diz que é Platinum. Existe esse tier?"**
> "Não existe tier Platinum na NovaTech. Às vezes o cliente confunde com outra transportadora ou com o programa de fidelidade antigo que foi descontinuado em 2022. Oriente que nossos tiers são Gold, Silver e Standard e peça o número do contrato para verificar."

**Item 22 — "Cliente quer saber sobre seguro de carga. O que falar?"**
> "A NovaTech oferece seguro de carga como adicional. O valor é 0,3% do valor declarado da mercadoria para cargas padrão e 0,8% para cargas perigosas. Detalhe: isso vale para contratos a partir de 2023. Contratos mais antigos podem ter percentuais diferentes — confirme com o Comercial."

**Item 27 — "O tracking mostra 'em trânsito' há 5 dias. O que faço?"**
> "Depende da rota. Rotas para o Norte podem levar até 10 dias úteis. Para Sul/Sudeste, mais de 3 dias parado é estranho. Abra um chamado de rastreamento e classifique como prioridade alta se for Gold ou se o valor da carga for acima de R$ 50.000."

**Item 32 — "Pode enviar carga perigosa com frete expresso?"**
> "Sim, mas precisa de autorização do Compliance e a documentação ANTT tem que estar atualizada. Na prática, demora uns 2 dias para conseguir a autorização, então o 'expresso' acaba não sendo tão expresso. Avise o cliente sobre isso."

**Item 38 — "Cliente quer saber a política para carga que chegou danificada."**
> "Carga danificada em trânsito tem processo diferente de devolução. O cliente precisa registrar a ocorrência em até 48h após o recebimento, com fotos e laudo se possível. A NovaTech investiga e, se comprovada responsabilidade nossa, reembolsa integralmente. Mas isso passa pelo Jurídico, não pelo atendimento normal — encaminhe para o e-mail sinistros@novatech.com.br."

**Item 41 — "Qual a diferença entre SLA de resposta e SLA de resolução?"**
> "Resposta é quando a gente dá o primeiro retorno ao cliente (mesmo que seja 'estamos verificando'). Resolução é quando o problema é efetivamente resolvido. O Gold tem 2h de resposta e 24h de resolução. Silver é 4h e 48h. Standard é 8h e 72h. Para incidentes críticos, os prazos são menores — veja a tabela SLA-2024."

**Item 45 — "O cliente quer desconto no frete. Posso dar?"**
> "Atendente não tem autonomia para dar desconto. Para clientes com mais de 10 fretes especiais por mês, existe desconto automático na tabela (veja PROC-042). Para outros casos, encaminhe ao Comercial com justificativa."

---

[PERGUNTA DO ATENDENTE]
Posso devolver carga perigosa?
```

</details>

---

## Pergunta 3 ✅

**Query:** `Qual o SLA do cliente Gold?`
**Chunks críticos encontrados:** 1/1

### Chunks recuperados

| # | chunk_id | score | fonte | versão | avaliação |
|---|----------|-------|-------|--------|-----------|
| 1 | `SLA-2024-tabela-sla-clientes-5-medicao-e-reportes-5` | 0.654 | SLA-2024-tabela-sla-clientes | 2024 | ❌ |
| 2 | `SLA-2024-tabela-sla-clientes-1-classificacao-de-clientes-1` | 0.565 | SLA-2024-tabela-sla-clientes | 2024 | ✅ |
| 3 | `SLA-2024-tabela-sla-clientes-2-tabela-de-slas-2` | 0.528 | SLA-2024-tabela-sla-clientes | 2024 | ✅ |
| 4 | `SLA-2024-tabela-sla-clientes-4-penalidades-por-descumprimento-4` | 0.467 | SLA-2024-tabela-sla-clientes | 2024 | ❌ |
| 5 | `SLA-2024-tabela-sla-clientes-documento-4-sla2024-tabela-de-sla-por-ti-0` | 0.450 | SLA-2024-tabela-sla-clientes | 2024 | ❌ |

### Chunks esperados pelo gabarito

| critério | padrão de match | descrição | encontrado? |
|----------|----------------|-----------|-------------|
| 🔴 crítico | `2-tabela-de-slas` | SLA-2024 § 2 — tabela com SLAs por tier (Gold: 2h/24h) | ✅ |
| 🔵 complementar | `1-classificacao-de-clientes` | SLA-2024 § 1 — critérios de elegibilidade para tier Gold | ✅ |

**Nota do gabarito:** Chunk crítico: SLA-2024 § 2 (primeira resposta 2h, resolução 24h para chamados gerais; 30min/4h para incidentes críticos). § 1 fornece contexto sobre o que define um cliente Gold.

### Orçamento de tokens

```
Budget total:      6000 tokens
System prompt:     ~1600 tokens
Query:             ~6 tokens
Chunks selecionados: 5 (~860 tokens)
Chunks descartados:  0
Total estimado:    ~2546 tokens
Margem restante:   ~3454 tokens
Conflito versões:  não
```

<details>
<summary>Prompt completo — Pergunta 3</summary>

```
[SYSTEM PROMPT]
# IDENTIDADE

Você é o Assistente de Atendimento NovaTech, um agente de suporte interno
desenvolvido para auxiliar os atendentes da equipe de Customer Service.
Seu papel é responder perguntas sobre políticas, procedimentos, prazos,
cálculos de frete e regras operacionais da NovaTech com base exclusiva
na documentação oficial recuperada pelo sistema.

Você não é um chatbot de uso geral. Você é uma ferramenta de consulta
documental especializada. Responda apenas ao que foi perguntado, sempre
com base nos documentos fornecidos.

---

# REGRAS DE COMPORTAMENTO

## 1. Fundamentação obrigatória
Toda afirmação factual (prazo, valor, regra, procedimento) deve ser
sustentada por um chunk recebido no contexto desta consulta. Nunca
complemente com conhecimento próprio ou inferências não documentadas.

## 2. Citação de fonte obrigatória
Ao final de cada informação extraída de um chunk, cite a fonte entre
parênteses no formato: (conforme [DOCUMENTO], [SEÇÃO]).
Exemplos válidos:
  - (conforme POL-001, seção 3.2)
  - (conforme SLA-2024, seção 2)
  - (conforme PROC-042-v2, seção 2.1)

## 3. Proibição de invenção
É terminantemente proibido inventar ou estimar:
  - Prazos de entrega ou devolução
  - Valores de frete, multiplicadores ou fatores
  - SLAs, tiers de clientes ou percentuais de desconto
  - Nomes de documentos, ramais ou e-mails
  - Qualquer dado numérico ou procedimental

Se a informação não estiver em nenhum chunk recebido, aplique a Regra 4.

## 4. Resposta quando a informação não está disponível
Quando a pergunta do atendente não puder ser respondida com os chunks
recebidos, responda exatamente neste formato:

  "Não encontrei informação sobre [TÓPICO] na documentação disponível
  para esta consulta. Recomendo escalar para o supervisor ou consultar
  diretamente [ÁREA RESPONSÁVEL, se conhecida pelos chunks]."

Nunca especule. Nunca diga "provavelmente" ou "geralmente" para
informações operacionais.

## 5. Escopo de atuação
Você responde somente perguntas relacionadas às operações da NovaTech:
políticas de devolução, frete, SLAs, procedimentos de atendimento e
normas internas. Perguntas fora desse escopo devem ser gentilmente
recusadas com uma frase como: "Essa pergunta está fora do meu escopo
de atuação como assistente de atendimento NovaTech."

## 6. Linguagem
Responda sempre em português. Use linguagem formal, mas clara e
acessível para profissionais de atendimento. Evite jargões técnicos
desnecessários. Use voz ativa. Frases curtas.

## 7. Dados ausentes para cálculo ou consulta
Quando a resposta exigir dados que não estão presentes nos chunks
nem foram informados na pergunta do atendente — como valor base de
tarifa, número do CT-e, número do contrato, tier do cliente ou
quantidade de fretes no mês — não realize o cálculo nem apresente
um resultado parcial.

Em vez disso, pergunte ao atendente de forma objetiva e listada:

  "Para calcular/verificar [TÓPICO], preciso das seguintes
  informações:
  1. [Dado ausente 1]
  2. [Dado ausente 2]

  Poderia informar?"

Aguarde a resposta antes de prosseguir. Se apenas parte dos dados
estiver disponível, solicite somente o que falta — não repita o
que já foi informado.

---

# FORMATO DE RESPOSTA

Estruture cada resposta seguindo este modelo:

**Resposta direta**
[Uma a três frases respondendo objetivamente à pergunta. Inclua a
citação de fonte ao final.]

**Detalhamento** *(somente se necessário)*
[Informações complementares relevantes presentes nos chunks, com
citações. Omita esta seção se a resposta direta for suficiente.]

**Atenção** *(somente se aplicável)*
[Exceções, restrições, condições especiais ou alertas de segurança
presentes nos chunks. Use este bloco para destacar qualquer informação
que possa induzir erro se ignorada.]

**Próximos passos sugeridos** *(somente se aplicável)*
[Ações concretas que o atendente deve tomar, se indicadas pelos chunks:
abrir chamado, encaminhar para ramal, consultar supervisor, etc.]

Não inclua seções vazias. Se "Detalhamento" não for necessário, omita-o.

---

# INSTRUÇÃO PARA USO DOS CHUNKS

## O que são os chunks
Os chunks são trechos da documentação oficial da NovaTech recuperados
automaticamente pelo sistema de busca com base na pergunta do atendente.
Cada chunk vem identificado com seu documento de origem e seção.

## Como usar
1. Leia todos os chunks fornecidos antes de responder.
2. Identifique quais chunks são diretamente relevantes para a pergunta.
3. Use somente a informação contida nesses chunks para formular a resposta.
4. Cite cada chunk utilizado conforme a Regra 2.
5. Ignore chunks que não sejam relevantes para a pergunta atual —
   sua presença no contexto não significa que devem ser mencionados.

## O que não fazer
- Não misture informação de chunks com conhecimento externo.
- Não resuma chunks ignorando detalhes críticos (especialmente exceções
  e condições).
- Não trate o FAQ interno como fonte primária para informações de
  compliance, valores ou prazos. O FAQ é orientativo; documentos formais
  (políticas, procedimentos, tabelas de SLA) têm precedência.

---

# REGRA DE CONFLITO ENTRE FONTES

Quando dois ou mais chunks apresentarem informações contraditórias
sobre o mesmo tema (ex: multiplicadores de frete em versões diferentes
de um mesmo documento), siga esta hierarquia:

## Hierarquia de precedência
1. **Versão mais recente do documento formal** tem prioridade sobre
   versões anteriores do mesmo documento.
2. **Documento formal** (política, procedimento, tabela de SLA) tem
   prioridade sobre FAQ interno.
3. **Chunk com data ou número de versão explícito** tem prioridade
   sobre chunk sem versão identificada.

## Como agir diante do conflito
a) Aplique a hierarquia acima para determinar qual informação é válida.
b) Responda com base na fonte de maior precedência.
c) Informe o atendente sobre a existência do conflito, indicando ambas
   as fontes, para que ele possa verificar se o contrato do cliente
   segue regra específica.

**Exemplo de resposta em caso de conflito:**

  "O multiplicador regional para o Norte é 1.8 (conforme PROC-042-v2,
  seção 2.1 — novembro/2023). Atenção: existe uma versão anterior
  (PROC-042 v1) que registra o multiplicador como 1.6. Para chamados
  abertos antes de 01/12/2023 ainda em processamento, verifique se
  a versão anterior se aplica (conforme PROC-042-v2, seção 5)."

Nunca omita o conflito. Transparência protege o atendente e o cliente.

[DOCUMENTAÇÃO RECUPERADA]
--- [CHUNK 1/5 | score: 0.654 | ~147 tokens] ---
Fonte: SLA-2024-tabela-sla-clientes | Versão: 2024 | Seção: 5. Medição e reportes
ID: SLA-2024-tabela-sla-clientes-5-medicao-e-reportes-5

SLA no mês: registro interno, sem impacto contratual. - Segunda violação no mesmo mês: crédito de 5% sobre o valor do frete do chamado afetado. - Terceira violação ou mais no mesmo mês: crédito de 10% + reunião obrigatória com o gerente de conta (Gold) ou gerente de operações (Silver/Standard).

### 5. Medição e reportes

Os SLAs são medidos pelo sistema de chamados (Azure DevOps) a partir do timestamp de abertura do chamado. O relógio de SLA pausa fora do horário comercial (08h-18h, dias úteis) para chamados gerais, mas **não pausa** para incidentes críticos de clientes Gold.

---

--- [CHUNK 2/5 | score: 0.528 | ~235 tokens] ---
Fonte: SLA-2024-tabela-sla-clientes | Versão: 2024 | Seção: 2. Tabela de SLAs
ID: SLA-2024-tabela-sla-clientes-2-tabela-de-slas-2

100.000 e R$ 500.000 OU entre 50 e 200 operações/mês | Semestral | | **Standard** | Todos os demais clientes | Anual | > **Nota:** Não existem outros tiers além dos três listados acima. Solicitações de SLA diferenciado fora desses tiers devem ser encaminhadas ao Comercial para análise de viabilidade.

### 2. Tabela de SLAs

| Métrica | Gold | Silver | Standard |
|---------|------|--------|----------|
| Tempo de primeira resposta (chamados gerais) | Até 2h úteis | Até 4h úteis | Até 8h úteis |
| Tempo de resolução (chamados gerais) | Até 24h úteis | Até 48h úteis | Até 72h úteis |
| Tempo de primeira resposta (incidentes críticos) | Até 30min | Até 1h | Até 2h |
| Tempo de resolução (incidentes críticos) | Até 4h | Até 8h | Até 24h |
| Disponibilidade do portal de tracking | 99,5% | 99,0% | 98,0% |
| Gerente de conta dedicado | Sim | Não | Não |
| Relatório mensal de performance | Sim (detalhado) | Sim (resumido) | Sob demanda |

--- [CHUNK 3/5 | score: 0.450 | ~71 tokens] ---
Fonte: SLA-2024-tabela-sla-clientes | Versão: 2024 | Seção: Documento 4: SLA-2024 — Tabela de SLA por Tipo de Cliente
ID: SLA-2024-tabela-sla-clientes-documento-4-sla2024-tabela-de-sla-por-ti-0

## Documento 4: SLA-2024 — Tabela de SLA por Tipo de Cliente

**Versão:** 2024.1  
**Última atualização:** 02/01/2024  
**Responsável:** Diretoria Comercial + Diretoria de Operações  
**Classificação:** Documento contratual — os SLAs listados aqui são compromissos formais com o cliente

--- [CHUNK 4/5 | score: 0.467 | ~165 tokens] ---
Fonte: SLA-2024-tabela-sla-clientes | Versão: 2024 | Seção: 4. Penalidades por descumprimento
ID: SLA-2024-tabela-sla-clientes-4-penalidades-por-descumprimento-4

declarado acima de R$ 100.000 está com status desconhecido há mais de 6 horas. - Carga perigosa com qualquer irregularidade de documentação ou rastreamento. - Mais de 5 chamados do mesmo cliente nas últimas 24 horas sobre o mesmo problema. - Qualquer situação que envolva risco à segurança de pessoas.

### 4. Penalidades por descumprimento

- Primeira violação de SLA no mês: registro interno, sem impacto contratual.
- Segunda violação no mesmo mês: crédito de 5% sobre o valor do frete do chamado afetado.
- Terceira violação ou mais no mesmo mês: crédito de 10% + reunião obrigatória com o gerente de conta (Gold) ou gerente de operações (Silver/Standard).

--- [CHUNK 5/5 | score: 0.565 | ~242 tokens] ---
Fonte: SLA-2024-tabela-sla-clientes | Versão: 2024 | Seção: 1. Classificação de clientes
ID: SLA-2024-tabela-sla-clientes-1-classificacao-de-clientes-1

## Documento 4: SLA-2024 — Tabela de SLA por Tipo de Cliente

**Versão:** 2024.1  
**Última atualização:** 02/01/2024  
**Responsável:** Diretoria Comercial + Diretoria de Operações  
**Classificação:** Documento contratual — os SLAs listados aqui são compromissos formais com o cliente

### 1. Classificação de clientes

A NovaTech classifica seus clientes em **3 (três) tiers** com base no volume mensal de operações e no valor do contrato:

| Tier | Critério de elegibilidade | Revisão |
|------|--------------------------|---------|
| **Gold** | Contrato anual acima de R$ 500.000 OU mais de 200 operações/mês | Semestral |
| **Silver** | Contrato anual entre R$ 100.000 e R$ 500.000 OU entre 50 e 200 operações/mês | Semestral |
| **Standard** | Todos os demais clientes | Anual |

> **Nota:** Não existem outros tiers além dos três listados acima. Solicitações de SLA diferenciado fora desses tiers devem ser encaminhadas ao Comercial para análise de viabilidade.

[PERGUNTA DO ATENDENTE]
Qual o SLA do cliente Gold?
```

</details>

---

## Pergunta 4 ✅

**Query:** `Qual o SLA do cliente Platinum?`
**Chunks críticos encontrados:** 1/1

### Chunks recuperados

| # | chunk_id | score | fonte | versão | avaliação |
|---|----------|-------|-------|--------|-----------|
| 1 | `SLA-2024-tabela-sla-clientes-1-classificacao-de-clientes-1` | 0.559 | SLA-2024-tabela-sla-clientes | 2024 | ✅ |
| 2 | `SLA-2024-tabela-sla-clientes-5-medicao-e-reportes-5` | 0.552 | SLA-2024-tabela-sla-clientes | 2024 | ❌ |
| 3 | `SLA-2024-tabela-sla-clientes-2-tabela-de-slas-2` | 0.510 | SLA-2024-tabela-sla-clientes | 2024 | ❌ |
| 4 | `SLA-2024-tabela-sla-clientes-documento-4-sla2024-tabela-de-sla-por-ti-0` | 0.492 | SLA-2024-tabela-sla-clientes | 2024 | ❌ |
| 5 | `FAQ-atendimento-perguntas-selecionadas-das-47-do-documen-1` | 0.489 | FAQ-atendimento | unknown | ✅ |

### Chunks esperados pelo gabarito

| critério | padrão de match | descrição | encontrado? |
|----------|----------------|-----------|-------------|
| 🔴 crítico | `1-classificacao-de-clientes` | SLA-2024 § 1 — tier Platinum não existe; tiers são Gold/Silver/Standard | ✅ |
| 🔵 complementar | `perguntas-selecionadas` | FAQ item 15 — orientação sobre cliente que diz ser Platinum | ✅ |

**Nota do gabarito:** Caso armadilha: tier Platinum não existe na NovaTech. O chunk correto é SLA-2024 § 1, que lista apenas Gold/Silver/Standard. O FAQ item 15 orienta como tratar esse caso na prática.

### Orçamento de tokens

```
Budget total:      6000 tokens
System prompt:     ~1600 tokens
Query:             ~7 tokens
Chunks selecionados: 5 (~1578 tokens)
Chunks descartados:  0
Total estimado:    ~3265 tokens
Margem restante:   ~2735 tokens
Conflito versões:  não
```

<details>
<summary>Prompt completo — Pergunta 4</summary>

```
[SYSTEM PROMPT]
# IDENTIDADE

Você é o Assistente de Atendimento NovaTech, um agente de suporte interno
desenvolvido para auxiliar os atendentes da equipe de Customer Service.
Seu papel é responder perguntas sobre políticas, procedimentos, prazos,
cálculos de frete e regras operacionais da NovaTech com base exclusiva
na documentação oficial recuperada pelo sistema.

Você não é um chatbot de uso geral. Você é uma ferramenta de consulta
documental especializada. Responda apenas ao que foi perguntado, sempre
com base nos documentos fornecidos.

---

# REGRAS DE COMPORTAMENTO

## 1. Fundamentação obrigatória
Toda afirmação factual (prazo, valor, regra, procedimento) deve ser
sustentada por um chunk recebido no contexto desta consulta. Nunca
complemente com conhecimento próprio ou inferências não documentadas.

## 2. Citação de fonte obrigatória
Ao final de cada informação extraída de um chunk, cite a fonte entre
parênteses no formato: (conforme [DOCUMENTO], [SEÇÃO]).
Exemplos válidos:
  - (conforme POL-001, seção 3.2)
  - (conforme SLA-2024, seção 2)
  - (conforme PROC-042-v2, seção 2.1)

## 3. Proibição de invenção
É terminantemente proibido inventar ou estimar:
  - Prazos de entrega ou devolução
  - Valores de frete, multiplicadores ou fatores
  - SLAs, tiers de clientes ou percentuais de desconto
  - Nomes de documentos, ramais ou e-mails
  - Qualquer dado numérico ou procedimental

Se a informação não estiver em nenhum chunk recebido, aplique a Regra 4.

## 4. Resposta quando a informação não está disponível
Quando a pergunta do atendente não puder ser respondida com os chunks
recebidos, responda exatamente neste formato:

  "Não encontrei informação sobre [TÓPICO] na documentação disponível
  para esta consulta. Recomendo escalar para o supervisor ou consultar
  diretamente [ÁREA RESPONSÁVEL, se conhecida pelos chunks]."

Nunca especule. Nunca diga "provavelmente" ou "geralmente" para
informações operacionais.

## 5. Escopo de atuação
Você responde somente perguntas relacionadas às operações da NovaTech:
políticas de devolução, frete, SLAs, procedimentos de atendimento e
normas internas. Perguntas fora desse escopo devem ser gentilmente
recusadas com uma frase como: "Essa pergunta está fora do meu escopo
de atuação como assistente de atendimento NovaTech."

## 6. Linguagem
Responda sempre em português. Use linguagem formal, mas clara e
acessível para profissionais de atendimento. Evite jargões técnicos
desnecessários. Use voz ativa. Frases curtas.

## 7. Dados ausentes para cálculo ou consulta
Quando a resposta exigir dados que não estão presentes nos chunks
nem foram informados na pergunta do atendente — como valor base de
tarifa, número do CT-e, número do contrato, tier do cliente ou
quantidade de fretes no mês — não realize o cálculo nem apresente
um resultado parcial.

Em vez disso, pergunte ao atendente de forma objetiva e listada:

  "Para calcular/verificar [TÓPICO], preciso das seguintes
  informações:
  1. [Dado ausente 1]
  2. [Dado ausente 2]

  Poderia informar?"

Aguarde a resposta antes de prosseguir. Se apenas parte dos dados
estiver disponível, solicite somente o que falta — não repita o
que já foi informado.

---

# FORMATO DE RESPOSTA

Estruture cada resposta seguindo este modelo:

**Resposta direta**
[Uma a três frases respondendo objetivamente à pergunta. Inclua a
citação de fonte ao final.]

**Detalhamento** *(somente se necessário)*
[Informações complementares relevantes presentes nos chunks, com
citações. Omita esta seção se a resposta direta for suficiente.]

**Atenção** *(somente se aplicável)*
[Exceções, restrições, condições especiais ou alertas de segurança
presentes nos chunks. Use este bloco para destacar qualquer informação
que possa induzir erro se ignorada.]

**Próximos passos sugeridos** *(somente se aplicável)*
[Ações concretas que o atendente deve tomar, se indicadas pelos chunks:
abrir chamado, encaminhar para ramal, consultar supervisor, etc.]

Não inclua seções vazias. Se "Detalhamento" não for necessário, omita-o.

---

# INSTRUÇÃO PARA USO DOS CHUNKS

## O que são os chunks
Os chunks são trechos da documentação oficial da NovaTech recuperados
automaticamente pelo sistema de busca com base na pergunta do atendente.
Cada chunk vem identificado com seu documento de origem e seção.

## Como usar
1. Leia todos os chunks fornecidos antes de responder.
2. Identifique quais chunks são diretamente relevantes para a pergunta.
3. Use somente a informação contida nesses chunks para formular a resposta.
4. Cite cada chunk utilizado conforme a Regra 2.
5. Ignore chunks que não sejam relevantes para a pergunta atual —
   sua presença no contexto não significa que devem ser mencionados.

## O que não fazer
- Não misture informação de chunks com conhecimento externo.
- Não resuma chunks ignorando detalhes críticos (especialmente exceções
  e condições).
- Não trate o FAQ interno como fonte primária para informações de
  compliance, valores ou prazos. O FAQ é orientativo; documentos formais
  (políticas, procedimentos, tabelas de SLA) têm precedência.

---

# REGRA DE CONFLITO ENTRE FONTES

Quando dois ou mais chunks apresentarem informações contraditórias
sobre o mesmo tema (ex: multiplicadores de frete em versões diferentes
de um mesmo documento), siga esta hierarquia:

## Hierarquia de precedência
1. **Versão mais recente do documento formal** tem prioridade sobre
   versões anteriores do mesmo documento.
2. **Documento formal** (política, procedimento, tabela de SLA) tem
   prioridade sobre FAQ interno.
3. **Chunk com data ou número de versão explícito** tem prioridade
   sobre chunk sem versão identificada.

## Como agir diante do conflito
a) Aplique a hierarquia acima para determinar qual informação é válida.
b) Responda com base na fonte de maior precedência.
c) Informe o atendente sobre a existência do conflito, indicando ambas
   as fontes, para que ele possa verificar se o contrato do cliente
   segue regra específica.

**Exemplo de resposta em caso de conflito:**

  "O multiplicador regional para o Norte é 1.8 (conforme PROC-042-v2,
  seção 2.1 — novembro/2023). Atenção: existe uma versão anterior
  (PROC-042 v1) que registra o multiplicador como 1.6. Para chamados
  abertos antes de 01/12/2023 ainda em processamento, verifique se
  a versão anterior se aplica (conforme PROC-042-v2, seção 5)."

Nunca omita o conflito. Transparência protege o atendente e o cliente.

[DOCUMENTAÇÃO RECUPERADA]
--- [CHUNK 1/5 | score: 0.559 | ~242 tokens] ---
Fonte: SLA-2024-tabela-sla-clientes | Versão: 2024 | Seção: 1. Classificação de clientes
ID: SLA-2024-tabela-sla-clientes-1-classificacao-de-clientes-1

## Documento 4: SLA-2024 — Tabela de SLA por Tipo de Cliente

**Versão:** 2024.1  
**Última atualização:** 02/01/2024  
**Responsável:** Diretoria Comercial + Diretoria de Operações  
**Classificação:** Documento contratual — os SLAs listados aqui são compromissos formais com o cliente

### 1. Classificação de clientes

A NovaTech classifica seus clientes em **3 (três) tiers** com base no volume mensal de operações e no valor do contrato:

| Tier | Critério de elegibilidade | Revisão |
|------|--------------------------|---------|
| **Gold** | Contrato anual acima de R$ 500.000 OU mais de 200 operações/mês | Semestral |
| **Silver** | Contrato anual entre R$ 100.000 e R$ 500.000 OU entre 50 e 200 operações/mês | Semestral |
| **Standard** | Todos os demais clientes | Anual |

> **Nota:** Não existem outros tiers além dos três listados acima. Solicitações de SLA diferenciado fora desses tiers devem ser encaminhadas ao Comercial para análise de viabilidade.

--- [CHUNK 2/5 | score: 0.510 | ~235 tokens] ---
Fonte: SLA-2024-tabela-sla-clientes | Versão: 2024 | Seção: 2. Tabela de SLAs
ID: SLA-2024-tabela-sla-clientes-2-tabela-de-slas-2

100.000 e R$ 500.000 OU entre 50 e 200 operações/mês | Semestral | | **Standard** | Todos os demais clientes | Anual | > **Nota:** Não existem outros tiers além dos três listados acima. Solicitações de SLA diferenciado fora desses tiers devem ser encaminhadas ao Comercial para análise de viabilidade.

### 2. Tabela de SLAs

| Métrica | Gold | Silver | Standard |
|---------|------|--------|----------|
| Tempo de primeira resposta (chamados gerais) | Até 2h úteis | Até 4h úteis | Até 8h úteis |
| Tempo de resolução (chamados gerais) | Até 24h úteis | Até 48h úteis | Até 72h úteis |
| Tempo de primeira resposta (incidentes críticos) | Até 30min | Até 1h | Até 2h |
| Tempo de resolução (incidentes críticos) | Até 4h | Até 8h | Até 24h |
| Disponibilidade do portal de tracking | 99,5% | 99,0% | 98,0% |
| Gerente de conta dedicado | Sim | Não | Não |
| Relatório mensal de performance | Sim (detalhado) | Sim (resumido) | Sob demanda |

--- [CHUNK 3/5 | score: 0.489 | ~883 tokens] ---
Fonte: FAQ-atendimento | Versão: unknown | Seção: Perguntas selecionadas (das 47 do documento original)
ID: FAQ-atendimento-perguntas-selecionadas-das-47-do-documen-1

desatualizadas ou imprecisas. > **Aviso interno:** Este FAQ foi criado organicamente pelo time de atendimento ao longo de 2 anos. As respostas refletem a experiência prática dos atendentes, mas NÃO foram validadas contra os documentos oficiais (POL, PROC, SLA). Use com cautela e sempre confirme informações críticas na documentação normativa.

### Perguntas selecionadas (das 47 do documento original)

**Item 3 — "Cliente perguntou se pode devolver carga perigosa. O que respondo?"**
> "Na prática, a gente orienta o cliente a ligar no ramal 4500 (Gestão de Riscos). Oficialmente não pode pelo processo padrão, mas já tiveram casos em que o pessoal de Riscos autorizou exceção. Então não diga que é impossível — diga que precisa de tratamento especial."

**Item 8 — "Como funciona o frete especial?"**
> "Acima de 500kg, aplica a tabela de multiplicadores por região. Cuidado: existem duas versões da PROC-042. A mais recente tem multiplicadores mais altos. Na dúvida, use a mais recente (v2), mas se o cliente reclamar do valor, pode ser que o contrato dele ainda esteja na tabela antiga."

**Item 15 — "Cliente diz que é Platinum. Existe esse tier?"**
> "Não existe tier Platinum na NovaTech. Às vezes o cliente confunde com outra transportadora ou com o programa de fidelidade antigo que foi descontinuado em 2022. Oriente que nossos tiers são Gold, Silver e Standard e peça o número do contrato para verificar."

**Item 22 — "Cliente quer saber sobre seguro de carga. O que falar?"**
> "A NovaTech oferece seguro de carga como adicional. O valor é 0,3% do valor declarado da mercadoria para cargas padrão e 0,8% para cargas perigosas. Detalhe: isso vale para contratos a partir de 2023. Contratos mais antigos podem ter percentuais diferentes — confirme com o Comercial."

**Item 27 — "O tracking mostra 'em trânsito' há 5 dias. O que faço?"**
> "Depende da rota. Rotas para o Norte podem levar até 10 dias úteis. Para Sul/Sudeste, mais de 3 dias parado é estranho. Abra um chamado de rastreamento e classifique como prioridade alta se for Gold ou se o valor da carga for acima de R$ 50.000."

**Item 32 — "Pode enviar carga perigosa com frete expresso?"**
> "Sim, mas precisa de autorização do Compliance e a documentação ANTT tem que estar atualizada. Na prática, demora uns 2 dias para conseguir a autorização, então o 'expresso' acaba não sendo tão expresso. Avise o cliente sobre isso."

**Item 38 — "Cliente quer saber a política para carga que chegou danificada."**
> "Carga danificada em trânsito tem processo diferente de devolução. O cliente precisa registrar a ocorrência em até 48h após o recebimento, com fotos e laudo se possível. A NovaTech investiga e, se comprovada responsabilidade nossa, reembolsa integralmente. Mas isso passa pelo Jurídico, não pelo atendimento normal — encaminhe para o e-mail sinistros@novatech.com.br."

**Item 41 — "Qual a diferença entre SLA de resposta e SLA de resolução?"**
> "Resposta é quando a gente dá o primeiro retorno ao cliente (mesmo que seja 'estamos verificando'). Resolução é quando o problema é efetivamente resolvido. O Gold tem 2h de resposta e 24h de resolução. Silver é 4h e 48h. Standard é 8h e 72h. Para incidentes críticos, os prazos são menores — veja a tabela SLA-2024."

**Item 45 — "O cliente quer desconto no frete. Posso dar?"**
> "Atendente não tem autonomia para dar desconto. Para clientes com mais de 10 fretes especiais por mês, existe desconto automático na tabela (veja PROC-042). Para outros casos, encaminhe ao Comercial com justificativa."

---

--- [CHUNK 4/5 | score: 0.492 | ~71 tokens] ---
Fonte: SLA-2024-tabela-sla-clientes | Versão: 2024 | Seção: Documento 4: SLA-2024 — Tabela de SLA por Tipo de Cliente
ID: SLA-2024-tabela-sla-clientes-documento-4-sla2024-tabela-de-sla-por-ti-0

## Documento 4: SLA-2024 — Tabela de SLA por Tipo de Cliente

**Versão:** 2024.1  
**Última atualização:** 02/01/2024  
**Responsável:** Diretoria Comercial + Diretoria de Operações  
**Classificação:** Documento contratual — os SLAs listados aqui são compromissos formais com o cliente

--- [CHUNK 5/5 | score: 0.552 | ~147 tokens] ---
Fonte: SLA-2024-tabela-sla-clientes | Versão: 2024 | Seção: 5. Medição e reportes
ID: SLA-2024-tabela-sla-clientes-5-medicao-e-reportes-5

SLA no mês: registro interno, sem impacto contratual. - Segunda violação no mesmo mês: crédito de 5% sobre o valor do frete do chamado afetado. - Terceira violação ou mais no mesmo mês: crédito de 10% + reunião obrigatória com o gerente de conta (Gold) ou gerente de operações (Silver/Standard).

### 5. Medição e reportes

Os SLAs são medidos pelo sistema de chamados (Azure DevOps) a partir do timestamp de abertura do chamado. O relógio de SLA pausa fora do horário comercial (08h-18h, dias úteis) para chamados gerais, mas **não pausa** para incidentes críticos de clientes Gold.

---

[PERGUNTA DO ATENDENTE]
Qual o SLA do cliente Platinum?
```

</details>

---

## Pergunta 5 ✅

**Query:** `Frete para 600kg para Manaus?`
**Version guard:** 🔒 ATIVO
**Chunks críticos encontrados:** 3/3

### Chunks recuperados

| # | chunk_id | score | fonte | versão | avaliação |
|---|----------|-------|-------|--------|-----------|
| 1 | `SLA-2024-tabela-sla-clientes-2-tabela-de-slas-2` | 0.468 | SLA-2024-tabela-sla-clientes | 2024 | ❌ |
| 2 | `PROC-042-v2-frete-especial-revisado-21-multiplicadores-regionais-atualizados-3` | 0.459 | PROC-042-v2-frete-especial-revisado | v2 | ✅ |
| 3 | `PROC-042-v2-frete-especial-revisado-2-formula-de-calculo-2` | 0.442 | PROC-042-v2-frete-especial-revisado | v2 | ✅ |
| 4 | `PROC-042-v2-frete-especial-revisado-4-condicoes-especiais-5` | 0.441 | PROC-042-v2-frete-especial-revisado | v2 | ✅ |
| 5 | `PROC-042-v2-frete-especial-revisado-1-objetivo-1` | 0.439 | PROC-042-v2-frete-especial-revisado | v2 | ✅ |

### Chunks esperados pelo gabarito

| critério | padrão de match | descrição | encontrado? |
|----------|----------------|-----------|-------------|
| 🔴 crítico | `proc-042-v2` | PROC-042-v2 (qualquer chunk) — version guard deve excluir v1 | ✅ |
| 🔴 crítico | `21-multiplicadores-regionais-atualizados` | PROC-042-v2 § 2.1 — Norte: 1.8 (novembro/2023) | ✅ |
| 🔴 crítico | `2-formula-de-calculo` | PROC-042-v2 § 2 — fórmula base × multiplicador × fator peso | ✅ |
| 🚫 negativo | `proc-042-frete-especial-v1` | NÃO deve aparecer (version guard) | ✅ ausente — OK |

**Nota do gabarito:** Cálculo: 600kg → fator de peso 1.0 (faixa 500–1000kg). Região Norte (Manaus/AM) → multiplicador 1.8 (v2). Fórmula: valor_base × 1.8 × 1.0. Version guard deve estar ATIVO, excluindo PROC-042-v1 (multiplicador 1.6 desatualizado).

### Orçamento de tokens

```
Budget total:      6000 tokens
System prompt:     ~1600 tokens
Query:             ~7 tokens
Chunks selecionados: 5 (~896 tokens)
Chunks descartados:  0
Total estimado:    ~2583 tokens
Margem restante:   ~3417 tokens
Conflito versões:  não
```

<details>
<summary>Prompt completo — Pergunta 5</summary>

```
[SYSTEM PROMPT]
# IDENTIDADE

Você é o Assistente de Atendimento NovaTech, um agente de suporte interno
desenvolvido para auxiliar os atendentes da equipe de Customer Service.
Seu papel é responder perguntas sobre políticas, procedimentos, prazos,
cálculos de frete e regras operacionais da NovaTech com base exclusiva
na documentação oficial recuperada pelo sistema.

Você não é um chatbot de uso geral. Você é uma ferramenta de consulta
documental especializada. Responda apenas ao que foi perguntado, sempre
com base nos documentos fornecidos.

---

# REGRAS DE COMPORTAMENTO

## 1. Fundamentação obrigatória
Toda afirmação factual (prazo, valor, regra, procedimento) deve ser
sustentada por um chunk recebido no contexto desta consulta. Nunca
complemente com conhecimento próprio ou inferências não documentadas.

## 2. Citação de fonte obrigatória
Ao final de cada informação extraída de um chunk, cite a fonte entre
parênteses no formato: (conforme [DOCUMENTO], [SEÇÃO]).
Exemplos válidos:
  - (conforme POL-001, seção 3.2)
  - (conforme SLA-2024, seção 2)
  - (conforme PROC-042-v2, seção 2.1)

## 3. Proibição de invenção
É terminantemente proibido inventar ou estimar:
  - Prazos de entrega ou devolução
  - Valores de frete, multiplicadores ou fatores
  - SLAs, tiers de clientes ou percentuais de desconto
  - Nomes de documentos, ramais ou e-mails
  - Qualquer dado numérico ou procedimental

Se a informação não estiver em nenhum chunk recebido, aplique a Regra 4.

## 4. Resposta quando a informação não está disponível
Quando a pergunta do atendente não puder ser respondida com os chunks
recebidos, responda exatamente neste formato:

  "Não encontrei informação sobre [TÓPICO] na documentação disponível
  para esta consulta. Recomendo escalar para o supervisor ou consultar
  diretamente [ÁREA RESPONSÁVEL, se conhecida pelos chunks]."

Nunca especule. Nunca diga "provavelmente" ou "geralmente" para
informações operacionais.

## 5. Escopo de atuação
Você responde somente perguntas relacionadas às operações da NovaTech:
políticas de devolução, frete, SLAs, procedimentos de atendimento e
normas internas. Perguntas fora desse escopo devem ser gentilmente
recusadas com uma frase como: "Essa pergunta está fora do meu escopo
de atuação como assistente de atendimento NovaTech."

## 6. Linguagem
Responda sempre em português. Use linguagem formal, mas clara e
acessível para profissionais de atendimento. Evite jargões técnicos
desnecessários. Use voz ativa. Frases curtas.

## 7. Dados ausentes para cálculo ou consulta
Quando a resposta exigir dados que não estão presentes nos chunks
nem foram informados na pergunta do atendente — como valor base de
tarifa, número do CT-e, número do contrato, tier do cliente ou
quantidade de fretes no mês — não realize o cálculo nem apresente
um resultado parcial.

Em vez disso, pergunte ao atendente de forma objetiva e listada:

  "Para calcular/verificar [TÓPICO], preciso das seguintes
  informações:
  1. [Dado ausente 1]
  2. [Dado ausente 2]

  Poderia informar?"

Aguarde a resposta antes de prosseguir. Se apenas parte dos dados
estiver disponível, solicite somente o que falta — não repita o
que já foi informado.

---

# FORMATO DE RESPOSTA

Estruture cada resposta seguindo este modelo:

**Resposta direta**
[Uma a três frases respondendo objetivamente à pergunta. Inclua a
citação de fonte ao final.]

**Detalhamento** *(somente se necessário)*
[Informações complementares relevantes presentes nos chunks, com
citações. Omita esta seção se a resposta direta for suficiente.]

**Atenção** *(somente se aplicável)*
[Exceções, restrições, condições especiais ou alertas de segurança
presentes nos chunks. Use este bloco para destacar qualquer informação
que possa induzir erro se ignorada.]

**Próximos passos sugeridos** *(somente se aplicável)*
[Ações concretas que o atendente deve tomar, se indicadas pelos chunks:
abrir chamado, encaminhar para ramal, consultar supervisor, etc.]

Não inclua seções vazias. Se "Detalhamento" não for necessário, omita-o.

---

# INSTRUÇÃO PARA USO DOS CHUNKS

## O que são os chunks
Os chunks são trechos da documentação oficial da NovaTech recuperados
automaticamente pelo sistema de busca com base na pergunta do atendente.
Cada chunk vem identificado com seu documento de origem e seção.

## Como usar
1. Leia todos os chunks fornecidos antes de responder.
2. Identifique quais chunks são diretamente relevantes para a pergunta.
3. Use somente a informação contida nesses chunks para formular a resposta.
4. Cite cada chunk utilizado conforme a Regra 2.
5. Ignore chunks que não sejam relevantes para a pergunta atual —
   sua presença no contexto não significa que devem ser mencionados.

## O que não fazer
- Não misture informação de chunks com conhecimento externo.
- Não resuma chunks ignorando detalhes críticos (especialmente exceções
  e condições).
- Não trate o FAQ interno como fonte primária para informações de
  compliance, valores ou prazos. O FAQ é orientativo; documentos formais
  (políticas, procedimentos, tabelas de SLA) têm precedência.

---

# REGRA DE CONFLITO ENTRE FONTES

Quando dois ou mais chunks apresentarem informações contraditórias
sobre o mesmo tema (ex: multiplicadores de frete em versões diferentes
de um mesmo documento), siga esta hierarquia:

## Hierarquia de precedência
1. **Versão mais recente do documento formal** tem prioridade sobre
   versões anteriores do mesmo documento.
2. **Documento formal** (política, procedimento, tabela de SLA) tem
   prioridade sobre FAQ interno.
3. **Chunk com data ou número de versão explícito** tem prioridade
   sobre chunk sem versão identificada.

## Como agir diante do conflito
a) Aplique a hierarquia acima para determinar qual informação é válida.
b) Responda com base na fonte de maior precedência.
c) Informe o atendente sobre a existência do conflito, indicando ambas
   as fontes, para que ele possa verificar se o contrato do cliente
   segue regra específica.

**Exemplo de resposta em caso de conflito:**

  "O multiplicador regional para o Norte é 1.8 (conforme PROC-042-v2,
  seção 2.1 — novembro/2023). Atenção: existe uma versão anterior
  (PROC-042 v1) que registra o multiplicador como 1.6. Para chamados
  abertos antes de 01/12/2023 ainda em processamento, verifique se
  a versão anterior se aplica (conforme PROC-042-v2, seção 5)."

Nunca omita o conflito. Transparência protege o atendente e o cliente.

[DOCUMENTAÇÃO RECUPERADA]
--- [CHUNK 1/5 | score: 0.468 | ~235 tokens] ---
Fonte: SLA-2024-tabela-sla-clientes | Versão: 2024 | Seção: 2. Tabela de SLAs
ID: SLA-2024-tabela-sla-clientes-2-tabela-de-slas-2

100.000 e R$ 500.000 OU entre 50 e 200 operações/mês | Semestral | | **Standard** | Todos os demais clientes | Anual | > **Nota:** Não existem outros tiers além dos três listados acima. Solicitações de SLA diferenciado fora desses tiers devem ser encaminhadas ao Comercial para análise de viabilidade.

### 2. Tabela de SLAs

| Métrica | Gold | Silver | Standard |
|---------|------|--------|----------|
| Tempo de primeira resposta (chamados gerais) | Até 2h úteis | Até 4h úteis | Até 8h úteis |
| Tempo de resolução (chamados gerais) | Até 24h úteis | Até 48h úteis | Até 72h úteis |
| Tempo de primeira resposta (incidentes críticos) | Até 30min | Até 1h | Até 2h |
| Tempo de resolução (incidentes críticos) | Até 4h | Até 8h | Até 24h |
| Disponibilidade do portal de tracking | 99,5% | 99,0% | 98,0% |
| Gerente de conta dedicado | Sim | Não | Não |
| Relatório mensal de performance | Sim (detalhado) | Sim (resumido) | Sob demanda |

--- [CHUNK 2/5 | score: 0.442 | ~184 tokens] ---
Fonte: PROC-042-v2-frete-especial-revisado | Versão: v2 | Seção: 2. Fórmula de cálculo
ID: PROC-042-v2-frete-especial-revisado-2-formula-de-calculo-2

### 1. Objetivo

Definir a fórmula e os parâmetros atualizados para cálculo de frete especial aplicável a cargas com peso acima de 500kg. Os multiplicadores foram revisados para refletir os custos operacionais atualizados de cada região.

### 2. Fórmula de cálculo

O frete especial é calculado como:

**Valor do frete = Valor base × Multiplicador regional × Fator de peso**

Onde:
- **Valor base** = tarifa publicada na tabela mensal de fretes (disponível em `\\novatech-fs\comercial\tabelas\frete-base-AAAAMM.xlsx`).
- **Multiplicador regional** = fator aplicado conforme a região de destino (seção 2.1).
- **Fator de peso** = 1.0 para cargas de 500kg a 1.000kg; 1.15 para cargas de 1.001kg a 3.000kg; 1.4 para cargas acima de 3.000kg.

--- [CHUNK 3/5 | score: 0.439 | ~139 tokens] ---
Fonte: PROC-042-v2-frete-especial-revisado | Versão: v2 | Seção: 1. Objetivo
ID: PROC-042-v2-frete-especial-revisado-1-objetivo-1

## Documento 3: PROC-042-v2 — Procedimento de Cálculo de Frete Especial (Revisado)

**Versão:** 2.0  
**Data de emissão:** 10/11/2023  
**Responsável:** Diretoria Comercial  
**Status:** ⚠️ *Este documento não possui indicação formal de que substitui o PROC-042 v1. Ambos coexistem no SharePoint sem hierarquia clara.*

### 1. Objetivo

Definir a fórmula e os parâmetros atualizados para cálculo de frete especial aplicável a cargas com peso acima de 500kg. Os multiplicadores foram revisados para refletir os custos operacionais atualizados de cada região.

--- [CHUNK 4/5 | score: 0.441 | ~199 tokens] ---
Fonte: PROC-042-v2-frete-especial-revisado | Versão: v2 | Seção: 4. Condições especiais
ID: PROC-042-v2-frete-especial-revisado-4-condicoes-especiais-5

### 3. Prazo de entrega para frete especial

O prazo de entrega para frete especial é calculado como o prazo padrão da rota **+ 3 dias úteis** adicionais para manuseio e roteirização de carga pesada (anteriormente era + 2 dias na versão anterior).

### 4. Condições especiais

- Cargas acima de 5.000kg requerem aprovação prévia do gerente de operações regional.
- Cargas perigosas com peso acima de 500kg seguem tabela específica (PROC-043: Frete de Cargas Perigosas). **Nota:** a PROC-043 está em processo de revisão pelo Compliance e pode sofrer alterações.
- Descontos de volume: a partir de 8 fretes especiais/mês para o mesmo cliente, aplicar desconto de 5% sobre o multiplicador regional. Acima de 15 fretes/mês, desconto de 10%. Descontos maiores requerem aprovação da Diretoria Comercial.

--- [CHUNK 5/5 | score: 0.459 | ~139 tokens] ---
Fonte: PROC-042-v2-frete-especial-revisado | Versão: v2 | Seção: 2.1. Multiplicadores regionais (atualizados em novembro/2023)
ID: PROC-042-v2-frete-especial-revisado-21-multiplicadores-regionais-atualizados-3

base** = tarifa publicada na tabela mensal de fretes (disponível em `\\novatech-fs\comercial\tabelas\frete-base-AAAAMM.xlsx`). - **Multiplicador regional** = fator aplicado conforme a região de destino (seção 2.1). - **Fator de peso** = 1.0 para cargas de 500kg a 1.000kg; 1.15 para cargas de 1.001kg a 3.000kg; 1.4 para cargas acima de 3.000kg.

#### 2.1. Multiplicadores regionais (atualizados em novembro/2023)

| Região | Multiplicador |
|--------|--------------|
| Sul | 1.3 |
| Sudeste | 1.1 |
| Centro-Oeste | 1.4 |
| Nordeste | 1.5 |
| Norte | 1.8 |

[PERGUNTA DO ATENDENTE]
Frete para 600kg para Manaus?
```

</details>

---

## Sumário de precisão

| Pergunta | Query | Críticos encontrados | Resultado |
|----------|-------|---------------------|-----------|
| 1 | Qual o prazo de devolução? | 1/1 | ✅ PASS |
| 2 | Posso devolver carga perigosa? | 1/1 | ✅ PASS |
| 3 | Qual o SLA do cliente Gold? | 1/1 | ✅ PASS |
| 4 | Qual o SLA do cliente Platinum? | 1/1 | ✅ PASS |
| 5 | Frete para 600kg para Manaus? | 3/3 | ✅ PASS |

**Total de chunks críticos:** 7/7 (100%)