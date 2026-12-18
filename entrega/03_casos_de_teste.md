# Casos de teste — RotaCerta v1.3

[Especificação](../docs/ESPECIFICACAO.md) · [Premissas](01_analise_especificacao.md) · [Plano e prioridades](02_plano_de_testes.md)

Uma cotação calcula valores sem gravar viagens. O agendamento associa veículo, motorista, data e trajeto a uma viagem com ID e estado próprios. O CPF identifica o motorista, mesmo quando muda a máscara. A verificação segue três condições.

- O total é a soma do frete mínimo com o pedágio. A cotação e a viagem com os mesmos dados devem reproduzir os valores calculados pela especificação.
- Para o mesmo CPF e dia de partida, no máximo uma viagem pode estar ativa. Uma tentativa rejeitada não deve criar outra viagem.
- Só uma transição permitida pode mudar o estado da viagem. Uma leitura posterior deve refletir o estado correto.

Os 97 casos dos grupos F a H seguem as regras da especificação. Os 12 cenários da análise de requisitos estão separados no fim porque dependem de interpretações a confirmar. Os casos descrevem expectativas de projeto. A coluna **Automação** indica a existência de um teste correspondente, não o resultado da execução.

## Seleção dos casos

| Grupo | IDs | Objetivo |
|---|---:|---|
| Smoke e regressão | 10 | Verificar os fluxos essenciais e duas rejeições de agendamento com impacto operacional |
| Somente regressão | 87 | Aprofundar regras, limites, variações e transições |
| Exploratório | 12 | Investigar premissas em aberto fora da integração contínua |

**Smoke.** CT-H01 e CT-H02 verificam saúde e limpeza. CT-F03 e CT-L01 cobrem cotação e veículo inválido. CT-M03, CT-M05 e CT-C01 verificam reserva válida, habilitação e conflito de motorista. CT-G01, CT-P01 e CT-S02 cobrem consulta, listagem e início da viagem.

**Tipo** indica o foco em regra de negócio (funcional), no formato e código da resposta (contrato) ou nos dois. **Perfil** distingue aceitação, rejeição e valores de fronteira. Quando um ID reúne entradas válidas e inválidas, classificar cada variação na automação de acordo com o resultado esperado.

**Suíte** indica a seleção planejada. Só os casos com teste implementado podem ser executados pelo pytest. Todo smoke pertence também à regressão. Os marcadores e comandos estão no [README](../README.md).

## Matriz de rastreabilidade

O intervalo CT-F01–F05 inclui todos os IDs de CT-F01 a CT-F05. Cada linha aponta para os casos principais da regra. Os IDs abreviados no texto usam o mesmo prefixo CT-. As tabelas de casos detalham também os cruzamentos entre regras. As prioridades seguem os riscos R1 a R7 do plano.

| Regra | Caminho válido | Limite, rejeição ou controle | Risco e prioridade | O que conferir |
|---|---|---|---|---|
| RF01 · Cotar | CT-F01–F06 | CT-L01–L13, CT-F14 | R1 · Crítica | Valores, contrato e ausência de gravação |
| RF02 · Agendar | CT-A01, CT-A02, CT-F13 | CT-M05–M06, CT-C01–C02, CT-A13–A14 | R2, R3 · Alta e crítica | Criação única ou ausência de nova viagem |
| RF03 · Consultar | CT-G01 | CT-G02, CT-S01–S16 | R4, R6 · Alta e média | Dados e estado persistido ou 404 |
| RF04 · Listar | CT-P01–P07 | CT-P08–P13 | R6 · Média | IDs, ordem, filtros e totais |
| RF05 · Alterar status | CT-S02–S03, CT-S08 | CT-S01, CT-S04–S07, CT-S09–S18 | R4 · Alta | Estado final, conflito ou erro de entrada |
| RF06 · Apoio | CT-H01, CT-H02 | CT-H03 | R7 · Baixa | Saúde, versão e ausência de dados após reset |
| RN01 · Placa | CT-A01–A02, CT-P05 | CT-A03 | R5, R6 · Alta e média | Normalização e formato |
| RN02 · CPF | CT-A01, CT-A04 | CT-A05–A07, CT-C01 | R3, R5 · Crítica e alta | Dígitos, máscara e identidade |
| RN03 · Nome e trajeto | CT-A01, CT-A08 | CT-A09–A12 | R5 · Alta | Tamanho e localidades diferentes |
| RN04 · Veículo e capacidade | CT-F01–F05 | CT-L01–L05, CT-A14 | R1, R2 · Crítica e alta | Tipo e limites por veículo |
| RN05 · Distância | CT-L06 | CT-L07–L08 | R1 · Crítica | Extremos e precisão |
| RN06 · Frete | CT-F01–F06, CT-F12–F13 | CT-F07–F11 | R1 · Crítica | Base do adicional, desconto e arredondamento |
| RN07 · Pedágio | CT-F01–F05, CT-F12 | CT-F06, CT-L09–L10 | R1 · Crítica | Eixos, praças e soma |
| RN08 · Data | CT-D01–D02 | CT-D03–D06 | R5 · Alta | Dia de Recife e janela de 90 dias |
| RN09 · Estados | CT-S02–S03, CT-S08 | CT-S01, CT-S04–S07, CT-S09–S16 | R4 · Alta | 16 pares de estados |
| RN10 · Disponibilidade | CT-C03–C06 | CT-C01–C02, CT-C07–C08 | R3 · Crítica | Reserva ativa e ordem das validações |
| RN11 · Carga perigosa | CT-M01–M04 | CT-M05–M06 | R2 · Alta | Exigência de MOPP no agendamento |

