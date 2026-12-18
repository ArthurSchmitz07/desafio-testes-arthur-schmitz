# DEF-08 — CPF válido com primeiro verificador zero é rejeitado

| Campo | Valor |
|---|---|
| Regra violada | [RN02 e RF02](../../docs/ESPECIFICACAO.md) |
| Severidade | Alta |
| Prioridade | Alta |
| Versão | RotaCerta 1.3.0 |
| Caso | [CT-A04](../03_casos_de_teste.md) |
| Teste que detecta | [`test_agenda_dados_validos`](../../tests/test_agendamentos.py) |

## Pré-condições

Ambiente do [README](../../README.md), base inicialmente vazia e relógio fixado em 18/12/2026 ao meio-dia de Recife. Usar a viagem V do [catálogo](../03_casos_de_teste.md) como base para o POST em `/api/v1/viagens`.

## Passos para reproduzir

Enviar V com CPF de teste `41023781204`. Conferir o campo indicado no erro.

Na raiz do projeto, executar com a falha esperada desativada para ver a divergência.

```bash
pytest --runxfail -q --tb=short "tests/test_agendamentos.py::test_agenda_dados_validos[cpf-zero]"
```

## Resultado esperado

HTTP 201. Com pesos de 10 a 2 a soma é 155, resto 1 na divisão por 11, portanto o primeiro dígito é 0. Incluindo esse zero e pesos de 11 a 2, a soma é 183, resto 7, e o segundo dígito é 4.

## Resultado obtido

HTTP 422 com a mensagem `CPF inválido` em `motorista_cpf`.

## Evidência

```text
EntradaValidaRecusada: motorista_cpf: esperado 201, obtido 422
```

## Justificativa da severidade e da prioridade

**Severidade alta.** O motorista com documento válido fica impedido de agendar.

**Prioridade alta.** Corrigir antes da liberação, pois trocar a formatação não resolve o cálculo do verificador.
