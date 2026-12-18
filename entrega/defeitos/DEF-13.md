# DEF-13 — Motorista em trânsito recebe outra viagem no mesmo dia

| Campo | Valor |
|---|---|
| Regra violada | [RN10 e RF02](../../docs/ESPECIFICACAO.md) |
| Severidade | Crítica |
| Prioridade | Alta |
| Versão | RotaCerta 1.3.0 |
| Caso | [CT-C02](../03_casos_de_teste.md) |
| Teste que detecta | [`test_bloqueia_motorista_em_transito`](../../tests/test_disponibilidade.py) |

## Pré-condições

Ambiente do [README](../../README.md), base inicialmente vazia e relógio fixado em 18/12/2026 ao meio-dia de Recife. Usar a viagem V do [catálogo](../03_casos_de_teste.md) como base para o POST em `/api/v1/viagens`.

## Passos para reproduzir

Criar V e alterar seu status para `EM_TRANSITO`. Enviar outra V com `DEF5678`, CPF `386.520.147-44` e a mesma partida. Listar a base.

Na raiz do projeto, executar com a falha esperada desativada para ver a divergência.

```bash
pytest --runxfail -q --tb=short "tests/test_disponibilidade.py::test_bloqueia_motorista_em_transito"
```

## Resultado esperado

HTTP 409 e apenas a primeira viagem em trânsito.

## Resultado obtido

HTTP 201. A consulta encontrou a primeira viagem EM_TRANSITO e a segunda AGENDADA para o mesmo CPF e data.

## Evidência

```text
GravacaoIndevida: Esperado 409, obtido 201 com viagem persistida
```

## Justificativa da severidade e da prioridade

**Severidade crítica.** Duas viagens ativas disputam o mesmo motorista e podem inviabilizar o atendimento da segunda carga.

**Prioridade alta.** Bloquear novas duplicidades antes da liberação e revisar reservas existentes.