RF06 não define entrada inválida, portanto o controle é repetir a limpeza com a base vazia. Para RN06 e RN07, usar também casos sem adicional, desconto ou pedágio para detectar cobranças indevidas. A API não especifica interface gráfica nem perfis de acesso. Concorrência e segurança aprofundada seguem fora do escopo do plano.

## Preparação e leitura dos casos

Cada ID começa com a base em memória vazia, exceto pelos registros que a própria linha manda preparar. Repetir cada variação em isolamento. Guardar os IDs recebidos, sem presumir o número inicial. Fixar o relógio em `2026-12-18T15:00:00Z`, salvo indicação específica. **D** é 18/12/2026 em Recife.

- **Q** é uma cotação VUC, 100 km, 1.000 kg. Omitir `carga_perigosa` e `pracas_pedagio` para usar os padrões. Usar o mesmo corpo nas variações, substituindo só os dados indicados.
- **V** é Q acrescida de placa `ABC1234`, nome fictício `Lia Paiva`, CPF de teste `38652014744`, Recife → Caruaru e partida em `2026-12-19` (D+1). Omitir `motorista_mopp` salvo indicação. Para o segundo motorista, usar `Nilo Reis` e `41023780143`.
- **PE** = partição de equivalência. **VL** = análise de valor-limite. **TD** = tabela de decisão. **TE** = transição de estados.
- A preparação de cada grupo, somada às condições da linha, define o ponto de partida. Cada entrada descreve a ação, e a coluna de resultado informa o que verificar. A regra e a técnica indicadas no grupo se aplicam a todas as suas linhas.

### Verificações comuns

| Operação | O que verificar em cada variação |
|---|---|
| Cotar · `POST /api/v1/cotacoes` | Se aceita, 200 com tipo, distância, indicador de perigo e número de praças conforme a entrada ou os padrões `false` e `0`. Conferir os três valores financeiros. Nenhuma cotação cria ou modifica viagens. |
| Agendar · `POST /api/v1/viagens` | Se aceita, 201, ID inteiro sequencial, `AGENDADA`, `criada_em` e dados da entrada com CPF e placa normalizados. Para V comum, frete `290.00`, pedágio `0.00` e total `290.00`. Consultar por ID para confirmar a gravação. |
| Consultar e listar · `GET /api/v1/viagens/{id}` e `GET /api/v1/viagens` | Conferir os campos dos registros esperados. Nenhum ID extra, registro duplicado ou alteração dos dados após leitura. |
| Alterar · `PATCH /api/v1/viagens/{id}/status` | Enviar `{"status":"<destino>"}`. Comparar o estado retornado e a consulta posterior. Preservar ID, demais dados e valores financeiros. |
| Rejeição | Em 404, 409 ou 422, exigir `erros` com entradas contendo `campo` e `mensagem` em texto. Para erros de validação, conferir uma entrada por campo inválido, sem exigir texto literal ou ordem. Comparar os registros antes e depois para excluir criação ou alteração indevida. |

### Referência financeira

Cada valor monetário é uma string com ponto e duas casas decimais. Calcular com as tarifas de RN04, sem arredondar etapas intermediárias.

1. Multiplicar a tarifa pela distância. Se a carga for perigosa, multiplicar esse componente por 1,20.
2. Somar a parcela de carga e descarga. A partir de 1.000 km, multiplicar essa soma por 0,90. Arredondar o frete para centavos pelo método meio para cima.
3. Calcular o pedágio por `7,40 × eixos × praças` e somá-lo ao frete arredondado.

**Dois casos que distinguem erros de arredondamento**

- **CT-F10.** (3,50 × 1.000,3 + 180) × 0,90 = 3.312,945. O meio centavo eleva o frete para R$ 3.312,95.
- **CT-F12 e CT-F13.** 4,90 × 1.200,3 × 1,20 + 260 = 7.317,764. Com o desconto, 6.585,9876 vira R$ 6.585,99. Arredondar antes do desconto daria R$ 6.585,98. As três praças para cinco eixos custam R$ 111,00. Assim, cotação e viagem devem totalizar R$ 6.696,99.

Os 97 casos de regressão estão automatizados em [tests/](../tests/). “Não” identifica os 12 cenários exploratórios manuais. Um ID pode ter várias entradas parametrizadas. Os links DEF identificam as divergências reproduzidas em uma ou mais dessas entradas.

## Frete e pedágio

