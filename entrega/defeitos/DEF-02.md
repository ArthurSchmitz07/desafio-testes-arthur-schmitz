# DEF-02 — Pedágio do BITREM cobra um eixo a menos por praça

| Campo | Valor |
|---|---|
| Regra violada | RN04 e RN07 · RF01 |
| Severidade | Alta |
| Prioridade | Alta |
| Versão | RotaCerta 1.3.0 |
| Caso | [CT-F05](../03_casos_de_teste.md) |
| Teste que detecta | [`test_tarifas_por_veiculo`](../../tests/test_calculos.py) |

## Pré-condições

Ambiente preparado conforme o [README](../../README.md). Usar a fixture `client` com base vazia. Os opcionais omitidos seguem os padrões de RF01.

## Passos para reproduzir

1. Enviar `POST /api/v1/cotacoes` com o JSON abaixo.
2. Comparar o código HTTP e o corpo da resposta com a [especificação](../../docs/ESPECIFICACAO.md).

```json
{
  "tipo_veiculo": "BITREM",
  "distancia_km": 100,
  "peso_carga_kg": 1000,
  "pracas_pedagio": 2
}
```

Para observar a falha sem iniciar o servidor, executar na raiz do projeto:

```bash
pytest --runxfail -q --tb=short "tests/test_calculos.py::test_tarifas_por_veiculo[BITREM]"
```

## Resultado esperado

HTTP 200. A RN04 estabelece sete eixos para o BITREM. O pedágio é 7,40 × 7 × 2 = R$ 103,60. O frete é 6,20 × 100 + 340 = R$ 960,00. Total de R$ 1.063,60.

## Resultado obtido

HTTP 200. O frete é R$ 960,00, mas a API devolve pedágio de R$ 88,80 e total de R$ 1.048,80. A diferença de R$ 14,80 equivale a um eixo por praça.

## Evidência

```text
pedagio: esperado 103.60, obtido 88.80 | valor_total: esperado 1063.60, obtido 1048.80
```

## Justificativa da severidade e da prioridade

**Severidade alta.** O preço fica abaixo do previsto e o prejuízo cresce com a quantidade de praças.

**Prioridade alta.** A diferença é recorrente nas cotações desse veículo com pedágio. Corrigir antes de usar a tabela comercial.

## Causa provável

O mapa de cobrança indica seis eixos para o BITREM, embora a tabela de veículos indique sete. Ver [app/config.py, linha 13](../../app/config.py#L13).
