# RotaCerta 1.3 — Relatório final de testes

**18/12/2026 · Não liberar a versão 1.3.** Dois defeitos críticos comprometem a segurança da carga e a disponibilidade do motorista. Erros de cobrança também expõem clientes e transportadoras a perdas.

## Riscos que impedem a liberação

- **Transporte de carga perigosa.** O sistema bloqueia a viagem quando o pedido informa que o motorista não tem o curso MOPP. Quando o pedido omite esse campo, a viagem é gravada sem a confirmação exigida. [DEF-10](defeitos/DEF-10.md)
- **Disponibilidade do motorista.** Com uma viagem em trânsito, a API aceita outra reserva para o mesmo CPF e data. Também permite cancelar a viagem em curso, comprometendo o acompanhamento da carga. [DEF-13](defeitos/DEF-13.md) e [DEF-14](defeitos/DEF-14.md)
- **Cobrança.** Em uma cotação de 100 km com carreta e carga perigosa, a API calculou R$ 900,00 em vez de R$ 848,00. Os R$ 52,00 a mais vêm da aplicação do adicional sobre a tarifa fixa. No sentido oposto, o pedágio do bitrem considera um eixo a menos por praça. [DEF-05](defeitos/DEF-05.md) e [DEF-02](defeitos/DEF-02.md)

## Resultado da regressão

| Críticos | Altos | Médios | Baixos | Total |
|---:|---:|---:|---:|---:|
| 2 | 9 | 5 | 1 | **17** |

Os 97 casos exercitaram os seis requisitos funcionais e as onze regras de negócio, da cotação ao encerramento da viagem, incluindo consultas e rotas de apoio. Os testes cobriram **221 de 222 linhas (99,55%)**. O relógio controlado substituiu a leitura da hora real.

Das [140 execuções](https://github.com/ArthurSchmitz07/desafio-testes-arthur-schmitz/issues/6#issuecomment-7855479910), **107 passaram e 33 reproduziram falhas conhecidas** em 28 casos. Várias entradas expuseram o mesmo defeito. A automação terminou com sucesso porque todas as falhas já estavam identificadas. Não houve erros nem testes pulados.

## Limites da avaliação e próxima decisão

Os 12 cenários exploratórios do [catálogo](03_casos_de_teste.md) ficaram fora da regressão e dependem de esclarecimentos sobre as regras. As reservas foram enviadas em sequência. O comportamento sob pedidos simultâneos, o desempenho sob carga e a segurança em profundidade permanecem sem avaliação.

**Para reavaliar a liberação**, corrigir os dois defeitos críticos e as divergências financeiras, confirmar as correções e repetir a regressão. Produto e operação devem registrar quais riscos residuais aceitam, em especial o cancelamento de viagens em trânsito.
