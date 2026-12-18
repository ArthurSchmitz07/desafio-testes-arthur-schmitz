# DEF-06 — Peso igual à capacidade máxima é rejeitado nos cinco tipos de veículo

| Campo | Valor |
|---|---|
| Regra violada | RN04 · RF01 |
| Severidade | Alta |
| Prioridade | Alta |
| Versão | RotaCerta 1.3.0 |
| Caso | [CT-L04](../03_casos_de_teste.md) |
| Teste que detecta | [`test_aceita_peso_ate_capacidade`](../../tests/test_limites.py) |

## Pré-condições

Ambiente preparado conforme o [README](../../README.md). Usar a fixture `client` com base vazia. Os opcionais omitidos seguem os padrões de RF01.

## Passos para reproduzir

1. Enviar `POST /api/v1/cotacoes` com o JSON abaixo.
2. Comparar o código HTTP e o corpo da resposta com a [especificação](../../docs/ESPECIFICACAO.md).

```json
{
  "tipo_veiculo": "VUC",
  "distancia_km": 100,
  "peso_carga_kg": 3000
}
```

Para observar a falha sem iniciar o servidor, executar na raiz do projeto:

```bash
pytest --runxfail -q --tb=short "tests/test_limites.py::test_aceita_peso_ate_capacidade"
```

## Resultado esperado

HTTP 200. O peso de 3.000 kg é permitido para VUC. Para 100 km, o frete e o total são 2,10 × 100 + 80 = R$ 290,00, sem pedágio.

## Resultado obtido

HTTP 422 no campo `peso_carga_kg` com a mensagem `Peso acima do máximo de 3000 kg para VUC`. Todos os tipos aceitaram um quilo abaixo da capacidade e rejeitaram um quilo acima, como previsto. A divergência é a rejeição no valor exato.

## Evidência

```text
VUC: 3000 kg deveria retornar 200, recebeu 422
TOCO: 6000 kg deveria retornar 200, recebeu 422
TRUCK: 14000 kg deveria retornar 200, recebeu 422
CARRETA: 33000 kg deveria retornar 200, recebeu 422
BITREM: 45000 kg deveria retornar 200, recebeu 422
```

## Justificativa da severidade e da prioridade

**Severidade alta.** Impede cotar uma carga permitida na capacidade nominal em todos os tipos de veículo.

**Prioridade alta.** Não há como informar o peso real dessas cargas e obter a cotação na categoria correta. Corrigir antes de disponibilizar o serviço.

## Causa provável

A validação usa `>=` para rejeitar o peso e inclui a capacidade máxima entre os inválidos. Ver [app/regras.py, linha 36](../../app/regras.py#L36).
