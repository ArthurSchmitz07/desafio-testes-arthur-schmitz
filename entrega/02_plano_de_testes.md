# Plano de testes — RotaCerta v1.3

## 1. Objetivo e escopo

Avaliar se a versão 1.3 calcula o valor correto de cada viagem e permite apenas agendamentos e mudanças de status válidos. A recomendação de liberação levará em conta o impacto dos defeitos reproduzidos e os riscos que ficarem sem teste.

### 1.1 Dentro do escopo

- **Cotação e agendamento (RF01 e RF02).** Conferir frete, pedágio, total, limites de carga e distância, dados do motorista, veículo, trajeto, data, disponibilidade e habilitação para carga perigosa.
- **Acompanhamento (RF03 a RF05).** Consultar a viagem após cada operação, verificar filtros, ordenação, paginação e transições. Confirmar que uma cotação ou uma tentativa rejeitada não altera os registros.
- **Apoio e contrato (RF06 e convenções gerais).** Verificar saúde e limpeza da base, códigos HTTP, campos retornados, representação de valores monetários e formato dos erros 404, 409 e 422.

### 1.2 Fora do escopo (e por quê)

O pacote fornece uma API em memória, sem interface gráfica ou banco externo. Ficam fora os testes de navegador e de persistência após reinício. A janela de dez horas prioriza as regras funcionais. Não haverá ensaios de carga, concorrência ou segurança aprofundada. Em particular, o teste de conflito de motorista usará requisições sucessivas e não demonstrará o comportamento de duas reservas simultâneas.

## 2. Análise de riscos

Sem histórico de incidentes, estimei a **probabilidade** pela quantidade de condições, cálculos e estados envolvidos. O **impacto** considera o efeito para a transportadora. Cada dimensão vale de 1 (baixo) a 3 (alto). Multiplico as duas notas para definir a prioridade de execução. A pontuação 9 indica prioridade crítica, 6 indica alta, 3 ou 4 indicam média e 1 ou 2 indicam baixa.

| Risco e regras | Probabilidade | Impacto | Prioridade | Como será tratado |
|---|---|---|---|---|
| R1. Cobrar frete ou pedágio incorreto (RF01, RF02, RN04–RN07) | 3 · Tarifas, eixos, adicional, desconto e arredondamento se combinam | 3 · Prejuízo ou cobrança indevida em várias viagens | Crítica (9) | Calcular valores de referência para os cinco veículos. Variar um fator por vez e depois combinar carga perigosa, desconto e pedágio. Conferir cotação e agendamento contra a mesma referência. |
| R2. Autorizar carga perigosa sem MOPP ou carga acima da capacidade (RF02, RN04, RN11) | 2 · Há um campo opcional com exigência condicional e limites por veículo | 3 · A viagem pode ser autorizada em condição insegura | Alta (6) | Cruzar tipo de carga e MOPP, incluindo omissão. Testar peso abaixo, igual e acima do máximo. Consultar a lista após rejeições. |
| R3. Reservar o mesmo motorista duas vezes ou impedir uma reserva válida (RF02, RN02, RN08, RN10) | 3 · Depende da normalização do CPF, da data e do estado anterior | 3 · Uma carga pode ficar sem motorista na data prevista | Crítica (9) | Repetir a reserva com o mesmo CPF com e sem máscara. Variar data e estado da primeira viagem. Conferir que um dado inválido gera 422 antes da análise de conflito (409). |
| R4. Cancelar uma viagem em trânsito ou reabrir uma finalizada (RF03, RF05, RN09) | 2 · A mesma ação muda de validade conforme o estado inicial | 3 · Perda do controle sobre a entrega e a disponibilidade do motorista | Alta (6) | Exercitar a matriz de estados. Após cada tentativa, consultar por ID e comparar o estado persistido com o esperado. |
| R5. Agendar no dia errado ou aceitar dados inválidos (RF02, RN01–RN03, RN08) | 3 · Fuso, limites inclusivos e formatos de entrada afetam a validação | 2 · Cadastro incorreto ou retrabalho no agendamento | Alta (6) | Simular a virada do dia em Recife. Variar placas, dígitos do CPF, nome, origem e destino isoladamente. Verificar os campos dos erros. |
| R6. Omitir viagens ou exibir registros indevidos (RF03, RF04, RN01) | 2 · Filtros, empates e última página parcial interagem | 2 · Operador pode deixar de localizar uma viagem | Média (4) | Comparar IDs, ordem e totais em listas vazias, páginas completas e parciais, com e sem filtros combinados. |
| R7. Falha nas rotas de apoio (RF06) | 1 · Operações simples | 2 · Pode comprometer a confiança na execução | Baixa (2) | Conferir versão e saúde. Criar uma viagem, executar o reset e confirmar 204 e lista vazia no mesmo teste. |

