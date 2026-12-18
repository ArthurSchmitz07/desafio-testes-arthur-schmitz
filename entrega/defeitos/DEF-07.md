# DEF-07 — Agendamento rejeita placas minúsculas nos dois formatos

| Campo | Valor |
|---|---|
| Regra violada | [RN01 e RF02](../../docs/ESPECIFICACAO.md) |
| Severidade | Média |
| Prioridade | Média |
| Versão | RotaCerta 1.3.0 |
| Caso | [CT-A01, CT-A02](../03_casos_de_teste.md) |
| Teste que detecta | [`test_agenda_dados_validos`](../../tests/test_agendamentos.py) |

## Pré-condições

Ambiente do [README](../../README.md), base inicialmente vazia e relógio fixado em 18/12/2026 ao meio-dia de Recife. Usar a viagem V do [catálogo](../03_casos_de_teste.md) como base para o POST em `/api/v1/viagens`.

## Passos para reproduzir

Enviar V com `qwe4r56`. Em bases limpas, repetir com `QWE4R56` e depois com ` abc-1234 `.

Na raiz do projeto, executar com a falha esperada desativada para ver a divergência.

```bash
pytest --runxfail -q --tb=short "tests/test_agendamentos.py::test_agenda_dados_validos[mercosul-minuscula]"
```

## Resultado esperado

HTTP 201 com `QWE4R56` ou `ABC1234` normalizada, inclusive no GET por ID.

## Resultado obtido

As duas entradas com minúsculas retornaram 422 em `placa`. A Mercosul em maiúsculas retornou 201.

## Evidência

```text
EntradaValidaRecusada: placa: esperado 201, obtido 422
```

## Justificativa da severidade e da prioridade

**Severidade média.** O preenchimento válido bloqueia o agendamento, mas digitar em maiúsculas permite prosseguir.

**Prioridade média.** Ajustar os dois formatos antes da integração com formulários de texto livre.
