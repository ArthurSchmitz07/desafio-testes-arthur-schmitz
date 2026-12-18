# Revisão dos oito testes gerados por IA

**Parecer do PR — solicitar alterações.** Dos oito testes, cinco precisam de ajustes, dois devem ser substituídos e um pode ser aceito. O risco mais grave está nos testes 1 e 4. Ambos passam com defeitos conhecidos e falhariam se a API fosse corrigida conforme a [especificação v1.3](../docs/ESPECIFICACAO.md).

## Como reproduzir a revisão

Na raiz do projeto, com o ambiente virtual ativo, executar cada comando em um processo separado.

```bash
pytest -q revisao_ia --log-file=logs/revisao.log
pytest -q revisao_ia/test_gerado_por_ia.py::test_listar_viagens_retorna_a_viagem_criada --log-file=logs/revisao-isolada.log
```

Na versão 1.3.0, os oito testes passaram juntos. Na segunda execução, a listagem falhou com `assert 0 == 1`. O processo novo começou sem viagens.

O [arquivo original](../revisao_ia/test_gerado_por_ia.py#L15-L27) compartilha o cliente e o repositório em memória. A data de partida é calculada uma vez, na importação, pelo calendário da máquina. Para os testes de viagem, usar as [fixtures](../tests/conftest.py) que limpam a base antes e depois de cada caso e fixam o relógio em 18/12/2026 ao meio-dia de Recife. Gerar um dicionário novo com [dados_viagem](../tests/helpers/dados.py) a cada tentativa.

Os trechos abaixo mostram as verificações propostas com as [funções de apoio](../tests/helpers/). Os IDs remetem ao [catálogo](03_casos_de_teste.md). Quando a suíte já cobre o comportamento com dados equivalentes, o parecer indica onde encontrá-lo. As falhas conhecidas mantêm a expectativa da especificação com `xfail` estrito e o ID do defeito correspondente.

## 1. [test_frete_carreta_carga_perigosa](../revisao_ia/test_gerado_por_ia.py#L30-L35)

**Modificar · RF01 e RN06.** A entrada é estável e independente de viagens anteriores. O oráculo de `900.00` inclui os R$ 260,00 de carga e descarga na base do adicional. Isso aprova uma cobrança indevida de R$ 52,00. Para 100 km de CARRETA, o frete é (100 × 4,90 × 1,20) + 260 = **R$ 848,00**. Sem praças de pedágio, esse também é o total.

```python
dados = dados_cotacao(tipo_veiculo="CARRETA", distancia_km=100,
                      peso_carga_kg=10000, carga_perigosa=True)
corpo = cotar(client, dados)
validar_valores(corpo, frete="848.00", pedagio="0.00", total="848.00")
```

A função `cotar` exige HTTP 200 e verifica que a cotação não criou viagens. [CT-F11](../tests/test_calculos.py) cobre a mesma tarifa com outro peso válido e detecta o [DEF-05](defeitos/DEF-05.md).

## 2. [test_criar_viagem](../revisao_ia/test_gerado_por_ia.py#L38-L40)

**Modificar · RF02 e RN10.** A condição `in (200, 201, 422)` aceita até a rejeição dos dados válidos. Se a API deixar de gravar todas as viagens e passar a devolver 422, o teste continua verde. Além disso, uma reserva anterior do mesmo CPF na mesma data pode provocar 409.

Usar uma base limpa e exigir 201, ID inteiro, estado AGENDADA, data de criação, campos normalizados e valores financeiros. Consultar pelo ID e conferir a listagem. Para a CARRETA original, 500 × 4,90 + 260 = R$ 2.710,00.

```python
dados = dados_viagem(tipo_veiculo="CARRETA", distancia_km=500,
                     peso_carga_kg=20000, placa="QWE4R56")
criada = conferir_agendamento(client, dados, frete="2710.00")
verificar_viagens(client, [criada])
```

[CT-M03](../tests/test_smoke.py) verifica a criação e a persistência com VUC. A [função conferir_agendamento](../tests/helpers/viagens.py) inclui a consulta por ID.

## 3. [test_listar_viagens_retorna_a_viagem_criada](../revisao_ia/test_gerado_por_ia.py#L43-L46)

**Modificar · RF04.** O teste espera exatamente uma viagem, mas depende da gravação feita pelo teste 2. Uma viagem alheia também satisfaria a contagem. A falha isolada reproduzida acima confirma a dependência de ordem.

```python
def test_lista_a_viagem_criada(client, viagem_agendada):
    verificar_viagens(client, [viagem_agendada])
```

A fixture cria o registro no próprio teste. A verificação exige HTTP 200, total igual a um e igualdade de todos os itens, incluindo o ID. [CT-M03](../tests/test_smoke.py) já faz essa conferência após o POST. [CT-P02 a CT-P04](../tests/test_listagem.py) exercitam ordenação e paginação com vários registros.

## 4. [test_cancelar_viagem_em_transito](../revisao_ia/test_gerado_por_ia.py#L49-L54)

**Modificar · RF05 e RN09.** O teste exige 200 e CANCELADA para uma transição proibida. Há ainda uma segunda forma de passar indevidamente. Se o primeiro PATCH falhar e a viagem continuar AGENDADA, o cancelamento será permitido. O teste ignora essa resposta e usa o ID do POST sem confirmar o 201.

```python
antes = preparar_viagem(client, dados_viagem(), "EM_TRANSITO")
resposta = alterar_status(client, antes["id"], "CANCELADA")
depois = consultar_viagem(client, antes["id"])
validar_erro(resposta, 409)
assert depois == antes
```

A preparação valida a criação e a entrada em trânsito. A consulta posterior deve encontrar a viagem intacta. [CT-S07](../tests/test_status.py) reproduz o [DEF-14](defeitos/DEF-14.md), com 200 e cancelamento persistido.

## 5. [test_placas_validas](../revisao_ia/test_gerado_por_ia.py#L57-L65)

**Remover e substituir · RF02 e RN01.** O laço faz quatro cotações idênticas. A variável `placa` nunca entra na requisição e RF01 nem exige placa. O bloco `except AssertionError: pass` descarta qualquer falha da verificação HTTP. A lista também mistura formatos válidos e inválidos.

Parametrizar o POST de viagens, com uma base limpa por entrada para evitar conflito de CPF. Conferir os seguintes resultados sem capturar as falhas de asserção.

| Placa | Esperado no agendamento | Observado na rota de viagens |
|---|---|---|
| `ABC1234` | 201 e `ABC1234` | 201 |
| `ABC1D23` | 201 e `ABC1D23` | 201 |
| `abc1d23` | 201 e `ABC1D23` | 422 em `placa` |
| `AB12345` | 422 em `placa` e base vazia | 422 em `placa` |

Para as entradas válidas, conferir a placa no retorno e no GET. Para a inválida, usar `conferir_rejeicao(client, dados_viagem(placa="AB12345"), "placa")`. [CT-A01 a CT-A03](../tests/test_agendamentos.py) cobrem essas classes de entrada e identificam o [DEF-07](defeitos/DEF-07.md).

## 6. [test_cpf_valido_e_aceito](../revisao_ia/test_gerado_por_ia.py#L68-L71)

**Remover e substituir · RF02 e RN02.** O CPF do exemplo tem verificadores inválidos. O `patch` força justamente a validação sob teste a retornar verdadeiro. Em bases limpas, a mesma tentativa devolveu 422 em `motorista_cpf` sem o mock e 201 com ele. A expressão com `or` aceita qualquer resposta diferente de 422, inclusive 409, e ainda permite 422 por outro campo.

Separar aceitação e rejeição, com o validador real e isolamento entre os dois testes.

```python
def test_aceita_cpf_com_mascara(client):
    dados = dados_viagem(motorista_cpf="386.520.147-44")
    criada = conferir_agendamento(client, dados)
    assert criada["motorista_cpf"] == "38652014744"

def test_rejeita_cpf_invalido(client):
    dados = dados_viagem(motorista_cpf="123.456.789-00")
    conferir_rejeicao(client, dados, "motorista_cpf")
```

[CT-A01 e CT-A04 a CT-A07](../tests/test_agendamentos.py) verificam máscara, dígitos verificadores, repetição e comprimento. A rejeição exige 422 pelo CPF e ausência de gravação.

## 7. [test_peso_maximo_carreta](../revisao_ia/test_gerado_por_ia.py#L74-L78)

**Modificar · RN04 e RN08.** O nome sugere o peso máximo, mas 33.001 kg já excedem a capacidade. Verificar apenas 422 permite que um erro em outro campo aprove o teste. Com a data local fixada em 18/12/2026, variando apenas o peso na requisição original, foram observados os seguintes resultados.

| Peso | Esperado em RF02 | Resposta observada |
|---|---|---|
| 32.999 kg | 201 | 422 pelo CPF |
| 33.000 kg | 201 | 422 pelo peso e CPF |
| 33.001 kg | 422 apenas pelo peso | 422 pelo peso e CPF |

O CPF original tem primeiro verificador zero e sofre o [DEF-08](defeitos/DEF-08.md). A partida fixa em 20/12/2026 introduz outra causa de rejeição. Ao simular 21/12 com 32.999 kg, a API apontou CPF e data de partida.

Isolar a capacidade em RF01 com 100 km, sem adicionais. Para 32.999 e 33.000 kg, exigir 200 e frete de R$ 750,00. Para 33.001 kg, exigir 422 exclusivamente em `peso_carga_kg`. Preservar também a verificação de que uma viagem acima do limite não é gravada.

```python
dados = dados_viagem(tipo_veiculo="CARRETA", peso_carga_kg=33001)
conferir_rejeicao(client, dados, "peso_carga_kg")
```

[CT-L04 e CT-L05](../tests/test_limites.py) cobrem as três fronteiras para os cinco veículos e detectam o [DEF-06](defeitos/DEF-06.md) no limite inclusivo. No mesmo módulo, CT-A14 verifica a ausência de gravação em RF02 com VUC.

## 8. [test_tipo_veiculo_invalido](../revisao_ia/test_gerado_por_ia.py#L81-L86)

**Aceitar · RF01 e RN04.** CAMINHONETE está fora da tabela de veículos. Distância e peso são válidos. O teste exige 422 e identifica o campo correto. A cotação independe do relógio e de viagens anteriores. Como só há um campo inválido, a posição zero é adequada para esse cenário.

Como melhoria opcional, conferir também que existe uma única entrada de erro, com mensagem preenchida, e que a base permanece vazia.

```python
dados = dados_cotacao(tipo_veiculo="CAMINHONETE", distancia_km=10, peso_carga_kg=100)
verificar_rejeicao(client, dados, "tipo_veiculo")
```

[CT-L01](../tests/test_smoke.py) já cobre a mesma classe de equivalência com MOTO e usa a [verificação compartilhada](../tests/helpers/asserts.py).