**R1 · Crítica.** RF01, RN04, RN06 e RN07. Cotar Q com as alterações da linha. Em F13, agendar V (RF02). Em F14, guardar os dados de uma viagem antes de cotar. Onde as praças forem omitidas, esperar o padrão zero.

| ID | Técnica | Entrada | HTTP · frete / pedágio / total | Tipo | Perfil | Suíte | Automação |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CT-F01 | PE | VUC, 100 km, 2 praças | 200 · 290.00 / 29.60 / 319.60 | Funcional | Positivo | Regressão | Sim · `test_tarifas_por_veiculo` |
| CT-F02 | PE | TOCO, 100 km, 2 praças | 200 · 400.00 / 29.60 / 429.60 | Funcional | Positivo | Regressão | Sim · `test_tarifas_por_veiculo` |
| CT-F03 | PE | TRUCK, 100 km, 8.000 kg, 2 praças | 200 · 530.00 / 44.40 / 574.40 | Funcional | Positivo | Smoke + regressão | Sim · `test_cotacao_truck_sem_adicionais` |
| CT-F04 | PE | CARRETA, 100 km, 2 praças | 200 · 750.00 / 74.00 / 824.00 | Funcional | Positivo | Regressão | Sim · `test_tarifas_por_veiculo` |
| CT-F05 | PE | BITREM, 100 km, 2 praças | 200 · 960.00 / 103.60 / 1063.60 | Funcional | Positivo | Regressão | Sim · `test_tarifas_por_veiculo` ([DEF-02](defeitos/DEF-02.md)) |
| CT-F06 | PE | Q sem os opcionais | 200 · 290.00 / 0.00 / 290.00, `carga_perigosa=false` e `pracas_pedagio=0` | Funcional + contrato | Positivo | Regressão | Sim · `test_cotacao_com_opcionais_omitidos` |
| CT-F07 | VL | VUC, 999,9 km | 200 · 2179.79 / 0.00 / 2179.79 | Funcional | Positivo · limite | Regressão | Sim · `test_fronteira_do_desconto` |
| CT-F08 | VL | VUC, 1.000 km | 200 · 1962.00 / 0.00 / 1962.00 | Funcional | Positivo · limite | Regressão | Sim · `test_fronteira_do_desconto` ([DEF-03](defeitos/DEF-03.md)) |
| CT-F09 | VL | VUC, 1.000,1 km | 200 · 1962.19 / 0.00 / 1962.19 | Funcional | Positivo · limite | Regressão | Sim · `test_fronteira_do_desconto` |
| CT-F10 | VL | TRUCK, 1.000,3 km, empate no meio centavo | 200 · 3312.95 / 0.00 / 3312.95 | Funcional | Positivo · limite | Regressão | Sim · `test_arredonda_meio_centavo_para_cima` ([DEF-04](defeitos/DEF-04.md)) |
| CT-F11 | PE | CARRETA, 100 km, carga perigosa, sem praças | 200 · 848.00 / 0.00 / 848.00 | Funcional | Positivo | Regressão | Sim · `test_adicional_apenas_sobre_distancia` ([DEF-05](defeitos/DEF-05.md)) |
| CT-F12 | PE | CARRETA, 1.200,3 km, perigosa, 3 praças | 200 · 6585.99 / 111.00 / 6696.99 | Funcional | Positivo | Regressão | Sim · `test_combina_adicional_desconto_e_pedagio` ([DEF-05](defeitos/DEF-05.md)) |
| CT-F13 | PE | Agendar V com os dados de F12 e MOPP verdadeiro | 201 · 6585.99 / 111.00 / 6696.99, inclusive na leitura | Funcional | Positivo | Regressão | Sim · `test_agendamento_preserva_valores_financeiros` ([DEF-05](defeitos/DEF-05.md)) |
| CT-F14 | PE | Com V cadastrada, cotar Q e consultar a base | 200 · 290.00 / 0.00 / 290.00. Apenas V permanece, sem alterações | Funcional | Positivo | Regressão | Sim · `test_cotacao_preserva_viagem_existente` |

## Limites de entrada

**R1 e R2 · Crítica e alta.** RF01. Cotar Q com as substituições abaixo. Para RN04, usar cada veículo com sua capacidade M em kg. VUC 3.000, TOCO 6.000, TRUCK 14.000, CARRETA 33.000 e BITREM 45.000.

