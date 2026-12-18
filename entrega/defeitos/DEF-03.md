# DEF-03 — Viagens de exatamente 1.000 km ficam sem o desconto de 10%

| Campo | Valor |
|---|---|
| Regra violada | RN06, item 4 · RF01 |
| Severidade | Alta |
| Prioridade | Alta |
| Versão | RotaCerta 1.3.0 |
| Caso | [CT-F08](../03_casos_de_teste.md) |
| Teste que detecta | [`test_fronteira_do_desconto`](../../tests/test_calculos.py) |

## Pré-condições

Ambiente preparado conforme o [README](../../README.md). Usar a fixture `client` com base vazia. Os opcionais omitidos seguem os padrões de RF01.

## Passos para reproduzir

1. Enviar `POST /api/v1/cotacoes` com o JSON abaixo.
2. Comparar o código HTTP e o corpo da resposta com a [especificação](../../docs/ESPECIFICACAO.md).

```json
{
  "tipo_veiculo": "VUC",
  "distancia_km": 1000,
  "peso_carga_kg": 1000
}
```

Para observar a falha sem iniciar o servidor, executar na raiz do projeto:

```bash
pytest --runxfail -q --tb=short "tests/test_calculos.py::test_fronteira_do_desconto[1000-1962.00]"
```

## Resultado esperado

HTTP 200. O limite é inclusivo. Frete de (2,10 × 1.000 + 80) × 0,90 = R$ 1.962,00. Sem praças, o total é igual ao frete.

## Resultado obtido

HTTP 200. Frete e total de R$ 2.180,00, R$ 218,00 acima do esperado. Os controles em 999,9 e 1.000,1 km retornaram os totais previstos de R$ 2.179,79 e R$ 1.962,19.

## Evidência

```text
frete_minimo: esperado 1962.00, obtido 2180.00 | valor_total: esperado 1962.00, obtido 2180.00
```

## Justificativa da severidade e da prioridade

**Severidade alta.** O cliente pode receber uma cotação sem o desconto devido, com diferença material no preço.

**Prioridade alta.** Mesmo restrita à fronteira, a divergência torna uma viagem de 1.000 km mais cara que uma de 1.000,1 km. Corrigir antes de publicar a tarifa.

## Causa provável

A comparação de distância usa `>` e exclui o próprio limite. Ver [app/calculo.py, linha 15](../../app/calculo.py#L15).
