"""RF04 · A massa X separa ordem de inclusão e ordem de partida."""

import pytest

from tests.helpers.asserts import validar_erro
from tests.helpers.dados import dados_viagem
from tests.helpers.viagens import VIAGENS, preparar_viagem, verificar_viagens

pytestmark = pytest.mark.regressao


@pytest.fixture
def viagens_x(client):
    return {
        "A": preparar_viagem(
            client, dados_viagem(data_partida="2026-12-21"), "AGENDADA"
        ),
        "B": preparar_viagem(client, dados_viagem(), "CANCELADA"),
        "C": preparar_viagem(
            client,
            dados_viagem(
                placa="DEF5678", motorista_nome="Nilo Reis", motorista_cpf="41023780143"
            ),
            "AGENDADA",
        ),
        "E": preparar_viagem(
            client, dados_viagem(data_partida="2026-12-20"), "EM_TRANSITO"
        ),
    }


class TotalPaginasIncorreto(AssertionError):
    """A página parcial foi ignorada."""


class PlacaNaoEncontrada(AssertionError):
    """O filtro de placa não encontrou as três viagens."""


parcial = pytest.mark.xfail(
    reason="DEF-16: ignora página parcial", raises=TotalPaginasIncorreto
)


@pytest.mark.funcional
@pytest.mark.positivo
@pytest.mark.parametrize(
    "params,ordem,total,paginas",
    [
        pytest.param(
            {}, "BCEA", 4, 1, marks=[pytest.mark.caso("CT-P02"), parcial], id="P02"
        ),
        pytest.param(
            {"pagina": 1, "tamanho": 3},
            "BCE",
            4,
            2,
            marks=[pytest.mark.caso("CT-P03"), pytest.mark.limite, parcial],
            id="P03",
        ),
        pytest.param(
            {"pagina": 2, "tamanho": 3},
            "A",
            4,
            2,
            marks=[pytest.mark.caso("CT-P04"), pytest.mark.limite, parcial],
            id="P04",
        ),
        pytest.param(
            {"placa": " abc-1234 ", "tamanho": 3},
            "BEA",
            3,
            1,
            marks=[
                pytest.mark.caso("CT-P05"),
                pytest.mark.xfail(
                    reason="DEF-17: filtro não normaliza placa",
                    raises=PlacaNaoEncontrada,
                ),
            ],
            id="P05",
        ),
        pytest.param(
            {"status": "AGENDADA"},
            "CA",
            2,
            1,
            marks=[pytest.mark.caso("CT-P06"), parcial],
            id="P06",
        ),
        pytest.param(
            {"placa": "ABC1234", "status": "AGENDADA"},
            "A",
            1,
            1,
            marks=[pytest.mark.caso("CT-P07"), parcial],
            id="P07",
        ),
        pytest.param(
            {"pagina": 2, "tamanho": 2},
            "EA",
            4,
            2,
            marks=[pytest.mark.caso("CT-P08"), pytest.mark.limite],
            id="P08-2",
        ),
        pytest.param(
            {"pagina": 1, "tamanho": 50},
            "BCEA",
            4,
            1,
            marks=[pytest.mark.caso("CT-P08"), pytest.mark.limite, parcial],
            id="P08-50",
        ),
        pytest.param(
            {"pagina": 1, "tamanho": 1},
            "B",
            4,
            4,
            marks=[pytest.mark.caso("CT-P12"), pytest.mark.limite],
            id="P12",
        ),
        pytest.param(
            {"placa": "DEF5678", "status": "ENTREGUE"},
            "",
            0,
            0,
            marks=[pytest.mark.caso("CT-P13")],
            id="P13",
        ),
    ],
)
def test_listagem(client, viagens_x, params, ordem, total, paginas):
    resposta = client.get(VIAGENS, params=params)
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["pagina"] == params.get("pagina", 1)
    assert corpo["tamanho"] == params.get("tamanho", 10)
    esperadas = [viagens_x[letra] for letra in ordem]
    if params.get("placa") == " abc-1234 " and corpo["itens"] == []:
        controle = client.get(VIAGENS, params={"placa": "ABC1234", "tamanho": 3})
        assert controle.status_code == 200
        assert controle.json()["itens"] == esperadas
        assert corpo["total_itens"] == corpo["total_paginas"] == 0
        raise PlacaNaoEncontrada("Esperadas 3 viagens, obtidas 0 com placa formatada")
    assert corpo["itens"] == esperadas
    assert corpo["total_itens"] == total
    obtido = corpo["total_paginas"]
    if obtido == paginas - 1:
        raise TotalPaginasIncorreto(f"Esperado {paginas}, obtido {obtido}")
    assert obtido == paginas


@pytest.mark.contrato
@pytest.mark.negativo
@pytest.mark.parametrize(
    "campo,valor",
    [
        pytest.param(
            "pagina", 0, marks=[pytest.mark.caso("CT-P09"), pytest.mark.limite]
        ),
        pytest.param(
            "pagina", -1, marks=[pytest.mark.caso("CT-P09"), pytest.mark.limite]
        ),
        pytest.param(
            "tamanho", 0, marks=[pytest.mark.caso("CT-P10"), pytest.mark.limite]
        ),
        pytest.param(
            "tamanho", 51, marks=[pytest.mark.caso("CT-P10"), pytest.mark.limite]
        ),
        pytest.param("status", "FINALIZADA", marks=[pytest.mark.caso("CT-P11")]),
    ],
)
def test_parametro_invalido(client, viagens_x, campo, valor):
    resposta = client.get(VIAGENS, params={campo: valor})
    validar_erro(resposta, 422, campo)
    verificar_viagens(client, [viagens_x[k] for k in "BCEA"])
