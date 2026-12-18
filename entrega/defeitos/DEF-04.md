# DEF-04 — Frete do TRUCK arredonda meio centavo para baixo

| Campo | Valor |
|---|---|
| Regra violada | RN06, item 5 · RF01 |
| Severidade | Baixa |
| Prioridade | Média |
| Versão | RotaCerta 1.3.0 |
| Caso | [CT-F10](../03_casos_de_teste.md) |
| Teste que detecta | [`test_arredonda_meio_centavo_para_cima`](../../tests/test_calculos.py) |

## Pré-condições

Ambiente preparado conforme o [README](../../README.md). Usar a fixture `client` com base vazia. Os opcionais omitidos seguem os padrões de RF01.

## Passos para reproduzir

1. Enviar `POST /api/v1/cotacoes` com o JSON abaixo.
2. Comparar o código HTTP e o corpo da resposta com a [especificação](../../docs/ESPECIFICACAO.md).

```json
{
  "tipo_veiculo": "TRUCK",
  "distancia_km": 1000.3,
  "peso_carga_kg": 1000
}
```

Para observar a falha sem iniciar o servidor, executar na raiz do projeto:

```bash
pytest --runxfail -q --tb=short "tests/test_calculos.py::test_arredonda_meio_centavo_para_cima"
```

## Resultado esperado

HTTP 200. O frete antes de arredondar é (3,50 × 1.000,3 + 180) × 0,90 = 3.312,945. Com arredondamento meio para cima, frete e total são R$ 3.312,95.

## Resultado obtido

HTTP 200 com frete e total de R$ 3.312,94. A diferença observada é de um centavo.

## Evidência

```text
frete_minimo: esperado 3312.95, obtido 3312.94 | valor_total: esperado 3312.95, obtido 3312.94
```

## Justificativa da severidade e da prioridade

**Severidade baixa.** O efeito medido nesta cotação é de R$ 0,01 e o fluxo continua disponível.

**Prioridade média.** A divergência pode gerar diferenças de conciliação em várias viagens. Tratar após os desvios de maior valor e antes da conciliação financeira.

## Causa provável

O uso de `float` e `round` não garante a regra de arredondamento decimal meio para cima. Ver [app/calculo.py, linha 17](../../app/calculo.py#L17).