**Ordem de execução.** Começar com uma verificação rápida de R7 para confirmar que a API responde e que a limpeza da base funciona. Em seguida, cobrir R1 e R3, depois R2, R4, R5 e R6. Se faltar tempo, reduzir primeiro as combinações exploratórias de filtros e grafias. Preservar os casos de segurança, os cálculos e a verificação final da entrega.

## 3. Abordagem

Usar o `TestClient` do FastAPI para testar a integração das rotas com validações, cálculos e repositório. No nível de sistema, percorrer o fluxo de cotar, agendar, consultar, iniciar e entregar pela API. Verificar tanto operações aceitas quanto rejeitadas, incluindo o corpo da resposta e os efeitos nos dados.

Os resultados esperados virão da [especificação](../docs/ESPECIFICACAO.md). Por exemplo, para uma CARRETA com carga perigosa a 100 km, o frete esperado é `4,90 × 100 × 1,20 + 260,00 = R$ 848,00`. Aplicar o adicional só à distância. Para viagens a partir de 1.000 km, descontar 10% do frete antes de arredondar pelo método meio para cima. Somar o pedágio separadamente. Calcular os exemplos sem chamar as funções da aplicação.

| Técnica | Aplicação |
|---|---|
| Partição de equivalência | Placa antiga, Mercosul e inválida. CPF válido, com dígito verificador incorreto e com todos os dígitos iguais. |
| Análise de valor-limite | Peso 0 e 1 kg e vizinhança da capacidade. Distâncias de 999,9, 1.000 e 1.000,1 km. Partidas ontem, hoje, em 90 e em 91 dias. |
| Tabela de decisão | Cruzar carga comum ou perigosa com MOPP verdadeiro, falso ou ausente. Em outra tabela, combinar CPF, data e status para decidir se há conflito. |
| Transição de estados | Verificar os 16 pares entre os quatro estados, incluindo as repetições. Esperar 200 nas três mudanças permitidas e 409 nas demais. Testar status desconhecido separadamente (422). |

Automatizar com `pytest` os casos de regressão com expectativa definida. Explorar manualmente as dúvidas da [análise da especificação](01_analise_especificacao.md), registrando a entrada, o resultado e a premissa usada. Uma divergência sustentada apenas por uma premissa fica como dúvida para produto.

Ao encontrar uma falha, repetir o caso isolado, revisar os dados e o cálculo esperado e guardar a requisição e a resposta. Para um defeito confirmado, relacionar a regra, o caso, o teste e o relatório `DEF-NN`. Marcar com `xfail` estrito apenas o cenário que reproduz o defeito. Investigar qualquer `XPASS`.

### Seleção para a integração contínua

O [catálogo de casos](03_casos_de_teste.md) distingue o objetivo do teste, o perfil dos dados e a suíte de execução. Um caso funcional pode verificar também o contrato HTTP. Uma entrada rejeitada conforme a regra conta como teste negativo aprovado.

| Seleção | Critério | Execução |
|---|---|---|
| Smoke | 10 casos essenciais para detectar rapidamente falhas nas rotas, na cobrança e nas restrições de agendamento | Rodar os já automatizados com `pytest -m smoke` em cada push |
| Regressão | 97 casos com expectativa definida, incluindo os 10 de smoke | Selecionar com `pytest -m regressao` ou executar toda a suíte automatizada, sem filtro, para medir cobertura na CI |
| Exploração | 12 cenários ligados às premissas da T1 | Investigar separadamente. Só incluir na regressão após confirmar a expectativa |

Os números acima contam IDs planejados. Na CI, contar os testes efetivamente coletados pelo pytest. Executar a suíte completa mesmo após uma falha no smoke, desde que a instalação tenha terminado com sucesso. Usar só a execução completa para as métricas finais, sem somar o smoke novamente. Examinar as falhas esperadas pelo ID do defeito mesmo quando o processo terminar com sucesso.

## 4. Ambiente e dados de teste

