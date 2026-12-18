# Testes da RotaCerta API v1.3

Os testes usam pytest e o TestClient do FastAPI. Execute os comandos na raiz do repositório. Não é necessário iniciar um servidor. O desafio exige Python 3.11 ou superior. A execução local e a integração contínua usam Python 3.12.

## Preparação

No Windows com PowerShell e Python 3.12, crie e ative o ambiente virtual.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Se o Python 3.12 for gerenciado pelo uv, use `uv venv --python 3.12 --seed .venv` para criar o ambiente.

No Linux ou macOS, use os comandos equivalentes.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

Com o ambiente ativo, instale as dependências e execute a suíte.

```bash
python -m pip install -r requirements.txt
pytest
```

## Seleção de testes

| Comando | Seleção |
|---|---|
| `pytest -m smoke` | Fluxos essenciais |
| `pytest -m regressao` | Regressão, incluindo smoke |
| `pytest -m "regressao and not smoke"` | Regressão complementar |
| `pytest -m funcional` | Comportamento e regras de negócio |
| `pytest -m contrato` | Contrato das respostas HTTP |
| `pytest -m "funcional and negativo"` | Operações que a API deve rejeitar |
| `pytest -m positivo` | Operações válidas |
| `pytest -m limite` | Valores de fronteira |
| `pytest --cov=app --cov-report=term-missing` | Suíte completa com cobertura por arquivo e linhas não exercitadas |

O [catálogo](entrega/03_casos_de_teste.md) registra as seleções planejadas e a situação da automação. Use `pytest --collect-only -q` para consultar os testes implementados. Um filtro sem testes implementados retorna o código 5 do pytest. Os cenários exploratórios dependem de premissas a confirmar e ficam fora da suíte principal.

## Dados e diagnóstico

- A fixture `client` limpa as viagens antes e depois de cada teste. Ela fixa o instante em 18/12/2026 às 15h UTC (meio-dia em Recife). Para simular outro horário, injete `fixar_relogio` e passe um `datetime` com fuso. O relógio é restaurado ao final do teste.
- `cotacao_valida` e `viagem_valida` entregam novos dicionários com as entradas Q e V do catálogo. Para mais de uma entrada por teste, use as fábricas em [dados.py](tests/helpers/dados.py). A fixture `viagem_agendada` já cria V pela API.
- Identifique cada cenário com `@pytest.mark.caso("CT-F03")`, substituindo o ID pelo correspondente no catálogo. Para casos parametrizados, use IDs descritivos sem dados pessoais.
- A cada execução, `pytest` substitui `logs/testes.log`. O log inclui o ID do caso, método, rota, status HTTP e resultado. As verificações monetárias registram valores esperados e obtidos. As requisições são registradas sem corpo, cabeçalhos ou parâmetros de consulta. Para preservar uma execução separada, use `pytest -m smoke --log-file=logs/smoke.log`.

## Integração contínua

A cada push, o [workflow de testes](.github/workflows/testes.yml) executa o smoke e depois a suíte completa com cobertura. Se o smoke falhar, o workflow mantém a falha e ainda roda a suíte completa. Consulte os logs das duas etapas no GitHub Actions. Para medir cobertura e contar resultados, use apenas a segunda etapa.

Em **Actions → Testes da RotaCerta**, abra a execução e consulte o resumo do job. O [gerador do relatório](scripts/relatorio.py) separa aprovações, falhas esperadas, falhas inesperadas, erros e testes pulados. Agrupa as falhas esperadas pelo ID do defeito e consulta a severidade no [relatório correspondente](entrega/defeitos/). A cobertura mostra a fração de linhas executadas com duas casas decimais.

O artefato `logs-testes` guarda `relatorio.md`, os logs e os XMLs de resultados e cobertura por sete dias. O workflow tenta publicar os arquivos mesmo quando os testes falham. Para gerar o mesmo relatório localmente, execute na raiz com o ambiente virtual ativo.

```bash
pytest -m smoke -v --log-file=logs/smoke.log --junitxml=logs/smoke.xml
pytest -v --cov=app --cov-report=term-missing --cov-report=xml:logs/cobertura.xml --junitxml=logs/regressao.xml
python scripts/relatorio.py
```

Abra `logs/relatorio.md`. Os links para a execução e o commit são incluídos na CI. A pasta `logs/` fica fora do Git.

Uma falha esperada (`XFAIL`) deve indicar o defeito correspondente. Uma aprovação inesperada (`XPASS`) falha a execução porque o projeto usa `xfail_strict = true`.

## Referências

[Especificação](docs/ESPECIFICACAO.md) · [Análise](entrega/01_analise_especificacao.md) · [Plano de testes](entrega/02_plano_de_testes.md) · [Instruções](INSTRUCOES.md) · [Regras](REGRAS.md)
