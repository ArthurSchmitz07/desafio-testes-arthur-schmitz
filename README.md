# RotaCerta API v1.3 · Testes automatizados

![Python 3.11 ou superior](https://img.shields.io/badge/Python-3.11%2B-3776AB)
![pytest 8.3.4](https://img.shields.io/badge/pytest-8.3.4-0A6E75)
[![Testes na main](https://github.com/ArthurSchmitz07/desafio-testes-arthur-schmitz/actions/workflows/testes.yml/badge.svg?branch=main)](https://github.com/ArthurSchmitz07/desafio-testes-arthur-schmitz/actions/workflows/testes.yml)

A suíte verifica o cálculo de frete e pedágio, o agendamento de viagens, a disponibilidade dos motoristas e as mudanças de status. Usa pytest e o TestClient do FastAPI para chamar a API em memória, sem iniciar um servidor.

## Regressão de 18/12/2026

| Casos | Execuções | Aprovadas | Falhas esperadas | Falhas inesperadas | Cobertura de linhas |
|---:|---:|---:|---:|---:|---:|
| 97 | 140 | 107 | 33 | 0 | 221/222 (99,55%) |

A parametrização gera várias execuções por caso. As 33 falhas esperadas reproduzem [17 defeitos distintos](https://github.com/ArthurSchmitz07/desafio-testes-arthur-schmitz/issues/6#issuecomment-7855479910). **Recomendamos bloquear a versão 1.3.** A API permite carga perigosa sem confirmação do curso MOPP e duas viagens ativas para o mesmo motorista na mesma data.

## Entregas

| Planejamento e testes | Evidências e decisão |
|---|---|
| T1 · [Análise da especificação](entrega/01_analise_especificacao.md) | T5 · [Defeitos e reprodução](entrega/defeitos/) |
| T2 · [Plano de testes](entrega/02_plano_de_testes.md) | T6 · [Revisão dos testes gerados por IA](entrega/05_revisao_testes_ia.md) |
| T3 · [Casos e rastreabilidade](entrega/03_casos_de_teste.md) | T7 · [Integração contínua](.github/workflows/testes.yml) |
| T4 · [Suíte automatizada](tests/) | T8 · [Relatório final](entrega/06_relatorio_final.md) e [uso de IA](entrega/07_uso_de_ia.md) |

O código da API fica em [app/](app/). Os oito testes originais da banca ficam em [revisao_ia/](revisao_ia/) e podem ser executados separadamente com `pytest revisao_ia -v`.

## Execução local

Use Python 3.11 ou superior. Os exemplos e a CI usam 3.12. Na raiz do projeto, crie e ative o ambiente virtual.

**Windows · PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Se o uv gerencia o Python, crie o ambiente com `uv venv --python 3.12 --seed .venv` e use a mesma ativação.

**Linux ou macOS**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

Com o ambiente ativo, instale as dependências e rode a suíte.

```bash
python -m pip install -r requirements.txt
pytest
```

| Comando | Seleção |
|---|---|
| `pytest -m smoke` | 10 verificações essenciais |
| `pytest -m regressao` | Regressão completa, incluindo smoke |
| `pytest -m "funcional and negativo"` | Rejeições previstas pelas regras de negócio |
| `pytest -m limite` | Valores de fronteira |
| `pytest --cov=app --cov-report=term-missing` | Cobertura por arquivo e linhas não executadas |

Consulte os [marcadores](pytest.ini) para outras combinações. Os 12 cenários exploratórios ficam fora da automação.

### Como reproduzir um defeito

Cada `XFAIL` identifica uma divergência conhecida. Se o teste passar, o modo estrito sinaliza `XPASS` e a suíte falha. Para ver a falha do [DEF-10](entrega/defeitos/DEF-10.md) diretamente, execute o comando abaixo.

```bash
pytest --runxfail -q --tb=short tests/test_agendamentos.py::test_exige_mopp_em_carga_perigosa
```

Na versão 1.3, esse comando falha porque a API grava a viagem com HTTP 201 quando deveria rejeitá-la com 422.

## Diagnóstico e integração contínua

As [fixtures](tests/conftest.py) isolam os dados e fixam o relógio ao meio-dia de Recife em 18/12/2026. Os [helpers](tests/helpers/) criam entradas e verificam respostas. Cada execução substitui `logs/testes.log`, que registra caso, rota, status HTTP e resultado.

A cada push, o [GitHub Actions](https://github.com/ArthurSchmitz07/desafio-testes-arthur-schmitz/actions/workflows/testes.yml) executa o smoke e a regressão. O resumo mostra as métricas e os defeitos por severidade. O artefato `logs-testes` guarda o relatório, os logs e os XMLs por sete dias.

<details>
<summary>Gerar o relatório da CI localmente</summary>

```bash
pytest -m smoke -v --log-file=logs/smoke.log --junitxml=logs/smoke.xml
pytest -v --cov=app --cov-report=term-missing --cov-report=xml:logs/cobertura.xml --junitxml=logs/regressao.xml
python scripts/relatorio.py
```

Abra `logs/relatorio.md`. O [gerador](scripts/relatorio.py) usa a regressão para calcular os totais, sem somar o smoke duas vezes.

</details>

[Especificação](docs/ESPECIFICACAO.md) · [Instruções](INSTRUCOES.md) · [Regras](REGRAS.md)
