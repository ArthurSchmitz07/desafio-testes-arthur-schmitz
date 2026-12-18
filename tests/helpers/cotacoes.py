"""Verificações comuns às cotações de RF01."""

from fastapi.testclient import TestClient
from httpx import Response

from tests.helpers.asserts import validar_erro
from tests.helpers.viagens import verificar_viagens

COTACOES = "/api/v1/cotacoes"


def validar_cotacao(resposta: Response, dados: dict) -> dict:
    """Confere o contrato da cotação aceita antes de comparar os valores."""
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["tipo_veiculo"] == dados["tipo_veiculo"]
    assert corpo["distancia_km"] == dados["distancia_km"]
    assert corpo["carga_perigosa"] is dados.get("carga_perigosa", False)
    assert corpo["pracas_pedagio"] == dados.get("pracas_pedagio", 0)
    return corpo


def cotar(
    client: TestClient, dados: dict, *, viagens: list[dict] | None = None
) -> dict:
    resposta = client.post(COTACOES, json=dados)
    verificar_viagens(client, viagens or [])
    return validar_cotacao(resposta, dados)


def verificar_rejeicao(client: TestClient, dados: dict, *campos: str) -> None:
    resposta = client.post(COTACOES, json=dados)
    validar_erro(resposta, 422, *campos)
    verificar_viagens(client, [])