| ID | Técnica | Regra | Entrada | Resultado esperado | Tipo | Perfil | Suíte | Automação |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CT-L01 | PE | RN04 | MOTO, 10 km, 50 kg | 422 em `tipo_veiculo` | Funcional + contrato | Negativo | Smoke + regressão | Sim · `test_tipo_de_veiculo_inexistente` |
| CT-L02 | VL | RN04 | Peso −1 ou 0 kg | 422 em `peso_carga_kg` | Funcional | Negativo · limite | Regressão | Sim · `test_rejeita_peso_nao_positivo` |
| CT-L03 | VL | RN04 | VUC, 1 kg | 200, frete e total `290.00` | Funcional | Positivo · limite | Regressão | Sim · `test_aceita_um_quilo` |
| CT-L04 | VL | RN04 | Cada veículo com M−1 e M kg | 200. Frete e total iguais, na ordem dos veículos acima. Valores de `290.00`, `400.00`, `530.00`, `750.00` e `960.00` | Funcional | Positivo · limite | Regressão | Sim · `test_aceita_peso_ate_capacidade` ([DEF-06](defeitos/DEF-06.md) apenas para M kg) |
| CT-L05 | VL | RN04 | Cada veículo com M+1 kg | 422 em `peso_carga_kg` para os cinco tipos | Funcional | Negativo · limite | Regressão | Sim · `test_rejeita_peso_acima_da_capacidade` |
| CT-L06 | VL | RN05 | Distância 1 e 3.000 km | 200, frete e total `82.10` e `5742.00`, respectivamente | Funcional | Positivo · limite | Regressão | Sim · `test_aceita_extremos_da_distancia` |
| CT-L07 | VL | RN05 | Distância 0,9 ou 3.000,1 km | 422 em `distancia_km` | Funcional | Negativo · limite | Regressão | Sim · `test_rejeita_distancia_invalida` |
| CT-L08 | PE | RN05 | Distância 12,34 km | 422 em `distancia_km` | Funcional | Negativo | Regressão | Sim · `test_rejeita_distancia_invalida` |
| CT-L09 | VL | RN07 | 0 e 50 praças explícitas | 200, frete `290.00`. Pedágios `0.00` e `740.00`, totais `290.00` e `1030.00` | Funcional | Positivo · limite | Regressão | Sim · `test_aceita_extremos_de_pracas` |
| CT-L10 | VL | RF01 | −1 ou 51 praças | 422 em `pracas_pedagio` | Funcional | Negativo · limite | Regressão | Sim · `test_rejeita_quantidade_de_pracas` |
| CT-L11 | PE | RF01 | Omitir, um por vez, tipo, peso e distância | 422 em `tipo_veiculo`, `peso_carga_kg` ou `distancia_km`, conforme a omissão | Contrato | Negativo | Regressão | Sim · `test_rejeita_campo_obrigatorio_ausente` |
| CT-L12 | PE | RF01 | Peso como lista vazia ou como 1,5 kg | 422 em `peso_carga_kg` | Contrato | Negativo | Regressão | Sim · `test_rejeita_tipo_incompativel_de_peso` |
| CT-L13 | PE | RN04, RN05 | Peso 0, distância 0 e 51 praças juntos | 422 com `peso_carga_kg`, `distancia_km` e `pracas_pedagio` | Funcional + contrato | Negativo | Regressão | Sim · `test_retorna_um_erro_por_campo_invalido` |

## Cadastro da viagem

**R2 e R5 · Alta.** RF02. Agendar V. Nas variações de nome, contar os caracteres desconsiderando espaços nas pontas.

| ID | Técnica | Regra | Entrada | Resultado esperado | Tipo | Perfil | Suíte | Automação |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CT-A01 | PE | RN01, RN02 | Variar um campo por vez em V. Placa `ABC-1234`, placa ` abc-1234 ` ou CPF `386.520.147-44` | 201, `ABC1234` e `38652014744` no retorno e na consulta | Funcional | Positivo | Regressão | Sim · `test_agenda_dados_validos` ([DEF-07](defeitos/DEF-07.md)) |
| CT-A02 | PE | RN01 | Placa Mercosul `QWE4R56` ou `qwe4r56` | 201, placa `QWE4R56` | Funcional | Positivo | Regressão | Sim · `test_agenda_dados_validos` ([DEF-07](defeitos/DEF-07.md)) |
| CT-A03 | PE | RN01 | Placa `AB12345`, `ABC1D2` ou vazia | 422 em `placa` | Funcional | Negativo | Regressão | Sim · `test_rejeita_dados_invalidos` |
| CT-A04 | PE | RN02 | CPF `41023781204` com primeiro verificador zero | 201, preservar os 11 dígitos | Funcional | Positivo | Regressão | Sim · `test_agenda_dados_validos` ([DEF-08](defeitos/DEF-08.md)) |
| CT-A05 | PE | RN02 | CPF `38652014754` ou `38652014745` | 422 em `motorista_cpf` para cada dígito verificador alterado | Funcional | Negativo | Regressão | Sim · `test_rejeita_dados_invalidos` |
| CT-A06 | PE | RN02 | CPF `11111111111` ou `00000000000` | 422 em `motorista_cpf` | Funcional | Negativo | Regressão | Sim · `test_rejeita_cpf_repetido` ([DEF-09](defeitos/DEF-09.md)) |
| CT-A07 | VL | RN02 | CPF `3865201474` ou `386520147440` | 422 em `motorista_cpf` | Funcional | Negativo · limite | Regressão | Sim · `test_rejeita_dados_invalidos` |
| CT-A08 | VL | RN03 | Nome ` L ` ou 100 letras A entre espaços | 201 para os comprimentos 1 e 100 | Funcional | Positivo · limite | Regressão | Sim · `test_agenda_dados_validos` |
| CT-A09 | VL | RN03 | Nome vazio, só espaços ou 101 letras A | 422 em `motorista_nome` | Funcional | Negativo · limite | Regressão | Sim · `test_rejeita_dados_invalidos` |
| CT-A10 | PE | RN03 | Origem vazia | 422 em `origem` | Funcional | Negativo | Regressão | Sim · `test_rejeita_dados_invalidos` |
| CT-A11 | PE | RN03 | Destino vazio | 422 em `destino` | Funcional | Negativo | Regressão | Sim · `test_rejeita_dados_invalidos` |
| CT-A12 | PE | RN03 | Recife → Recife ou Recife → RECIFE | 422 pela igualdade das localidades | Funcional | Negativo | Regressão | Sim · `test_rejeita_dados_invalidos` |
| CT-A13 | PE | RF02 | Omitir, um por vez, placa, nome, CPF, origem, destino e partida | 422 com o nome do campo omitido em cada tentativa | Contrato | Negativo | Regressão | Sim · `test_exige_campos_de_agendamento` |
| CT-A14 | VL | RN04 | VUC com 3.001 kg | 422 em `peso_carga_kg` | Funcional | Negativo · limite | Regressão | Sim · `test_impede_agendamento_acima_da_capacidade` |

