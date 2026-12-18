"""RF02 · Documentos, trajeto, campos obrigatórios e MOPP."""

import pytest

from tests.helpers.asserts import ValorMonetarioDivergente
from tests.helpers.dados import dados_viagem
from tests.helpers.viagens import (
    EntradaValidaRecusada,
    GravacaoIndevida,
    conferir_agendamento,
    conferir_rejeicao,
)

pytestmark = pytest.mark.regressao
minuscula = pytest.mark.xfail(
    reason="DEF-07: placa em minúsculas rejeitada", raises=EntradaValidaRecusada
)


@pytest.mark.funcional
@pytest.mark.positivo
@pytest.mark.parametrize(
    "campo,valor",
    [
        pytest.param("placa", "ABC-1234", marks=pytest.mark.caso("CT-A01"), id="hifen"),
        pytest.param(
            "placa",
            " abc-1234 ",
            marks=[pytest.mark.caso("CT-A01"), minuscula],
            id="antiga-minuscula",
        ),
        pytest.param(
            "motorista_cpf",
            "386.520.147-44",
            marks=pytest.mark.caso("CT-A01"),
            id="cpf-mascarado",
        ),
        pytest.param(
            "placa", "QWE4R56", marks=pytest.mark.caso("CT-A02"), id="mercosul"
        ),
        pytest.param(
            "placa",
            "qwe4r56",
            marks=[pytest.mark.caso("CT-A02"), minuscula],
            id="mercosul-minuscula",
        ),
        pytest.param(
            "motorista_cpf",
            "41023781204",
            marks=[
                pytest.mark.caso("CT-A04"),
                pytest.mark.xfail(
                    reason="DEF-08: CPF válido com verificador zero rejeitado",
                    raises=EntradaValidaRecusada,
                ),
            ],
            id="cpf-zero",
        ),
        pytest.param(
            "motorista_nome",
            " L ",
            marks=[pytest.mark.caso("CT-A08"), pytest.mark.limite],
            id="nome-minimo",
        ),
        pytest.param(
            "motorista_nome",
            " " + "A" * 100 + " ",
            marks=[pytest.mark.caso("CT-A08"), pytest.mark.limite],
            id="nome-maximo",
        ),
    ],
)
def test_agenda_dados_validos(client, campo, valor):
    conferir_agendamento(client, dados_viagem(**{campo: valor}), campo=campo)


@pytest.mark.funcional
@pytest.mark.negativo
@pytest.mark.parametrize(
    "campo,valor",
    [
        pytest.param(
            "placa", "AB12345", marks=[pytest.mark.caso("CT-A03")], id="A03-1"
        ),
        pytest.param("placa", "ABC1D2", marks=[pytest.mark.caso("CT-A03")], id="A03-2"),
        pytest.param("placa", "", marks=[pytest.mark.caso("CT-A03")], id="A03-3"),
        pytest.param(
            "motorista_cpf",
            "38652014754",
            marks=[pytest.mark.caso("CT-A05")],
            id="A05-1",
        ),
        pytest.param(
            "motorista_cpf",
            "38652014745",
            marks=[pytest.mark.caso("CT-A05")],
            id="A05-2",
        ),
        pytest.param(
            "motorista_cpf",
            "3865201474",
            marks=[pytest.mark.caso("CT-A07"), pytest.mark.limite],
            id="A07-1",
        ),
        pytest.param(
            "motorista_cpf",
            "386520147440",
            marks=[pytest.mark.caso("CT-A07"), pytest.mark.limite],
            id="A07-2",
        ),
        pytest.param(
            "motorista_nome",
            "",
            marks=[pytest.mark.caso("CT-A09"), pytest.mark.limite],
            id="A09-1",
        ),
        pytest.param(
            "motorista_nome",
            "   ",
            marks=[pytest.mark.caso("CT-A09"), pytest.mark.limite],
            id="A09-2",
        ),
        pytest.param(
            "motorista_nome",
            "A" * 101,
            marks=[pytest.mark.caso("CT-A09"), pytest.mark.limite],
            id="A09-3",
        ),
        pytest.param("origem", "", marks=[pytest.mark.caso("CT-A10")], id="A10-1"),
        pytest.param("destino", "", marks=[pytest.mark.caso("CT-A11")], id="A11-1"),
        pytest.param(
            "destino", "Recife", marks=[pytest.mark.caso("CT-A12")], id="A12-1"
        ),
        pytest.param(
            "destino", "RECIFE", marks=[pytest.mark.caso("CT-A12")], id="A12-2"
        ),
    ],
)
def test_rejeita_dados_invalidos(client, campo, valor):
    conferir_rejeicao(client, dados_viagem(**{campo: valor}), campo)


@pytest.mark.caso("CT-A06")
@pytest.mark.funcional
@pytest.mark.negativo
@pytest.mark.xfail(
    reason="DEF-09: CPF com dígitos iguais aceito", raises=GravacaoIndevida
)
@pytest.mark.parametrize("cpf", ["11111111111", "00000000000"], ids=["uns", "zeros"])
def test_rejeita_cpf_repetido(client, cpf):
    conferir_rejeicao(client, dados_viagem(motorista_cpf=cpf), "motorista_cpf")


@pytest.mark.caso("CT-A13")
@pytest.mark.contrato
@pytest.mark.negativo
@pytest.mark.parametrize(
    "campo",
    ["placa", "motorista_nome", "motorista_cpf", "origem", "destino", "data_partida"],
)
def test_exige_campos_de_agendamento(client, viagem_valida, campo):
    del viagem_valida[campo]
    conferir_rejeicao(client, viagem_valida, campo)


@pytest.mark.funcional
@pytest.mark.positivo
@pytest.mark.parametrize(
    "perigosa,mopp,total",
    [
        pytest.param(False, True, "290.00", marks=pytest.mark.caso("CT-M01")),
        pytest.param(False, False, "290.00", marks=pytest.mark.caso("CT-M02")),
        pytest.param(
            True,
            True,
            "332.00",
            marks=[
                pytest.mark.caso("CT-M04"),
                pytest.mark.xfail(
                    reason="DEF-05: adicional sobre a parcela fixa",
                    raises=ValorMonetarioDivergente,
                ),
            ],
            id="perigosa",
        ),
    ],
)
def test_agenda_com_mopp_informado(client, perigosa, mopp, total):
    dados = dados_viagem(carga_perigosa=perigosa, motorista_mopp=mopp)
    conferir_agendamento(client, dados, frete=total)


@pytest.mark.caso("CT-M06")
@pytest.mark.funcional
@pytest.mark.negativo
@pytest.mark.xfail(
    reason="DEF-10: carga perigosa aceita sem MOPP", raises=GravacaoIndevida
)
def test_exige_mopp_em_carga_perigosa(client):
    conferir_rejeicao(client, dados_viagem(carga_perigosa=True), "motorista_mopp")
