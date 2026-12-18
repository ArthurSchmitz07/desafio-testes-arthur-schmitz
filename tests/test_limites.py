"""Limites da cotação (RF01) e da capacidade no agendamento (RF02)."""

import logging

import pytest

from tests.helpers.asserts import validar_erro, validar_valores
from tests.helpers.cotacoes import COTACOES, cotar, validar_cotacao, verificar_rejeicao
from tests.helpers.dados import dados_cotacao, dados_viagem
from tests.helpers.viagens import VIAGENS, verificar_viagens

pytestmark = pytest.mark.regressao

# RN04. Tipo, capacidade em kg e frete para 100 km sem adicionais.
VEICULOS = [
    ("VUC", 3000, "290.00"),
    ("TOCO", 6000, "400.00"),
    ("TRUCK", 14000, "530.00"),
    ("CARRETA", 33000, "750.00"),
    ("BITREM", 45000, "960.00"),
]


class PesoMaximoRecusado(AssertionError):
    """A API recusou especificamente o campo de peso na capacidade máxima."""


@pytest.mark.caso("CT-L02")
@pytest.mark.funcional
@pytest.mark.negativo
@pytest.mark.limite
@pytest.mark.parametrize("peso", [-1, 0])
def test_rejeita_peso_nao_positivo(client, peso):
    verificar_rejeicao(client, dados_cotacao(peso_carga_kg=peso), "peso_carga_kg")


@pytest.mark.caso("CT-L03")
@pytest.mark.funcional
@pytest.mark.positivo
@pytest.mark.limite
def test_aceita_um_quilo(client):
    corpo = cotar(client, dados_cotacao(peso_carga_kg=1))
    validar_valores(corpo, frete="290.00", pedagio="0.00", total="290.00")


@pytest.mark.caso("CT-L04")
@pytest.mark.funcional
@pytest.mark.positivo
@pytest.mark.limite
@pytest.mark.parametrize("tipo,maximo,frete", VEICULOS)
@pytest.mark.parametrize(
    "margem",
    [
        pytest.param(1, id="abaixo"),
        pytest.param(
            0,
            id="no-maximo",
            marks=pytest.mark.xfail(
                reason="DEF-06: o peso igual à capacidade é rejeitado",
                raises=PesoMaximoRecusado,
            ),
        ),
    ],
)
def test_aceita_peso_ate_capacidade(client, tipo, maximo, frete, margem):
    dados = dados_cotacao(tipo_veiculo=tipo, peso_carga_kg=maximo - margem)
    logging.getLogger(__name__).info("CT-L04 | %s | peso=%d kg", tipo, maximo - margem)
    resposta = client.post(COTACOES, json=dados)
    verificar_viagens(client, [])
    if margem == 0 and resposta.status_code == 422:
        validar_erro(resposta, 422, "peso_carga_kg")
        raise PesoMaximoRecusado(
            f"{tipo}: {maximo} kg deveria retornar 200, recebeu 422"
        )
    corpo = validar_cotacao(resposta, dados)
    validar_valores(corpo, frete=frete, pedagio="0.00", total=frete)


@pytest.mark.caso("CT-L05")
@pytest.mark.funcional
@pytest.mark.negativo
@pytest.mark.limite
@pytest.mark.parametrize("tipo,maximo", [(tipo, peso) for tipo, peso, _ in VEICULOS])
def test_rejeita_peso_acima_da_capacidade(client, tipo, maximo):
    dados = dados_cotacao(tipo_veiculo=tipo, peso_carga_kg=maximo + 1)
    verificar_rejeicao(client, dados, "peso_carga_kg")


@pytest.mark.caso("CT-L06")
@pytest.mark.funcional
@pytest.mark.positivo
@pytest.mark.limite
@pytest.mark.parametrize("km,frete", [(1, "82.10"), (3000, "5742.00")])
def test_aceita_extremos_da_distancia(client, km, frete):
    corpo = cotar(client, dados_cotacao(distancia_km=km))
    validar_valores(corpo, frete=frete, pedagio="0.00", total=frete)


@pytest.mark.funcional
@pytest.mark.negativo
@pytest.mark.parametrize(
    "km",
    [
        pytest.param(0.9, marks=[pytest.mark.caso("CT-L07"), pytest.mark.limite]),
        pytest.param(3000.1, marks=[pytest.mark.caso("CT-L07"), pytest.mark.limite]),
        pytest.param(12.34, marks=pytest.mark.caso("CT-L08")),
    ],
)
def test_rejeita_distancia_invalida(client, km):
    """RN05. Fora do intervalo ou com precisão maior que uma casa."""
    verificar_rejeicao(client, dados_cotacao(distancia_km=km), "distancia_km")


@pytest.mark.caso("CT-L09")
@pytest.mark.funcional
@pytest.mark.positivo
@pytest.mark.limite
@pytest.mark.parametrize(
    "pracas,pedagio,total", [(0, "0.00", "290.00"), (50, "740.00", "1030.00")]
)
def test_aceita_extremos_de_pracas(client, pracas, pedagio, total):
    corpo = cotar(client, dados_cotacao(pracas_pedagio=pracas))
    validar_valores(corpo, frete="290.00", pedagio=pedagio, total=total)


@pytest.mark.caso("CT-L10")
@pytest.mark.funcional
@pytest.mark.negativo
@pytest.mark.limite
@pytest.mark.parametrize("pracas", [-1, 51])
def test_rejeita_quantidade_de_pracas(client, pracas):
    verificar_rejeicao(client, dados_cotacao(pracas_pedagio=pracas), "pracas_pedagio")


@pytest.mark.caso("CT-L11")
@pytest.mark.contrato
@pytest.mark.negativo
@pytest.mark.parametrize("campo", ["tipo_veiculo", "peso_carga_kg", "distancia_km"])
def test_rejeita_campo_obrigatorio_ausente(client, cotacao_valida, campo):
    del cotacao_valida[campo]
    verificar_rejeicao(client, cotacao_valida, campo)


@pytest.mark.caso("CT-L12")
@pytest.mark.contrato
@pytest.mark.negativo
@pytest.mark.parametrize("peso", [[], 1.5], ids=["lista", "fracionario"])
def test_rejeita_tipo_incompativel_de_peso(client, peso):
    verificar_rejeicao(client, dados_cotacao(peso_carga_kg=peso), "peso_carga_kg")


@pytest.mark.caso("CT-L13")
@pytest.mark.funcional
@pytest.mark.contrato
@pytest.mark.negativo
def test_retorna_um_erro_por_campo_invalido(client):
    dados = dados_cotacao(peso_carga_kg=0, distancia_km=0, pracas_pedagio=51)
    verificar_rejeicao(client, dados, "peso_carga_kg", "distancia_km", "pracas_pedagio")


@pytest.mark.caso("CT-A14")
@pytest.mark.funcional
@pytest.mark.negativo
@pytest.mark.limite
def test_impede_agendamento_acima_da_capacidade(client):
    resposta = client.post(VIAGENS, json=dados_viagem(peso_carga_kg=3001))
    validar_erro(resposta, 422, "peso_carga_kg")
    verificar_viagens(client, [])