## Partida e fuso horário

**R5 · Alta.** RF02 e RN08. Agendar V, substituindo a data de partida. Usar o formato AAAA-MM-DD.

| ID | Técnica | Entrada | Resultado esperado | Tipo | Perfil | Suíte | Automação |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CT-D01 | VL | D (2026-12-18) | 201, partida em D | Funcional | Positivo · limite | Regressão | Sim · `test_partida_no_limite` |
| CT-D02 | VL | D+90 (2027-03-18) | 201, partida em D+90 | Funcional | Positivo · limite | Regressão | Sim · `test_partida_no_limite` ([DEF-11](defeitos/DEF-11.md)) |
| CT-D03 | VL | D−1 (2026-12-17) | 422 em `data_partida` | Funcional | Negativo · limite | Regressão | Sim · `test_rejeita_partida_invalida` |
| CT-D04 | VL | D+91 (2027-03-19) | 422 em `data_partida` | Funcional | Negativo · limite | Regressão | Sim · `test_rejeita_partida_invalida` |
| CT-D05 | VL | Fixar 19/12 às 02:59:59Z e depois às 03:00:00Z em execuções separadas. Partida em 2026-12-18 nas duas | 201 às 23:59:59 de Recife. Um segundo depois, 422 em `data_partida`, pois já é dia 19 | Funcional | Positivo e negativo · limite | Regressão | Sim · `test_meia_noite_recife` ([DEF-12](defeitos/DEF-12.md)) |
| CT-D06 | PE | Data inexistente `2027-02-29` ou formato `19/12/2026` | 422 em `data_partida` | Contrato | Negativo | Regressão | Sim · `test_rejeita_partida_invalida` |

## Decisão sobre carga perigosa

**R2 · Alta.** RF02 e RN11. Agendar V em cada linha, informando explicitamente o tipo de carga. “Omitido” significa que a chave não aparece no JSON.

| ID | Técnica | Perigosa | MOPP | Resultado esperado | Tipo | Perfil | Suíte | Automação |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CT-M01 | TD | Não | Verdadeiro | 201, total `290.00` | Funcional | Positivo | Regressão | Sim · `test_agenda_com_mopp_informado` |
| CT-M02 | TD | Não | Falso | 201, total `290.00` | Funcional | Positivo | Regressão | Sim · `test_agenda_com_mopp_informado` |
| CT-M03 | TD | Não | Omitido | 201, total `290.00` | Funcional | Positivo | Smoke + regressão | Sim · `test_agenda_carga_comum_sem_informar_mopp` |
| CT-M04 | TD | Sim | Verdadeiro | 201, total `332.00` (210 × 1,20 + 80) | Funcional | Positivo | Regressão | Sim · `test_agenda_com_mopp_informado` ([DEF-05](defeitos/DEF-05.md)) |
| CT-M05 | TD | Sim | Falso | 422 por falta de habilitação, lista vazia | Funcional | Negativo | Smoke + regressão | Sim · `test_rejeita_carga_perigosa_com_mopp_falso` |
| CT-M06 | TD | Sim | Omitido | 422 pelo padrão falso, lista vazia | Funcional | Negativo | Regressão | Sim · `test_exige_mopp_em_carga_perigosa` ([DEF-10](defeitos/DEF-10.md)) |

## Decisão sobre disponibilidade

**R3 · Crítica.** RF02, RN02 e RN10. Antes de cada tentativa, criar V, levar ao estado indicado e guardar seu ID. Tentar outra viagem com placa DEF5678, salvo indicação na linha. Para o mesmo CPF, usar a máscara `386.520.147-44`. “Outra” data é D+2. A primeira viagem deve manter o ID e o estado. Se aceita, a segunda deve ter ID subsequente e começar em AGENDADA.

