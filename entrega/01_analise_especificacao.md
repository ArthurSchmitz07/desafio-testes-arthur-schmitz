# Análise da especificação — RotaCerta v1.3

Revisei as convenções gerais, RF01 a RF06, RN01 a RN11 e as regras de validação da [especificação](../docs/ESPECIFICACAO.md). Encontrei dúvidas de interpretação e comportamentos sem definição explícita. Não identifiquei contradições diretas entre as regras.

As premissas abaixo permitem projetar os testes enquanto as perguntas estão em aberto. Se a API divergir apenas de uma premissa, o resultado precisa de esclarecimento antes de ser classificado como defeito.

## Perguntas e decisões de teste

| ID | Trecho / regra | Problema (ambiguidade, lacuna ou inconsistência) | Pergunta ao time | Premissa adotada | Testes afetados |
|---|---|---|---|---|---|
| AMB-01 | RF02, RN01 | **Ambiguidade.** A regra manda remover o hífen antes de validar, mas só exemplifica seu uso na posição convencional da placa antiga. | A remoção vale para qualquer posição, quantidade e modelo de placa? | Aceitar um único hífen opcional entre as três letras e os quatro dígitos do modelo antigo. Rejeitar outros usos para evitar que a normalização esconda erros de digitação. | CT-PLACA-01 |
| AMB-02 | RF02, RN02 | **Ambiguidade.** “Com ou sem pontuação” não identifica quais separadores e posições são permitidos. | Uma sequência de dígitos válida pode ter pontuação fora da máscara usual? | Aceitar apenas os 11 dígitos sem separadores ou a máscara `999.999.999-99`. Aplicar as validações da RN02 em ambos os formatos. | CT-CPF-01 |
| AMB-03 | RF02, RN03 | **Ambiguidade.** O texto explicita o tratamento de espaços para o nome. Para as localidades, só explicita a comparação sem distinção de maiúsculas e minúsculas. | Devemos retirar espaços nas pontas antes de verificar o preenchimento e a igualdade? Acentos diferenciam localidades? | Remover espaços nas pontas, rejeitar campos que fiquem vazios e comparar sem distinguir maiúsculas de minúsculas. Preservar os acentos, pois não há regra de equivalência entre grafias. | CT-LOCAL-01, CT-LOCAL-02 |
| AMB-04 | RF04 | **Lacuna.** Há um mínimo para `pagina`, mas falta o comportamento para páginas acima da última disponível. | Uma página válida sem itens deve gerar erro ou uma resposta vazia? | Retornar 200 com `itens` vazio, manter a página solicitada e calcular os totais sobre todo o conjunto filtrado. A página solicitada atende ao mínimo. | CT-PAG-01 |
| AMB-05 | RF04, RN01, §5 | **Ambiguidade.** RF04 remete à normalização da placa. O §5 prevê 422 para violações da RN01, sem esclarecer se toda a validação se aplica ao filtro. | O filtro rejeita uma placa malformada ou pesquisa o valor normalizado mesmo assim? | Aplicar RN01 integralmente. Distinguir um filtro inválido (422) de uma placa válida sem correspondência (200 com lista vazia). | CT-FILTRO-01 |
| AMB-06 | RF05 | **Lacuna.** Uma viagem inexistente e um status desconhecido na mesma requisição satisfazem as condições de 404 e 422. | Qual erro tem precedência quando os dois ocorrem juntos? | Validar o status antes de procurar a viagem. Assim, o mesmo corpo inválido recebe 422 independentemente do ID. | CT-STATUS-01 |
| AMB-07 | RF01, RF02, §5 | **Ambiguidade.** O texto define tipos e valores padrão, mas não esclarece se aceita conversão de strings nem se `null` equivale à omissão. | O corpo JSON admite tipos convertíveis? Um valor nulo aciona o padrão de um campo opcional? | Exigir os tipos declarados no corpo JSON. Aplicar padrões apenas a campos omitidos. Rejeitar `null` e strings usadas no lugar de números ou booleanos com 422. | CT-TIPO-01, CT-TIPO-02 |
| AMB-08 | RF01, RF02, RN05 | **Ambiguidade.** O limite de uma casa decimal pode se referir à escrita do número ou à precisão necessária para representá-lo. | `100.50` e `100.5` devem receber o mesmo tratamento? | Considerar o valor numérico exato. Zeros finais não alteram a distância. Rejeitar valores que exigem arredondamento para caber em uma casa decimal. | CT-DIST-01 |
| AMB-09 | RF02, RF03, §2 | **Lacuna.** O formato de data está definido, mas falta esclarecer se `criada_em` inclui hora e fuso. | O campo registra o dia ou o instante de criação? Quais representações são aceitas? | Tratar como instante ISO 8601 com fuso explícito. Comparar instantes equivalentes em UTC ou com deslocamento, para evitar diferenças de interpretação na virada do dia. | CT-CRIACAO-01 |
| AMB-10 | RF01, §5 | **Ambiguidade.** A exigência de um erro por campo inválido aparece nas regras de negócio. Falta definir se a API acumula esses erros quando também falta um campo obrigatório. | Uma falha estrutural interrompe a validação das demais regras independentes? | Retornar 422 com uma entrada por campo que possa ser validado de forma independente. Não exigir ordem nem avaliar regras que dependam do dado ausente. | CT-ERROS-01 |

