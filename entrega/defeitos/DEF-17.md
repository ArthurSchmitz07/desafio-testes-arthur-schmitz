# DEF-17 — Filtro por placa formatada omite viagens existentes

| Campo | Valor |
|---|---|
| Regra violada | [RF04 e RN01](../../docs/ESPECIFICACAO.md) |
| Severidade | Média |
| Prioridade | Média |
| Versão | RotaCerta 1.3.0 |
| Caso | [CT-P05](../03_casos_de_teste.md) |
| Teste que detecta | [`test_listagem`](../../tests/test_listagem.py) |

## Pré-condições

Ambiente do [README](../../README.md), base inicialmente vazia e relógio fixado em 18/12/2026 ao meio-dia de Recife. Preparar a massa X do [catálogo](../03_casos_de_teste.md) com a fixture `viagens_x`.

## Passos para reproduzir

Consultar `GET /api/v1/viagens` com `placa=" abc-1234 "` e `tamanho=3`. Repetir com `ABC1234`. O tamanho 3 evita uma página parcial.

Na raiz do projeto, executar com a falha esperada desativada para ver a divergência.

```bash
pytest --runxfail -q --tb=short "tests/test_listagem.py::test_listagem[P05]"
```

## Resultado esperado

HTTP 200 nas duas consultas, com B, E e A nessa ordem, três itens e uma página.

## Resultado obtido

A placa formatada retornou HTTP 200 com lista vazia e totais zero. O controle sem formatação encontrou as três viagens.

## Evidência

```text
PlacaNaoEncontrada: Esperadas 3 viagens, obtidas 0 com placa formatada
```

## Justificativa da severidade e da prioridade

**Severidade média.** Uma consulta válida sugere ausência de viagens, embora os registros permaneçam disponíveis.

**Prioridade média.** Corrigir junto à normalização de entrada. Enquanto isso, a busca pelo valor armazenado funciona.
