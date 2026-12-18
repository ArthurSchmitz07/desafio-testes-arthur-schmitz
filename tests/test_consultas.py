"""Consultas individuais de viagem."""

import pytest

from tests.helpers.asserts import ListaDeErrosAusente, validar_erro
from tests.helpers.viagens import VIAGENS, verificar_viagens


@pytest.mark.caso("CT-G02")
@pytest.mark.regressao
@pytest.mark.funcional
@pytest.mark.contrato
@pytest.mark.negativo
@pytest.mark.xfail(
    reason="DEF-01: consulta de viagem inexistente não retorna a lista de erros",
    raises=ListaDeErrosAusente,
)
def test_consulta_inexistente_retorna_erro_padrao(client):
    """RF03 e seção 2. A consulta deve retornar 404 sem criar registros."""
    resposta = client.get(f"{VIAGENS}/999")

    verificar_viagens(client, [])
    validar_erro(resposta, 404)
