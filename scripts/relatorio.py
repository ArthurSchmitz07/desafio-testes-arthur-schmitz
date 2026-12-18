"""Consolida os resultados do pytest e a cobertura para o resumo da CI."""

import os
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

LOGS = Path("logs")


def resultados(nome):
    suite = ET.parse(LOGS / f"{nome}.xml").find("testsuite")
    totais = Counter()
    defeitos = Counter()
    for caso in suite.findall("testcase"):
        ignorado = caso.find("skipped")
        if caso.find("error") is not None:
            totais["erros"] += 1
        elif caso.find("failure") is not None:
            totais["falhas"] += 1
        elif ignorado is None:
            totais["aprovados"] += 1
        elif ignorado.get("type") == "pytest.xfail":
            totais["xfail"] += 1
            codigo = re.search(r"\bDEF-\d+\b", ignorado.get("message", ""))
            if codigo:
                defeitos[codigo.group()] += 1
        else:
            totais["pulados"] += 1
    return suite.attrib, totais, defeitos


def gerar():
    linhas = ["## Relatório de regressão · RotaCerta", ""]
    repo = os.getenv("GITHUB_REPOSITORY")
    sha = os.getenv("GITHUB_SHA")
    if repo and sha:
        url = f"https://github.com/{repo}"
        run = os.environ["GITHUB_RUN_ID"]
        linhas += [
            (
                f"[Execução {run}]({url}/actions/runs/{run}) · "
                f"[Commit {sha[:7]}]({url}/commit/{sha}) · "
                f"[Catálogo]({url}/blob/{sha}/entrega/03_casos_de_teste.md)"
            ),
            "",
        ]
    linhas += [
        "| Suíte | Execuções | Aprovadas | XFAIL | Falhas inesperadas | Erros | Puladas | Tempo |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for nome, rotulo in [("smoke", "Smoke"), ("regressao", "Regressão completa")]:
        meta, contagem, defeitos = resultados(nome)
        linhas.append(
            f"| {rotulo} | {contagem.total()} | {contagem['aprovados']} | "
            f"{contagem['xfail']} | {contagem['falhas']} | {contagem['erros']} | "
            f"{contagem['pulados']} | {meta['time']} s |"
        )

    # A segunda execução já inclui os testes de smoke.
    log = (LOGS / "testes.log").read_text(encoding="utf-8")
    casos = set(re.findall(r"\| (CT-[\w-]+) \| call \|", log))
    linhas += [
        "",
        (
            f"Início da regressão em `{meta['timestamp']}`. "
            f"**{len(casos)} casos distintos** chegaram à fase de execução. "
            "O smoke já faz parte da regressão. Cada variação parametrizada conta como uma execução."
        ),
        "",
    ]
    if (LOGS / "cobertura.xml").exists():
        cobertura = ET.parse(LOGS / "cobertura.xml").getroot()
        cobertas = int(cobertura.attrib["lines-covered"])
        total = int(cobertura.attrib["lines-valid"])
        if total:
            percentual = f"{100 * cobertas / total:.2f}".replace(".", ",")
            linhas.append(
                f"**Cobertura de linhas de app** · {cobertas} de {total} ({percentual}%)."
            )
    else:
        linhas.append("Cobertura indisponível nesta execução.")

    severidades = Counter()
    tabela = []
    for codigo, quantidade in sorted(defeitos.items()):
        arquivo = Path(f"entrega/defeitos/{codigo}.md")
        texto = arquivo.read_text(encoding="utf-8") if arquivo.exists() else ""
        titulo = (
            texto.splitlines()[0].partition(" — ")[2] if texto else "Relatório ausente"
        )
        campo = re.search(r"\| Severidade \| ([^|]+)\|", texto)
        nivel = campo[1].strip() if campo else "Sem classificação"
        severidades[nivel] += 1
        link = (
            f"[{codigo}]({url}/blob/{sha}/{arquivo.as_posix()})"
            if repo and sha and texto
            else codigo
        )
        tabela.append(f"| {link} | {nivel} | {quantidade} | {titulo} |")

    linhas += [
        "",
        f"### {len(defeitos)} defeitos distintos reproduzidos",
        "",
        " · ".join(
            f"{nivel} ({severidades[nivel]})"
            for nivel in ["Crítica", "Alta", "Média", "Baixa", "Sem classificação"]
            if severidades[nivel]
        ),
        "",
        (
            "Cada XFAIL indica uma falha esperada. Várias execuções podem detectar o mesmo defeito. "
            "Falhas inesperadas exigem análise antes de serem contabilizadas como novos defeitos."
        ),
        "",
    ]
    if contagem["xfail"] != defeitos.total():
        linhas.append(
            f"XFAIL sem identificação de defeito — {contagem['xfail'] - defeitos.total()}."
        )
    if tabela:
        linhas += [
            "| Defeito | Severidade | XFAIL | Comportamento observado |",
            "|---|---|---:|---|",
            *tabela,
        ]
    return "\n".join(linhas) + "\n"


if __name__ == "__main__":
    (LOGS / "relatorio.md").write_text(gerar(), encoding="utf-8")
