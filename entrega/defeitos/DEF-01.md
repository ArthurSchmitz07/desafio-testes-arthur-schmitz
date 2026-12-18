# DEF-01 — Consulta e alteração de viagem inexistente retornam 404 sem a lista de erros

| Campo | Valor |
|---|---|
| Regra violada | [Seção 2, formato padrão de erro](../../docs/ESPECIFICACAO.md) em RF03 e RF05 |
| Severidade | Média |
| Prioridade | Média |
| Versão | RotaCerta 1.3.0 |
| Caso | [CT-G02 e CT-S18](../03_casos_de_teste.md) |
| Teste que detecta | [test_consulta_inexistente_retorna_erro_padrao](../../tests/test_consultas.py) |

## Pré-condições

Usar uma base vazia e um ID inexistente. A fixture `client` limpa os registros antes da execução.

## Passos para reproduzir

1. Consultar `GET /api/v1/viagens/999` com a base vazia.
2. Conferir o código HTTP e as chaves do JSON retornado.
3. Listar as viagens e verificar que a base continua vazia.

Para reproduzir sem servidor na raiz do projeto, desative a marca de falha esperada apenas nesta execução.

```bash
pytest tests/test_consultas.py::test_consulta_inexistente_retorna_erro_padrao --runxfail -q --tb=short
```

## Resultado esperado

HTTP 404 com uma lista `erros` contendo objetos com `campo` e `mensagem` em texto. A especificação não fixa o texto da mensagem.

## Resultado obtido

HTTP 404 com o corpo abaixo. A consulta manteve a base vazia.

```json
{"detail":"Viagem não encontrada"}
```

## Evidência

O [teste de alteração de ID ausente](../../tests/test_status.py) reproduz o mesmo corpo com `PATCH /api/v1/viagens/999/status` e `{"status":"ENTREGUE"}`. A base permanece vazia. Executar `pytest --runxfail -q tests/test_status.py::test_altera_viagem_inexistente`.

A divergência apareceu ao consultar um ID removido pelo reset (CT-H02). A reprodução direta com o ID 999 isolou a falha no formato da resposta de consulta.

```text
CT-G02 | GET /api/v1/viagens/{id} | HTTP 404
CT-G02 | GET /api/v1/viagens | HTTP 200
ListaDeErrosAusente: HTTP 404: esperava 'erros', recebi ['detail']
```

## Justificativa da severidade e da prioridade

**Severidade média.** Um cliente que percorre `erros` pode falhar ao tentar exibir o motivo da consulta malsucedida. O código HTTP ainda permite identificar a ausência da viagem e os dados permanecem intactos.

**Prioridade média.** Corrigir antes de integrar consumidores que dependam do formato comum. O tratamento temporário pelo código 404 permite priorizar primeiro falhas que comprometam cobranças ou agendamentos.

## Causa provável

Em [app/main.py, linha 93](../../app/main.py#L93), a consulta lança `HTTPException` com `detail`. O tratamento dessa resposta não a converte para o formato de erro da API.