## Cenários afetados

Cada ID identifica um cenário de teste. Nas variações, alterar apenas o dado indicado e manter os demais campos válidos. Para os agendamentos, usar motorista disponível e data válida. Os resultados abaixo são expectativas de projeto.

| Caso | Entrada ou condição | Resultado esperado pela premissa |
|---|---|---|
| CT-PLACA-01 | Agendar separadamente com `AB-C1234`, `ABC--1234` e `ABC-1D23`. | 422 no campo `placa` em cada tentativa. |
| CT-CPF-01 | Agendar com um CPF fictício de dígitos válidos, trocando os pontos da máscara por barras. | 422 em `motorista_cpf`. |
| CT-LOCAL-01 | Agendar com origem composta só de espaços. Depois, usar origem `Recife` e destino ` recife `. | 422 em ambas as tentativas, por origem vazia e por localidades iguais, respectivamente. |
| CT-LOCAL-02 | Agendar de `São Paulo` para `Sao Paulo`. | 201 pela comparação textual adotada. Confirmar com produto o risco de aceitar a mesma cidade com grafias diferentes. |
| CT-PAG-01 | Listar 15 viagens com `pagina=3&tamanho=10`. | 200, `itens=[]`, `pagina=3`, `tamanho=10`, `total_itens=15` e `total_paginas=2`. |
| CT-FILTRO-01 | Com a base vazia, filtrar por `123` e depois por `ABC1234`. | 422 em `placa` na primeira consulta. Na segunda, 200 com lista vazia e ambos os totais iguais a zero. |
| CT-STATUS-01 | Para um ID inexistente, solicitar `FINALIZADA` e depois `ENTREGUE`. | 422 em `status` para o valor desconhecido e 404 para o status válido. |
| CT-TIPO-01 | Cotar com `peso_carga_kg` igual a `"1000"` e, em outra requisição, com `carga_perigosa` igual a `"true"`. | 422 no campo enviado como string em cada requisição. |
| CT-TIPO-02 | Agendar carga comum omitindo `motorista_mopp` e, em cenário isolado, enviando `null`. | 201 com o padrão falso aplicado na omissão e 422 em `motorista_mopp` para o nulo explícito. |
| CT-DIST-01 | Enviar corpos JSON com os literais numéricos `100.50`, `100.5` e `100.51` em `distancia_km`, sem reserializar os números antes do envio. | As duas primeiras cotações retornam 200 com valores financeiros iguais. A última retorna 422 em `distancia_km`. |
| CT-CRIACAO-01 | Fixar o relógio em `2026-12-19T01:00:00Z`, agendar e consultar a viagem. | `criada_em` representa o mesmo instante nas duas respostas. `2026-12-18T22:00:00-03:00` é uma representação equivalente. |
| CT-ERROS-01 | Cotar com `tipo_veiculo="MOTO"`, `distancia_km=0.5` e sem `peso_carga_kg`. | 422 com uma entrada para cada um dos três campos, em qualquer ordem. |
