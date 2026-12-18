# DEF-09 — CPF com todos os dígitos iguais permite criar viagem

| Campo | Valor |
|---|---|
| Regra violada | [RN02 e RF02](../../docs/ESPECIFICACAO.md) |
| Severidade | Alta |
| Prioridade | Alta |
| Versão | RotaCerta 1.3.0 |
| Caso | [CT-A06](../03_casos_de_teste.md) |
| Teste que detecta | [`test_rejeita_cpf_repetido`](../../tests/test_agendamentos.py) |

## Pré-condições

Ambiente do [README](../../README.md), base inicialmente vazia e relógio fixado em 18/12/2026 ao meio-dia de Recife. Usar a viagem V do [catálogo](../03_casos_de_teste.md) como base para o POST em `/api/v1/viagens`.

## Passos para reproduzir

Enviar V com `11111111111`. Consultar a lista. Repetir em base vazia com `00000000000`.

Na raiz do projeto, executar com a falha esperada desativada para ver a divergência.

```bash
pytest --runxfail -q --tb=short "tests/test_agendamentos.py::test_rejeita_cpf_repetido[uns]"
```

## Resultado esperado

HTTP 422 em `motorista_cpf` e nenhuma viagem criada em cada tentativa.

## Resultado obtido

Nos dois testes o POST retornou 201 e a listagem confirmou uma viagem AGENDADA.

## Evidência

```text
GravacaoIndevida: Esperado 422, obtido 201 com viagem persistida
```

## Justificativa da severidade e da prioridade

**Severidade alta.** A viagem fica vinculada a uma identificação inválida e o controle de disponibilidade usa esse CPF.

**Prioridade alta.** Bloquear a gravação antes de novas reservas para evitar registros que precisem ser saneados.