- **Local.** Windows, Python 3.12.14 em `.venv`, dependências de `requirements.txt`, FastAPI 0.115.6 e pytest 8.3.4. Executar `pytest` na raiz, sem servidor externo. Repetir no GitHub Actions a cada push com Python 3.12 e cobertura de `app`.
- **Isolamento.** Usar a fixture `client`, que limpa a memória antes e depois de cada teste. Criar os registros necessários no próprio caso e usar os IDs recebidos. Preservar os arquivos originais de `app/` e `revisao_ia/`.
- **Dados.** Usar nomes e placas fictícios e CPFs gerados para teste. Partir de uma viagem válida e alterar um campo de cada vez, exceto nos casos de combinação de regras. Preparar viagens com datas iguais e IDs diferentes para verificar o desempate.
- **Tempo.** Fixar `app.relogio.agora_utc()` com `monkeypatch`. Por exemplo, às 01h UTC de 19/12/2026 ainda é dia 18 em Recife. Nesse instante, uma partida em 18/12 deve ser aceita se os demais dados forem válidos.

## 5. Critérios de entrada, de saída e de suspensão

**Entrada.** Ambiente instalado, três testes originais aprovados, especificação revisada e dados e resultados esperados definidos para o grupo que será executado.

**Suspensão e retomada.** Se a aplicação não iniciar, o estado vazar entre casos ou o relógio simulado falhar, suspender os testes afetados e registrar o impedimento. Continuar os grupos independentes. Retomar após corrigir o ambiente ou a preparação dos testes e repetir o caso de controle isolado e em conjunto com a suíte.

**Saída.** Conferir a matriz dos 17 requisitos e regras, executar os cenários críticos e altos planejados, vincular os defeitos reproduzidos às evidências e registrar a cobertura e as lacunas. A execução final deve terminar sem erros, falhas inesperadas ou `XPASS`. Se o prazo impedir o cumprimento de algum critério, indicar no relatório o que faltou e o risco correspondente.

**Decisão de liberação.** Recomendar bloqueio se persistir, por exemplo, cobrança incorreta, autorização de carga perigosa sem MOPP ou dupla reserva de motorista. Uma suíte com falhas esperadas pode terminar com sucesso mesmo com esses riscos em aberto.

## 6. Cronograma e métricas de acompanhamento

Janela de 18/12/2026 às 14h até 19/12 às 00h, em horário de Brasília. Os horários são metas de planejamento.

| Horário | Atividade | Duração |
|---|---|---:|
| 14h00–17h00 | Preparar o ambiente, analisar os requisitos e definir a estratégia (T1 e T2) | 180 min |
| 17h00–18h00 | Projetar os casos e a matriz de rastreabilidade (T3) | 60 min |
| 18h00–18h30 | Configurar a execução contínua e documentar o uso local (T7) | 30 min |
| 18h30–21h00 | Automatizar por risco e capturar evidências durante a execução (T4 e T5) | 150 min |
| 21h00–21h50 | Reproduzir, classificar e consolidar os defeitos (T5) | 50 min |
| 21h50–22h25 | Revisar os oito testes fornecidos para análise (T6) | 35 min |
| 22h25–23h05 | Consolidar resultados, recomendação e registro de uso de IA (T8) | 40 min |
| 23h05–23h35 | Revisar a entrega, executar a suíte, enviar a tag e conferir o hash para o formulário | 30 min |
| 23h35–00h00 | Margem para imprevistos antes do prazo do último push | 25 min |
| **Total** | | **600 min** |

Ao fim de cada grupo de risco, atualizar os casos e o Kanban. Antes da entrega, confrontar a matriz com a execução final e os relatórios de defeitos.

| Indicador | Como acompanhar |
|---|---|
| Cobertura de requisitos | Contar RF e RN distintos com pelo menos um caso projetado e, separadamente, com pelo menos um caso executado. Usar 17 como denominador em ambos. |
| Progresso por prioridade | Dividir casos executados por casos planejados na mesma prioridade. Identificar bloqueados e pendentes. Contar cada ID uma vez, após executar suas variações. |
| Automação | Dividir casos com teste automatizado identificado pelo total de casos projetados. |
| Resultado da suíte | Separar aprovados, falhas esperadas, falhas inesperadas, erros, testes pulados e aprovações inesperadas. |
| Cobertura de código | Executar `pytest --cov=app --cov-report=term-missing` e revisar os trechos não exercitados, começando pelos riscos críticos. |
| Defeitos | Contar IDs de defeitos distintos por severidade. Vários testes podem reproduzir o mesmo defeito. |
