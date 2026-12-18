# Declaração de uso de IA — RotaCerta 1.3

Usei o ChatGPT com o agente de código Codex desde o planejamento até a elaboração dos documentos finais. O agente teve acesso ao repositório, escreveu código e documentação, executou comandos e publicou alterações no GitHub. Também solicitei a instalação e o uso da [skill ai-test-generation](../.agents/skills/ai-test-generation/SKILL.md), um roteiro para transformar requisitos em cenários e verificações de teste.

## Participação por tarefa

| Etapa | Como usei a ferramenta |
|---|---|
| Organização | Pedi a divisão em issues, prioridades, quadro Kanban e padronização de commits. O agente preparou o ambiente e atualizou o GitHub. |
| T1 e T2 · Análise e planejamento | Pedi que os possíveis achados fossem apresentados antes da redação. O agente analisou a especificação, propôs premissas e elaborou o plano por risco. |
| T3 · Casos de teste | Solicitei a skill para orientar a geração dos casos. O agente preparou a matriz de rastreabilidade e o catálogo. Pedi a classificação das suítes pensando na execução em integração contínua. |
| T4 e T5 · Automação e defeitos | Solicitei logs, funções reutilizáveis e fixtures. O agente implementou os testes, executou a regressão, investigou divergências e redigiu os relatos com evidências e propostas de severidade e prioridade. |
| T6 · Revisão | Pedi uma explicação de cada um dos oito testes fornecidos pela banca antes do documento. O agente reproduziu problemas, propôs decisões e escreveu o [parecer](05_revisao_testes_ia.md). O arquivo original permaneceu intacto. |
| T7 · Integração contínua | O agente configurou o GitHub Actions e documentou a execução. Depois que solicitei um relatório de métricas, implementou a geração automática e publicou a evidência na issue #6. |
| T8 · Comunicação | Pedi a apresentação do plano da etapa e autorizei a redação. O agente consolidou as métricas, propôs a recomendação de liberação e redigiu o relatório final e esta declaração. |

## Exemplos de pedidos feitos ao assistente

Trechos das mensagens originais, com a grafia preservada.

> “me mostre os possíveis achados antes de escrever o documento”

> “importante: tem que ter log, funções reutilizaveis e fixtures”

> “acho ideal a gente ter um quadro kamban e as issues tambem com suas prioridades, outra coisa que é muito importante é a padronização dos commits.”

> “a pipeline do github actions deveria gerar um relatorio contendo metricas da execução, seria bom rodar uma regressão e anexar o relatorio na issue pra ficar de evidencia”

## O que conferi e pedi para mudar

- **Requisitos e casos.** Reli os dez achados apresentados na análise e questionei a origem do modelo de caso de teste e a quantidade proposta. Mantive a quantidade e pedi que o catálogo diferenciasse smoke, regressão e exploração. Os 12 cenários sujeitos a premissas ficaram separados dos 97 casos automatizados.
- **Evidência de execução.** Ao procurar a documentação para validar a issue #6, identifiquei que os resultados estavam dispersos entre logs, catálogo e relatos. Pedi que a própria pipeline gerasse o relatório. Essa mudança permite consultar as execuções aprovadas e distinguir as 33 falhas esperadas dos 17 defeitos distintos.
- **Revisão dos testes da banca.** Pedi para entender os problemas individualmente antes de autorizar a redação. Um exemplo discutido foi a expectativa de R$ 900,00 para o frete da carreta. Pela RN06, o adicional incide apenas sobre a distância. O valor de referência adotado foi R$ 848,00.

## Verificações executadas pelo agente

O Codex rodou a suíte em ordem inversa e repetiu a execução com `--runxfail`. As mesmas 33 execuções falharam quando a marcação de falha esperada foi desativada. Também executou isoladamente o teste de listagem da banca e reproduziu sua dependência de um registro criado por outro teste.

Na T8, o agente comparou os IDs do catálogo com o log da [regressão no GitHub Actions](https://github.com/ArthurSchmitz07/desafio-testes-arthur-schmitz/actions/runs/50404196257) e conferiu os totais por severidade nos arquivos de defeitos. Essas verificações foram automatizadas. Assumo a responsabilidade pelo conteúdo entregue.
