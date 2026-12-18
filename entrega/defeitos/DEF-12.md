# DEF-12 — Dia de partida muda antes da meia-noite em Recife

| Campo | Valor |
|---|---|
| Regra violada | [RN08 e seção 2](../../docs/ESPECIFICACAO.md) |
| Severidade | Alta |
| Prioridade | Alta |
| Versão | RotaCerta 1.3.0 |
| Caso | [CT-D05](../03_casos_de_teste.md) |
| Teste que detecta | [`test_meia_noite_recife`](../../tests/test_datas.py) |

## Pré-condições

Ambiente do [README](../../README.md), base inicialmente vazia e relógio controlado pela fixture `fixar_relogio`. Usar a viagem V do [catálogo](../03_casos_de_teste.md) como base para o POST em `/api/v1/viagens`.

## Passos para reproduzir

Fixar o instante em `2026-12-19T02:59:59Z` e enviar V com partida em `2026-12-18`. Repetir em base vazia às `03:00:00Z`.

Na raiz do projeto, executar com a falha esperada desativada para ver a divergência.

```bash
pytest --runxfail -q --tb=short "tests/test_datas.py::test_meia_noite_recife[antes]"
```

## Resultado esperado

Às 23h59min59s de Recife, HTTP 201. Um segundo depois, HTTP 422 porque a data já passou.

## Resultado obtido

HTTP 422 nas duas chamadas. A primeira tratou a data local atual como passada.

## Evidência

```text
EntradaValidaRecusada: data_partida: esperado 201, obtido 422
```

## Justificativa da severidade e da prioridade

**Severidade alta.** Uma partida válida para o próprio dia fica bloqueada perto da virada local.

**Prioridade alta.** Corrigir antes da operação noturna. Esperar até o dia seguinte inviabiliza a partida prevista.
