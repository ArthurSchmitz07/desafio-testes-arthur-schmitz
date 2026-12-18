# DEF-14 — Cancelamento persiste mesmo com a viagem em trânsito

| Campo | Valor |
|---|---|
| Regra violada | [RN09 e RF05](../../docs/ESPECIFICACAO.md) |
| Severidade | Alta |
| Prioridade | Alta |
| Versão | RotaCerta 1.3.0 |
| Caso | [CT-S07](../03_casos_de_teste.md) |
| Teste que detecta | [`test_transicao`](../../tests/test_status.py) |

## Pré-condições

Ambiente do [README](../../README.md), base inicialmente vazia e relógio fixado em 18/12/2026 ao meio-dia de Recife. Usar a viagem V do [catálogo](../03_casos_de_teste.md) como base para o POST em `/api/v1/viagens`.

## Passos para reproduzir

Criar V e iniciar a viagem. Enviar `PATCH /api/v1/viagens/{id}/status` com `{"status":"CANCELADA"}`. Consultar o ID.

Na raiz do projeto, executar com a falha esperada desativada para ver a divergência.

```bash
pytest --runxfail -q --tb=short "tests/test_status.py::test_transicao[S07]"
```

## Resultado esperado

HTTP 409 e viagem ainda EM_TRANSITO. A única saída permitida desse estado é ENTREGUE.

## Resultado obtido

HTTP 200. O GET confirmou CANCELADA.

## Evidência

```text
CancelamentoIndevido: Esperado 409, obtido 200 e CANCELADA persistida
```

## Justificativa da severidade e da prioridade

**Severidade alta.** Uma carga em deslocamento pode desaparecer do acompanhamento de viagens ativas e ficar em estado terminal.

**Prioridade alta.** Impedir a transição antes da liberação, pois o fluxo normal não permite desfazer o cancelamento.
