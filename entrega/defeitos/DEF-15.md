# DEF-15 — Status desconhecido gera erro interno

| Campo | Valor |
|---|---|
| Regra violada | [RF05 e seção 2](../../docs/ESPECIFICACAO.md) |
| Severidade | Média |
| Prioridade | Alta |
| Versão | RotaCerta 1.3.0 |
| Caso | [CT-S17](../03_casos_de_teste.md) |
| Teste que detecta | [`test_status_desconhecido`](../../tests/test_status.py) |

## Pré-condições

Ambiente do [README](../../README.md), base inicialmente vazia e relógio fixado em 18/12/2026 ao meio-dia de Recife. Usar a viagem V do [catálogo](../03_casos_de_teste.md) como base para o POST em `/api/v1/viagens`.

## Passos para reproduzir

Criar V. Enviar `PATCH /api/v1/viagens/{id}/status` com `{"status":"FINALIZADA"}` e consultar o ID.

Na raiz do projeto, executar com a falha esperada desativada para ver a divergência.

```bash
pytest --runxfail -q --tb=short "tests/test_status.py::test_status_desconhecido"
```

## Resultado esperado

HTTP 422 com lista de erros e viagem ainda AGENDADA.

## Resultado obtido

HTTP 500 com `Internal Server Error`. O GET confirmou que a viagem permaneceu AGENDADA.

## Evidência

```text
CT-S17 | PATCH /api/v1/viagens/{id}/status | HTTP 500
```

## Justificativa da severidade e da prioridade

**Severidade média.** O consumidor perde a orientação de validação, embora a viagem permaneça intacta.

**Prioridade alta.** Tratar antes da integração para evitar retentativas automáticas de um erro de entrada.