| ID | Técnica | Estado anterior | CPF | Data | Segunda viagem | Resultado esperado | Tipo | Perfil | Suíte | Automação |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CT-C01 | TD | AGENDADA | Mesmo | Mesma | Válida | 409, só a primeira | Funcional | Negativo | Smoke + regressão | Sim · `test_bloqueia_segunda_reserva_do_mesmo_cpf` |
| CT-C02 | TD | EM_TRANSITO | Mesmo | Mesma | Válida | 409, só a primeira | Funcional | Negativo | Regressão | Sim · `test_bloqueia_motorista_em_transito` ([DEF-13](defeitos/DEF-13.md)) |
| CT-C03 | TD | ENTREGUE | Mesmo | Mesma | Válida | 201, duas viagens | Funcional | Positivo | Regressão | Sim · `test_agenda_sem_conflito` |
| CT-C04 | TD | CANCELADA | Mesmo | Mesma | Válida | 201, duas viagens | Funcional | Positivo | Regressão | Sim · `test_agenda_sem_conflito` |
| CT-C05 | TD | AGENDADA | Outro | Mesma | Válida | 201, duas viagens | Funcional | Positivo | Regressão | Sim · `test_agenda_sem_conflito` |
| CT-C06 | TD | AGENDADA | Mesmo | Outra | Válida | 201, duas viagens | Funcional | Positivo | Regressão | Sim · `test_agenda_sem_conflito` |
| CT-C07 | TD | AGENDADA | Mesmo | Mesma | Placa `123` (RN01) | 422 em `placa`, só a primeira | Funcional | Negativo | Regressão | Sim · `test_valida_antes_do_conflito` |
| CT-C08 | TD | AGENDADA | Mesmo | Mesma | Perigosa sem MOPP (RN11) | 422 pela exigência de MOPP, só a primeira | Funcional | Negativo | Regressão | Sim · `test_valida_antes_do_conflito` ([DEF-10](defeitos/DEF-10.md)) |

## Consulta individual

**R6 · Média.** RF03. Consultar por ID com GET.

| ID | Técnica | Preparação e ação | Resultado esperado | Tipo | Perfil | Suíte | Automação |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CT-G01 | PE | Criar V, guardar a resposta e consultar o ID recebido | 200 com os dados gravados de V, inclusive ID, `criada_em`, estado e total `290.00` | Funcional | Positivo | Smoke + regressão | Sim · `test_consulta_viagem_por_id` |
| CT-G02 | PE | Base vazia, consultar o ID 999 | 404 no formato de erro. A lista permanece vazia | Funcional + contrato | Negativo | Regressão | Sim · `test_consulta_inexistente_retorna_erro_padrao` ([DEF-01](defeitos/DEF-01.md)) |

## Transições de estado

**R4 · Alta.** RF05 e RN09, com leitura posterior por RF03. Criar uma nova V para cada caso, exceto S18, que usa a base vazia. Partindo de AGENDADA, obter EM_TRANSITO ou CANCELADA diretamente e chegar a ENTREGUE via EM_TRANSITO. Aplicar um PATCH com o destino da linha. Os dois últimos casos tratam erros de entrada ou identificação (PE).

| ID | Técnica | Estado anterior | Destino | Resposta e leitura posterior | Tipo | Perfil | Suíte | Automação |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CT-S01 | TE | AGENDADA | AGENDADA | 409, mantém AGENDADA | Funcional | Negativo | Regressão | Sim · `test_transicao` |
| CT-S02 | TE | AGENDADA | EM_TRANSITO | 200, persiste EM_TRANSITO | Funcional | Positivo | Smoke + regressão | Sim · `test_inicia_viagem_agendada` |
| CT-S03 | TE | AGENDADA | CANCELADA | 200, persiste CANCELADA | Funcional | Positivo | Regressão | Sim · `test_transicao` |
| CT-S04 | TE | AGENDADA | ENTREGUE | 409, mantém AGENDADA | Funcional | Negativo | Regressão | Sim · `test_transicao` |
| CT-S05 | TE | EM_TRANSITO | AGENDADA | 409, mantém EM_TRANSITO | Funcional | Negativo | Regressão | Sim · `test_transicao` |
| CT-S06 | TE | EM_TRANSITO | EM_TRANSITO | 409, mantém EM_TRANSITO | Funcional | Negativo | Regressão | Sim · `test_transicao` |
| CT-S07 | TE | EM_TRANSITO | CANCELADA | 409, mantém EM_TRANSITO | Funcional | Negativo | Regressão | Sim · `test_transicao` ([DEF-14](defeitos/DEF-14.md)) |
| CT-S08 | TE | EM_TRANSITO | ENTREGUE | 200, persiste ENTREGUE | Funcional | Positivo | Regressão | Sim · `test_transicao` |
| CT-S09 | TE | CANCELADA | AGENDADA | 409, mantém CANCELADA | Funcional | Negativo | Regressão | Sim · `test_transicao` |
| CT-S10 | TE | CANCELADA | EM_TRANSITO | 409, mantém CANCELADA | Funcional | Negativo | Regressão | Sim · `test_transicao` |
| CT-S11 | TE | CANCELADA | CANCELADA | 409, mantém CANCELADA | Funcional | Negativo | Regressão | Sim · `test_transicao` |
| CT-S12 | TE | CANCELADA | ENTREGUE | 409, mantém CANCELADA | Funcional | Negativo | Regressão | Sim · `test_transicao` |
| CT-S13 | TE | ENTREGUE | AGENDADA | 409, mantém ENTREGUE | Funcional | Negativo | Regressão | Sim · `test_transicao` |
| CT-S14 | TE | ENTREGUE | EM_TRANSITO | 409, mantém ENTREGUE | Funcional | Negativo | Regressão | Sim · `test_transicao` |
| CT-S15 | TE | ENTREGUE | CANCELADA | 409, mantém ENTREGUE | Funcional | Negativo | Regressão | Sim · `test_transicao` |
| CT-S16 | TE | ENTREGUE | ENTREGUE | 409, mantém ENTREGUE | Funcional | Negativo | Regressão | Sim · `test_transicao` |
| CT-S17 | PE | AGENDADA | FINALIZADA (desconhecido) | 422, permanece AGENDADA | Contrato | Negativo | Regressão | Sim · `test_status_desconhecido` ([DEF-15](defeitos/DEF-15.md)) |
| CT-S18 | PE | ID 999 ausente | ENTREGUE | 404, nenhuma viagem criada | Funcional + contrato | Negativo | Regressão | Sim · `test_altera_viagem_inexistente` ([DEF-01](defeitos/DEF-01.md)) |

