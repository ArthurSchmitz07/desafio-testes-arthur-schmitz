# DEF-16 — Total de páginas desconsidera a última página parcial

| Campo | Valor |
|---|---|
| Regra violada | [RF04](../../docs/ESPECIFICACAO.md) |
| Severidade | Alta |
| Prioridade | Alta |
| Versão | RotaCerta 1.3.0 |
| Caso | [CT-P02, CT-P03, CT-P04, CT-P06, CT-P07, CT-P08](../03_casos_de_teste.md) |
| Teste que detecta | [`test_listagem`](../../tests/test_listagem.py) |

## Pré-condições

Ambiente do [README](../../README.md), base inicialmente vazia e relógio fixado em 18/12/2026 ao meio-dia de Recife. Preparar a massa X do [catálogo](../03_casos_de_teste.md) com a fixture `viagens_x`.

## Passos para reproduzir

Consultar `GET /api/v1/viagens?pagina=2&tamanho=3`. Comparar com a primeira página e com a listagem padrão.

Na raiz do projeto, executar com a falha esperada desativada para ver a divergência.

```bash
pytest --runxfail -q --tb=short "tests/test_listagem.py::test_listagem[P04]"
```

## Resultado esperado

Quatro viagens em duas páginas de tamanho 3. A página 2 contém A. Com tamanho padrão 10 há uma página.

## Resultado obtido

A página 2 trouxe A, mas informou apenas uma página no total. A consulta padrão trouxe quatro itens e informou zero páginas.

## Evidência

```text
TotalPaginasIncorreto: Esperado 2, obtido 1
```

## Justificativa da severidade e da prioridade

**Severidade alta.** Quem usa o total para navegar pode deixar viagens fora de relatórios ou da operação.

**Prioridade alta.** Corrigir antes de liberar integrações paginadas. O erro ocorre também quando os filtros deixam poucos resultados.
