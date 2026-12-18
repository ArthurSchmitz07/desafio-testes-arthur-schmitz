"""RN08 · Janela inclusiva no calendário de Recife."""

from datetime import datetime

import pytest

from tests.helpers.dados import dados_viagem
from tests.helpers.viagens import (
    EntradaValidaRecusada,
    conferir_agendamento,
    conferir_rejeicao,
)

pytestmark = pytest.mark.regressao


@pytest.mark.funcional
@pytest.mark.limite
@pytest.mark.positivo
@pytest.mark.parametrize(
    "data",
    [
        pytest.param("2026-12-18", marks=pytest.mark.caso("CT-D01")),
        pytest.param(
            "2027-03-18",
            marks=[
                pytest.mark.caso("CT-D02"),
                pytest.mark.xfail(
                    reason="DEF-11: rejeita D+90", raises=EntradaValidaRecusada
                ),
            ],
        ),
    ],
)
def test_partida_no_limite(client, data):
    conferir_agendamento(client, dados_viagem(data_partida=data), campo="data_partida")


@pytest.mark.negativo
@pytest.mark.parametrize(
    "data",
    [
        pytest.param(
            "2026-12-17",
            marks=[
                pytest.mark.caso("CT-D03"),
                pytest.mark.funcional,
                pytest.mark.limite,
            ],
        ),
        pytest.param(
            "2027-03-19",
            marks=[
                pytest.mark.caso("CT-D04"),
                pytest.mark.funcional,
                pytest.mark.limite,
            ],
        ),
        pytest.param(
            "2027-02-29", marks=[pytest.mark.caso("CT-D06"), pytest.mark.contrato]
        ),
        pytest.param(
            "19/12/2026", marks=[pytest.mark.caso("CT-D06"), pytest.mark.contrato]
        ),
    ],
)
def test_rejeita_partida_invalida(client, data):
    conferir_rejeicao(client, dados_viagem(data_partida=data), "data_partida")


@pytest.mark.caso("CT-D05")
@pytest.mark.funcional
@pytest.mark.limite
@pytest.mark.parametrize(
    "hora,permitida",
    [
        pytest.param(
            "02:59:59",
            True,
            marks=[
                pytest.mark.positivo,
                pytest.mark.xfail(
                    reason="DEF-12: virada de data antecipada",
                    raises=EntradaValidaRecusada,
                ),
            ],
            id="antes",
        ),
        pytest.param("03:00:00", False, marks=pytest.mark.negativo, id="meia-noite"),
    ],
)
def test_meia_noite_recife(client, fixar_relogio, hora, permitida):
    fixar_relogio(datetime.fromisoformat(f"2026-12-19T{hora}Z"))
    dados = dados_viagem(data_partida="2026-12-18")
    if permitida:
        conferir_agendamento(client, dados, campo="data_partida")
    else:
        conferir_rejeicao(client, dados, "data_partida")
