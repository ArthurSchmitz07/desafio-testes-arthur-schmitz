"""RN10 · Disponibilidade por CPF e data após a validação dos campos."""

import pytest

from tests.helpers.asserts import validar_erro
from tests.helpers.dados import dados_viagem
from tests.helpers.viagens import (
    VIAGENS,
    GravacaoIndevida,
    conferir_agendamento,
    conferir_rejeicao,
    preparar_viagem,
    verificar_viagens,
)

pytestmark = [pytest.mark.regressao, pytest.mark.funcional]


@pytest.fixture
def segunda_viagem():
    return dados_viagem(placa="DEF5678", motorista_cpf="386.520.147-44")


@pytest.mark.caso("CT-C02")
@pytest.mark.negativo
@pytest.mark.xfail(
    reason="DEF-13: motorista em trânsito recebe nova reserva", raises=GravacaoIndevida
)
def test_bloqueia_motorista_em_transito(client, viagem_valida, segunda_viagem):
    primeira = preparar_viagem(client, viagem_valida, "EM_TRANSITO")
    conferir_rejeicao(
        client, segunda_viagem, "motorista_cpf", existentes=[primeira], status=409
    )


@pytest.mark.positivo
@pytest.mark.parametrize(
    "estado,alteracoes",
    [
        pytest.param("ENTREGUE", {}, marks=pytest.mark.caso("CT-C03"), id="entregue"),
        pytest.param("CANCELADA", {}, marks=pytest.mark.caso("CT-C04"), id="cancelada"),
        pytest.param(
            "AGENDADA",
            {"motorista_cpf": "41023780143", "motorista_nome": "Nilo Reis"},
            marks=pytest.mark.caso("CT-C05"),
            id="outro-motorista",
        ),
        pytest.param(
            "AGENDADA",
            {"data_partida": "2026-12-20"},
            marks=pytest.mark.caso("CT-C06"),
            id="outra-data",
        ),
    ],
)
def test_agenda_sem_conflito(client, viagem_valida, segunda_viagem, estado, alteracoes):
    primeira = preparar_viagem(client, viagem_valida, estado)
    segunda = conferir_agendamento(client, {**segunda_viagem, **alteracoes})
    assert segunda["id"] == primeira["id"] + 1
    verificar_viagens(client, [primeira, segunda])


class ConflitoPrematuro(AssertionError):
    """A API verificou disponibilidade antes de exigir MOPP."""


@pytest.mark.negativo
@pytest.mark.parametrize(
    "alteracoes,campo",
    [
        pytest.param(
            {"placa": "123"}, "placa", marks=pytest.mark.caso("CT-C07"), id="placa"
        ),
        pytest.param(
            {"carga_perigosa": True},
            "motorista_mopp",
            marks=[
                pytest.mark.caso("CT-C08"),
                pytest.mark.xfail(
                    reason="DEF-10: omissão de MOPP permite chegar ao conflito",
                    raises=ConflitoPrematuro,
                ),
            ],
            id="mopp",
        ),
    ],
)
def test_valida_antes_do_conflito(
    client, viagem_agendada, segunda_viagem, alteracoes, campo
):
    resposta = client.post(VIAGENS, json={**segunda_viagem, **alteracoes})
    verificar_viagens(client, [viagem_agendada])
    if resposta.status_code == 409:
        validar_erro(resposta, 409, "motorista_cpf")
        raise ConflitoPrematuro(f"Esperado 422 em {campo}, obtido 409 por CPF")
    validar_erro(resposta, 422, campo)
