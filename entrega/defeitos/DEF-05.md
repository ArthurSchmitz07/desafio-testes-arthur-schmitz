# DEF-05 — Adicional de carga perigosa incide também sobre carga e descarga

| Campo | Valor |
|---|---|
| Regra violada | RN06, itens 2 e 3 · RF01 e RF02 |
| Severidade | Alta |
| Prioridade | Alta |
| Versão | RotaCerta 1.3.0 |
| Caso | [CT-F11, CT-F12, CT-F13 e CT-M04](../03_casos_de_teste.md) |
| Teste que detecta | [`test_adicional_apenas_sobre_distancia`](../../tests/test_calculos.py) |

## Pré-condições

Ambiente preparado conforme o [README](../../README.md). Usar a fixture `client` com base vazia. Os opcionais omitidos seguem os padrões de RF01.

## Passos para reproduzir

1. Enviar `POST /api/v1/cotacoes` com o JSON abaixo.
2. Comparar o código HTTP e o corpo da resposta com a [especificação](../../docs/ESPECIFICACAO.md).

```json
{
  "tipo_veiculo": "CARRETA",
  "distancia_km": 100,
  "peso_carga_kg": 1000,
  "carga_perigosa": true
}
```

Para observar a falha sem iniciar o servidor, executar na raiz do projeto:

```bash
pytest --runxfail -q --tb=short "tests/test_calculos.py::test_adicional_apenas_sobre_distancia"
```

## Resultado esperado

HTTP 200. O adicional incide no trecho rodado. Para 100 km, (4,90 × 100 × 1,20) + 260 = R$ 848,00. Sem pedágio, o total também é R$ 848,00.

## Resultado obtido

HTTP 200 com frete e total de R$ 900,00. A cobrança excedente de R$ 52,00 corresponde a 20% da parcela fixa de R$ 260,00.

## Evidência

Em [CT-M04](../../tests/test_agendamentos.py), agendar V com carga perigosa e MOPP verdadeiro também reproduz a cobrança. O frete esperado é 210 × 1,20 + 80 = R$ 332,00. O POST retornou 201 com R$ 348,00 e o GET confirmou esse valor. Executar `pytest --runxfail -q "tests/test_agendamentos.py::test_agenda_com_mopp_informado[perigosa]"`.

```text
frete_minimo: esperado 848.00, obtido 900.00 | valor_total: esperado 848.00, obtido 900.00
```

**Confirmação no agendamento.** Para a mesma categoria com 1.200,3 km, três praças e carga perigosa, os testes `test_combina_adicional_desconto_e_pedagio` e `test_agendamento_preserva_valores_financeiros` usam a mesma referência de RN06 e RN07. No segundo, usar a viagem V do catálogo com MOPP verdadeiro e consultar o ID gerado.

| Valores em R$ | Frete | Pedágio | Total |
|---|---:|---:|---:|
| Esperado | 6.585,99 | 111,00 | 6.696,99 |
| Cotação (200), agendamento (201) e consulta (200) | 6.632,79 | 111,00 | 6.743,79 |

A diferença de R$ 46,80 corresponde a R$ 52,00 após o desconto de 10%. Os três casos apontam para a mesma causa.

## Justificativa da severidade e da prioridade

**Severidade alta.** A sobretaxa indevida também foi gravada no agendamento e permaneceu na consulta por ID.

**Prioridade alta.** O erro afeta o preço informado e o valor registrado. Corrigir antes da liberação para evitar cobranças indevidas e ajustes em viagens já contratadas.

## Causa provável

A multiplicação pelo adicional é feita depois de somar a carga e descarga. Ver [app/calculo.py, linha 14](../../app/calculo.py#L14).
