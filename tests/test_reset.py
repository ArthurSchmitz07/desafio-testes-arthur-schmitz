"""RF06 · CT-H02 cobre a base preenchida no smoke."""

import pytest

from tests.helpers.viagens import verificar_viagens


@pytest.mark.caso("CT-H03")
@pytest.mark.regressao
@pytest.mark.funcional
@pytest.mark.contrato
@pytest.mark.positivo
def test_reset_base_vazia(client):
    verificar_viagens(client, [])
    resposta = client.post("/api/v1/_teste/reset")
    assert resposta.status_code == 204
    assert resposta.content == b""
    verificar_viagens(client, [])
