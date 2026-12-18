# DEF-10 — Omissão de MOPP permite agendar carga perigosa

| Campo | Valor |
|---|---|
| Regra violada | [RF02, RN11 e RN10](../../docs/ESPECIFICACAO.md) |
| Severidade | Crítica |
| Prioridade | Alta |
| Versão | RotaCerta 1.3.0 |
| Caso | [CT-M06, CT-C08](../03_casos_de_teste.md) |
| Teste que detecta | [`test_exige_mopp_em_carga_perigosa`](../../tests/test_agendamentos.py) |

## Pré-condições

Ambiente do [README](../../README.md), base inicialmente vazia e relógio fixado em 18/12/2026 ao meio-dia de Recife. Usar a viagem V do [catálogo](../03_casos_de_teste.md) como base para o POST em `/api/v1/viagens`.

## Passos para reproduzir

Enviar V com `carga_perigosa=true`, omitindo `motorista_mopp`. Listar as viagens. Em outro teste, criar V comum e repetir a tentativa perigosa com outra placa, mesmo CPF e mesma data.

Na raiz do projeto, executar com a falha esperada desativada para ver a divergência.

```bash
pytest --runxfail -q --tb=short "tests/test_agendamentos.py::test_exige_mopp_em_carga_perigosa"
```

## Resultado esperado

HTTP 422 em `motorista_mopp` nas duas tentativas. O padrão é falso e a validação deve preceder a consulta de disponibilidade.

## Resultado obtido

Com a base vazia, a API gravou a viagem e devolveu 201. Com conflito, devolveu 409 pelo CPF e manteve apenas a primeira viagem. [CT-C08](../../tests/test_disponibilidade.py) cobre essa segunda manifestação.

## Evidência

```text
CT-M06 | POST /api/v1/viagens | HTTP 201
CT-C08 | POST /api/v1/viagens | HTTP 409
```

## Justificativa da severidade e da prioridade

**Severidade crítica.** O sistema libera carga perigosa sem confirmação da qualificação exigida para o motorista.

**Prioridade alta.** Impedir a liberação até validar o campo omitido com o mesmo rigor aplicado a `false` explícito.
