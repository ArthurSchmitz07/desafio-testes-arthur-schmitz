# DEF-11 — Partida no 90º dia é recusada

| Campo | Valor |
|---|---|
| Regra violada | [RN08 e RF02](../../docs/ESPECIFICACAO.md) |
| Severidade | Média |
| Prioridade | Média |
| Versão | RotaCerta 1.3.0 |
| Caso | [CT-D02](../03_casos_de_teste.md) |
| Teste que detecta | [`test_partida_no_limite`](../../tests/test_datas.py) |

## Pré-condições

Ambiente do [README](../../README.md), base inicialmente vazia e relógio fixado em 18/12/2026 ao meio-dia de Recife. Usar a viagem V do [catálogo](../03_casos_de_teste.md) como base para o POST em `/api/v1/viagens`.

## Passos para reproduzir

Enviar V com `data_partida=2027-03-18`, exatamente 90 dias após 18/12/2026.

Na raiz do projeto, executar com a falha esperada desativada para ver a divergência.

```bash
pytest --runxfail -q --tb=short "tests/test_datas.py::test_partida_no_limite[2027-03-18]"
```

## Resultado esperado

HTTP 201. A janela inclui o 90º dia.

## Resultado obtido

HTTP 422 em `data_partida`, com a mensagem `A partida deve ocorrer em até 90 dias`.

## Evidência

```text
EntradaValidaRecusada: data_partida: esperado 201, obtido 422
```

## Justificativa da severidade e da prioridade

**Severidade média.** O planejamento perde o último dia da janela permitida.

**Prioridade média.** Corrigir na próxima atualização da agenda. A reserva pode ser feita no dia seguinte, com perda de antecedência.