## Listagem, filtros e páginas

**R6 · Média.** RF04. Consultar por GET. Na base X, criar viagens na ordem abaixo. As letras representam os IDs devolvidos, não valores fixos. Dados não citados seguem V. Não alterar a base entre a consulta e a verificação.

| Registro | Partida | Motorista | Placa | Estado preparado |
|---|---|---|---|---|
| A | D+3 | Lia | ABC1234 | AGENDADA |
| B | D+1 | Lia | ABC1234 | CANCELADA |
| C | D+1 | Nilo | DEF5678 | AGENDADA |
| E | D+2 | Lia | ABC1234 | EM_TRANSITO |

Em cada resposta 200, conferir `pagina` e `tamanho` conforme a consulta (padrão 1 e 10). A sequência mostra os registros esperados em `itens`. Os dois números seguintes são `total_itens` e `total_paginas`, após os filtros e antes de recortar a página.

| ID | Técnica | Base | Parâmetros | Resultado esperado | Tipo | Perfil | Suíte | Automação |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CT-P01 | PE | Vazia | Sem parâmetros | 200 · [] · 0 / 0 | Funcional | Positivo | Smoke + regressão | Sim · `test_lista_vazia_com_paginacao_padrao` |
| CT-P02 | PE | X | Sem parâmetros | 200 · [B, C, E, A] · 4 / 1 | Funcional | Positivo | Regressão | Sim · `test_listagem` ([DEF-16](defeitos/DEF-16.md)) |
| CT-P03 | VL | X | pagina=1&tamanho=3 | 200 · [B, C, E] · 4 / 2 | Funcional | Positivo · limite | Regressão | Sim · `test_listagem` ([DEF-16](defeitos/DEF-16.md)) |
| CT-P04 | VL | X | pagina=2&tamanho=3 | 200 · [A] · 4 / 2 | Funcional | Positivo · limite | Regressão | Sim · `test_listagem` ([DEF-16](defeitos/DEF-16.md)) |
| CT-P05 | PE | X | placa=` abc-1234 ` e tamanho=3 (RN01) | 200 · [B, E, A] · 3 / 1 | Funcional | Positivo | Regressão | Sim · `test_listagem` ([DEF-17](defeitos/DEF-17.md)) |
| CT-P06 | PE | X | status=AGENDADA | 200 · [C, A] · 2 / 1 | Funcional | Positivo | Regressão | Sim · `test_listagem` ([DEF-16](defeitos/DEF-16.md)) |
| CT-P07 | PE | X | placa=ABC1234&status=AGENDADA | 200 · [A] · 1 / 1 | Funcional | Positivo | Regressão | Sim · `test_listagem` ([DEF-16](defeitos/DEF-16.md)) |
| CT-P08 | VL | X | pagina=2&tamanho=2 ou pagina=1&tamanho=50 | 200 · [E, A] · 4 / 2 e 200 · [B, C, E, A] · 4 / 1 | Funcional | Positivo · limite | Regressão | Sim · `test_listagem` ([DEF-16](defeitos/DEF-16.md)) |
| CT-P09 | VL | X | pagina=0 ou pagina=−1 | 422 em `pagina` | Contrato | Negativo · limite | Regressão | Sim · `test_parametro_invalido` |
| CT-P10 | VL | X | tamanho=0 ou tamanho=51 | 422 em `tamanho` | Contrato | Negativo · limite | Regressão | Sim · `test_parametro_invalido` |
| CT-P11 | PE | X | status=FINALIZADA | 422 em `status` | Contrato | Negativo | Regressão | Sim · `test_parametro_invalido` |
| CT-P12 | VL | X | pagina=1&tamanho=1 | 200 · [B] · 4 / 4 | Funcional | Positivo · limite | Regressão | Sim · `test_listagem` |
| CT-P13 | PE | X | placa=DEF5678&status=ENTREGUE | 200 · [] · 0 / 0 | Funcional | Positivo | Regressão | Sim · `test_listagem` |

