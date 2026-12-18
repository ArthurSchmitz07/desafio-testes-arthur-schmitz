"""RF05 e RN09 · CT-S02 está na suíte de smoke."""

import pytest

from tests.helpers.asserts import ListaDeErrosAusente, validar_erro
from tests.helpers.viagens import (
    alterar_status,
    consultar_viagem,
    preparar_viagem,
    verificar_viagens,
)

pytestmark = pytest.mark.regressao


class CancelamentoIndevido(AssertionError):
    """Cancelamento persistido durante o trânsito."""


class ErroInterno(AssertionError):
    """Status desconhecido gerou HTTP 500."""


@pytest.mark.funcional
@pytest.mark.parametrize(
    "origem,destino,http",
    [
        pytest.param(
            "AGENDADA",
            "AGENDADA",
            409,
            marks=[pytest.mark.caso("CT-S01"), pytest.mark.negativo],
            id="S01",
        ),
        pytest.param(
            "AGENDADA",
            "CANCELADA",
            200,
            marks=[pytest.mark.caso("CT-S03"), pytest.mark.positivo],
            id="S03",
        ),
        pytest.param(
            "AGENDADA",
            "ENTREGUE",
            409,
            marks=[pytest.mark.caso("CT-S04"), pytest.mark.negativo],
            id="S04",
        ),
        pytest.param(
            "EM_TRANSITO",
            "AGENDADA",
            409,
            marks=[pytest.mark.caso("CT-S05"), pytest.mark.negativo],
            id="S05",
        ),
        pytest.param(
            "EM_TRANSITO",
            "EM_TRANSITO",
            409,
            marks=[pytest.mark.caso("CT-S06"), pytest.mark.negativo],
            id="S06",
        ),
        pytest.param(
            "EM_TRANSITO",
            "CANCELADA",
            409,
            marks=[
                pytest.mark.caso("CT-S07"),
                pytest.mark.negativo,
                pytest.mark.xfail(
                    reason="DEF-14: permite cancelar em trânsito",
                    raises=CancelamentoIndevido,
                ),
            ],
            id="S07",
        ),
        pytest.param(
            "EM_TRANSITO",
            "ENTREGUE",
            200,
            marks=[pytest.mark.caso("CT-S08"), pytest.mark.positivo],
            id="S08",
        ),
        pytest.param(
            "CANCELADA",
            "AGENDADA",
            409,
            marks=[pytest.mark.caso("CT-S09"), pytest.mark.negativo],
            id="S09",
        ),
        pytest.param(
            "CANCELADA",
            "EM_TRANSITO",
            409,
            marks=[pytest.mark.caso("CT-S10"), pytest.mark.negativo],
            id="S10",
        ),
        pytest.param(
            "CANCELADA",
            "CANCELADA",
            409,
            marks=[pytest.mark.caso("CT-S11"), pytest.mark.negativo],
            id="S11",
        ),
        pytest.param(
            "CANCELADA",
            "ENTREGUE",
            409,
            marks=[pytest.mark.caso("CT-S12"), pytest.mark.negativo],
            id="S12",
        ),
        pytest.param(
            "ENTREGUE",
            "AGENDADA",
            409,
            marks=[pytest.mark.caso("CT-S13"), pytest.mark.negativo],
            id="S13",
        ),
        pytest.param(
            "ENTREGUE",
            "EM_TRANSITO",
            409,
            marks=[pytest.mark.caso("CT-S14"), pytest.mark.negativo],
            id="S14",
        ),
        pytest.param(
            "ENTREGUE",
            "CANCELADA",
            409,
            marks=[pytest.mark.caso("CT-S15"), pytest.mark.negativo],
            id="S15",
        ),
        pytest.param(
            "ENTREGUE",
            "ENTREGUE",
            409,
            marks=[pytest.mark.caso("CT-S16"), pytest.mark.negativo],
            id="S16",
        ),
    ],
)
def test_transicao(client, viagem_valida, origem, destino, http):
    antes = preparar_viagem(client, viagem_valida, origem)
    resposta = alterar_status(client, antes["id"], destino)
    depois = consultar_viagem(client, antes["id"])
    atualizada = {**antes, "status": destino}
    if http == 200:
        assert resposta.status_code == 200
        assert resposta.json() == depois == atualizada
    else:
        if (
            resposta.status_code == 200
            and destino == "CANCELADA"
            and origem == "EM_TRANSITO"
        ):
            assert resposta.json() == depois == atualizada
            raise CancelamentoIndevido(
                "Esperado 409, obtido 200 e CANCELADA persistida"
            )
        assert depois == antes
        validar_erro(resposta, 409)


@pytest.mark.caso("CT-S17")
@pytest.mark.contrato
@pytest.mark.negativo
@pytest.mark.xfail(reason="DEF-15: status desconhecido gera 500", raises=ErroInterno)
def test_status_desconhecido(client, viagem_agendada):
    viagem_id = viagem_agendada["id"]
    resposta = alterar_status(client, viagem_id, "FINALIZADA")
    assert consultar_viagem(client, viagem_id) == viagem_agendada
    if resposta.status_code == 500:
        raise ErroInterno("Esperado 422, obtido 500")
    validar_erro(resposta, 422, "status")


@pytest.mark.caso("CT-S18")
@pytest.mark.funcional
@pytest.mark.contrato
@pytest.mark.negativo
@pytest.mark.xfail(
    reason="DEF-01: 404 sem lista de erros no PATCH", raises=ListaDeErrosAusente
)
def test_altera_viagem_inexistente(client):
    resposta = alterar_status(client, 999, "ENTREGUE")
    verificar_viagens(client, [])
    validar_erro(resposta, 404)
