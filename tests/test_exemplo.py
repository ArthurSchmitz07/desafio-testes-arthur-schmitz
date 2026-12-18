"""Exemplos fornecidos, classificados conforme o catálogo de casos."""

import pytest

from tests.helpers.asserts import validar_erro, validar_valores
from tests.helpers.dados import dados_cotacao

pytestmark = [pytest.mark.smoke, pytest.mark.regressao]


@pytest.mark.caso("CT-H01")
@pytest.mark.contrato
@pytest.mark.positivo
def test_health(client):
    """CT-H01 · RF06."""
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


@pytest.mark.caso("CT-F03")
@pytest.mark.funcional
@pytest.mark.positivo
def test_cotacao_truck_sem_adicionais(client, cotacao_valida):
    """CT-F03 · RF01, RN04, RN06 e RN07."""
    dados = {
        **cotacao_valida,
        "tipo_veiculo": "TRUCK",
        "peso_carga_kg": 8000,
        "pracas_pedagio": 2,
    }
    r = client.post("/api/v1/cotacoes", json=dados)
    assert r.status_code == 200
    corpo = r.json()
    # RN06: 3,50 x 100 + 180,00 = 530,00 | RN07: 7,40 x 3 eixos x 2 praças = 44,40
    validar_valores(corpo, frete="530.00", pedagio="44.40", total="574.40")


@pytest.mark.caso("CT-L01")
@pytest.mark.funcional
@pytest.mark.contrato
@pytest.mark.negativo
def test_tipo_de_veiculo_inexistente(client):
    """CT-L01 · RF01 e RN04."""
    dados = dados_cotacao(tipo_veiculo="MOTO", distancia_km=10, peso_carga_kg=50)
    r = client.post("/api/v1/cotacoes", json=dados)
    validar_erro(r, 422, "tipo_veiculo")
