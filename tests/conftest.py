import logging
import re
from collections.abc import Callable, Iterator
from datetime import UTC, datetime, time

import pytest
from fastapi.testclient import TestClient
from httpx import Response

from app import relogio, repositorio
from app.main import app
from tests.helpers.dados import DIA_BASE, dados_cotacao, dados_viagem
from tests.helpers.viagens import criar_viagem

log = logging.getLogger(__name__)


def _caso(item: pytest.Item) -> str:
    marcador = item.get_closest_marker("caso")
    return marcador.args[0] if marcador else item.name.split("[", 1)[0]


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    """Registra o resultado após o pytest interpretar as falhas esperadas."""
    relatorio = yield
    if relatorio.when == "call" or not relatorio.passed:
        resultado = relatorio.outcome.upper()
        if relatorio.failed and str(relatorio.longrepr).startswith("[XPASS(strict)]"):
            resultado = "XPASS(strict)"
        elif hasattr(relatorio, "wasxfail"):
            resultado = "XFAIL" if relatorio.skipped else "XPASS"
        if resultado.startswith("X"):
            motivo = getattr(relatorio, "wasxfail", relatorio.longrepr)
            defeito = re.search(r"DEF-\d+", str(motivo))
            if defeito:
                resultado += f" {defeito.group()}"
        nivel = logging.ERROR if relatorio.failed else logging.INFO
        log.log(nivel, "%s | %s | %s", _caso(item), relatorio.when, resultado)
    return relatorio


@pytest.fixture
def fixar_relogio(monkeypatch: pytest.MonkeyPatch) -> Callable[[datetime], None]:
    """Inicia em D ao meio-dia de Recife. Aceita outros instantes com fuso."""

    def fixar(instante: datetime) -> None:
        if instante.utcoffset() is None:
            raise ValueError("Informe um instante com fuso horário")
        utc = instante.astimezone(UTC)
        monkeypatch.setattr(relogio, "agora_utc", lambda: utc)

    fixar(datetime.combine(DIA_BASE, time(15), tzinfo=UTC))
    return fixar


@pytest.fixture
def client(
    request: pytest.FixtureRequest, fixar_relogio: Callable[[datetime], None]
) -> Iterator[TestClient]:
    """Isola o repositório e registra só método, rota e status HTTP."""
    caso = _caso(request.node)

    def registrar_resposta(resposta: Response) -> None:
        req = resposta.request
        rota = re.sub(r"/viagens/[^/]+", "/viagens/{id}", req.url.path)
        log.info("%s | %s %s | HTTP %d", caso, req.method, rota, resposta.status_code)

    repositorio.limpar()
    try:
        # Expor o HTTP 500 ao teste de contrato quando a API não tratar uma exceção.
        with TestClient(app, raise_server_exceptions=False) as cliente:
            cliente.event_hooks["response"].append(registrar_resposta)
            yield cliente
    finally:
        repositorio.limpar()


@pytest.fixture
def cotacao_valida() -> dict:
    return dados_cotacao()


@pytest.fixture
def viagem_valida() -> dict:
    return dados_viagem()


@pytest.fixture
def viagem_agendada(client: TestClient, viagem_valida: dict) -> dict:
    return criar_viagem(client, viagem_valida)