## Rotas de apoio

**R7 · Baixa.** RF06. Verificar a resposta e, após o reset, consultar a listagem antes de terminar o caso. A versão exata não é fixada por RF06.

| ID | Técnica | Preparação e ação | Resultado esperado | Tipo | Perfil | Suíte | Automação |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CT-H01 | PE | Consultar `GET /health` | 200, `status` igual a `ok` e `versao` preenchida como texto | Contrato | Positivo | Smoke + regressão | Sim · `test_health` |
| CT-H02 | PE | Criar V e executar `POST /api/v1/_teste/reset` | 204 sem corpo, lista vazia e ID anterior retorna 404 | Funcional + contrato | Positivo | Smoke + regressão | Sim · `test_reset_remove_viagem` |
| CT-H03 | PE | Executar o reset com base vazia | 204 sem corpo, nenhuma viagem criada | Funcional + contrato | Positivo | Regressão | Sim · `test_reset_base_vazia` |

## Cenários dependentes de premissa

**Exploração.** Reusar Q, V e o isolamento dos demais casos. Os IDs e as perguntas correspondem à [análise da especificação](01_analise_especificacao.md). As expectativas deste grupo são provisórias. Não registrar um defeito ou marcar `xfail` com base apenas nelas.

| ID | Premissa | Regra | Técnica | Entrada | Expectativa provisória | Tipo | Perfil | Suíte | Automação |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CT-PLACA-01 | AMB-01 | RF02, RN01 | PE | Agendar V com `AB-C1234`, `ABC--1234` e `ABC-1D23` separadamente | 422 em `placa` | Funcional | Negativo | Exploratório | Não |
| CT-CPF-01 | AMB-02 | RF02, RN02 | PE | Agendar V com `386/520/147-44` | 422 em `motorista_cpf` | Funcional | Negativo | Exploratório | Não |
| CT-LOCAL-01 | AMB-03 | RF02, RN03 | PE | Agendar V com origem só de espaços ou Recife → ` recife ` | 422 por origem vazia ou localidades iguais | Funcional | Negativo | Exploratório | Não |
| CT-LOCAL-02 | AMB-03 | RF02, RN03 | PE | Agendar V de São Paulo para Sao Paulo | 201, grafias distintas | Funcional | Positivo | Exploratório | Não |
| CT-PAG-01 | AMB-04 | RF04 | VL | Criar 15 V em dias sucessivos D+1 a D+15. Listar página 3 com tamanho 10 | 200, lista vazia, página 3, tamanho 10, 15 itens e 2 páginas | Funcional | Positivo · limite | Exploratório | Não |
| CT-FILTRO-01 | AMB-05 | RF04, RN01 | PE | Na base vazia, listar com placa `123` e depois `ABC1234` | 422 em `placa`, depois 200 sem itens e com totais zero | Funcional | Positivo e negativo | Exploratório | Não |
| CT-STATUS-01 | AMB-06 | RF05 | PE | Com ID 999 ausente, solicitar FINALIZADA e depois ENTREGUE | 422 em `status`, depois 404 | Funcional + contrato | Negativo | Exploratório | Não |
| CT-TIPO-01 | AMB-07 | RF01 | PE | Cotar Q com peso `"1000"` ou carga perigosa `"true"` como strings | 422 no campo enviado como string | Contrato | Negativo | Exploratório | Não |
| CT-TIPO-02 | AMB-07 | RF02 | PE | Agendar V com MOPP omitido e em nova execução com `null` | 201 com o padrão falso, depois 422 em `motorista_mopp` | Contrato | Positivo e negativo | Exploratório | Não |
| CT-DIST-01 | AMB-08 | RF01, RN05 | VL | Cotar Q enviando os literais JSON `100.50`, `100.5` e `100.51` sem reserializar | 200 com total `291.05` nos dois primeiros e 422 em `distancia_km` no último | Funcional | Positivo e negativo · limite | Exploratório | Não |
| CT-CRIACAO-01 | AMB-09 | RF02, RF03 | PE | À 01:00Z de 19/12/2026, criar V e consultar seu ID | 201, depois 200. Ambos os instantes equivalem a `2026-12-18T22:00:00-03:00` | Contrato | Positivo | Exploratório | Não |
| CT-ERROS-01 | AMB-10 | RF01, RN04, RN05 | PE | Cotar Q com MOTO, 0,5 km e peso ausente | 422 com `tipo_veiculo`, `distancia_km` e `peso_carga_kg` | Funcional + contrato | Negativo | Exploratório | Não |

CT-H02 confirma que o reset remove a viagem e a consulta passa a retornar 404. CT-G02 verifica separadamente o corpo desse erro, para que a falha de contrato [DEF-01](defeitos/DEF-01.md) não esconda uma eventual falha na limpeza da base.
