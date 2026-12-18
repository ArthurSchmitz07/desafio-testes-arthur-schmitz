"""Verificações de contrato independentes dos cálculos da aplicação."""

import logging
import re
from collections import Counter

from httpx import Response


class ListaDeErrosAusente(AssertionError):
    """O corpo JSON não contém a chave obrigatória 'erros'."""


class ValorMonetarioDivergente(AssertionError):
    """Valor bem formatado que difere da referência financeira."""


def validar_erro(resposta: Response, status: int, *campos: str) -> None:
    """Confere o formato de erro e, se informados, os campos sem exigir ordem."""
    assert resposta.status_code == status
    corpo = resposta.json()
    assert isinstance(corpo, dict)
    if "erros" not in corpo:
        raise ListaDeErrosAusente(
            f"HTTP {status}: esperava 'erros', recebi {list(corpo)}"
        )
    erros = corpo["erros"]
    assert isinstance(erros, list) and erros
    for erro in erros:
        assert isinstance(erro["campo"], str) and erro["campo"].strip()
        assert isinstance(erro["mensagem"], str) and erro["mensagem"].strip()
    if campos:
        assert Counter(erro["campo"] for erro in erros) == Counter(campos)


def validar_valores(corpo: dict, *, frete: str, pedagio: str, total: str) -> None:
    """Compara as strings monetárias com as referências calculadas na T3."""
    esperados = {"frete_minimo": frete, "pedagio": pedagio, "valor_total": total}
    divergencias = []
    for campo, esperado in esperados.items():
        obtido = corpo[campo]
        assert isinstance(obtido, str) and re.fullmatch(r"[0-9]+\.[0-9]{2}", obtido), (
            campo
        )
        logging.getLogger(__name__).info(
            "%s esperado=%s obtido=%s", campo, esperado, obtido
        )
        if obtido != esperado:
            divergencias.append(f"{campo}: esperado {esperado}, obtido {obtido}")
    if divergencias:
        raise ValorMonetarioDivergente(" | ".join(divergencias))
