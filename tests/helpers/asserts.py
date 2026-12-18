"""Verificações de contrato independentes dos cálculos da aplicação."""

import logging
from collections import Counter

from httpx import Response


class ListaDeErrosAusente(AssertionError):
    """O corpo JSON não contém a chave obrigatória 'erros'."""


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
    for campo, esperado in esperados.items():
        obtido = corpo[campo]
        logging.getLogger(__name__).info(
            "%s esperado=%s obtido=%s", campo, esperado, obtido
        )
        assert obtido == esperado, f"{campo}: esperado {esperado}, obtido {obtido!r}"
