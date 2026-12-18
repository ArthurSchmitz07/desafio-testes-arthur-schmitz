"""Dez cenários essenciais da RotaCerta, incluindo os três exemplos da banca."""

import pytest

from tests.helpers.asserts import validar_erro, validar_valores
from tests.helpers.dados import dados_cotacao
from tests.helpers.viagens import (
    VIAGENS,
    alterar_status,
    consultar_viagem,
    verificar_viagens,
)

pytestmark = [pytest.mark.smoke, pytest.mark.regressao]


@pytest.mark.caso("CT-H01")
@pytest.mark.contrato
@pytest.mark.positivo
def test_health(client):
    """CT-H01 · RF06."""
    r = client.get("/health")
    assert r.status_code == 200
    corpo = r.json()
    assert corpo["status"] == "ok"
    assert isinstance(corpo["versao"], str) and corpo["versao"].strip()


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
    assert corpo["tipo_veiculo"] == "TRUCK"
    assert corpo["distancia_km"] == 100
    assert corpo["carga_perigosa"] is False
    assert corpo["pracas_pedagio"] == 2
    # RN06: 3,50 x 100 + 180,00 = 530,00 | RN07: 7,40 x 3 eixos x 2 praças = 44,40
    validar_valores(corpo, frete="530.00", pedagio="44.40", total="574.40")
    verificar_viagens(client, [])


@pytest.mark.caso("CT-L01")
@pytest.mark.funcional
@pytest.mark.contrato
@pytest.mark.negativo
def test_tipo_de_veiculo_inexistente(client):
    """CT-L01 · RF01 e RN04."""
    dados = dados_cotacao(tipo_veiculo="MOTO", distancia_km=10, peso_carga_kg=50)
    r = client.post("/api/v1/cotacoes", json=dados)
    validar_erro(r, 422, "tipo_veiculo")
    verificar_viagens(client, [])


@pytest.mark.caso("CT-M03")
@pytest.mark.funcional
@pytest.mark.positivo
def test_agenda_carga_comum_sem_informar_mopp(client, viagem_valida):
    """RF02, RN11. Carga comum dispensa a informação de MOPP."""
    entrada = {**viagem_valida, "carga_perigosa": False}
    resposta = client.post(VIAGENS, json=entrada)

    assert resposta.status_code == 201
    criada = resposta.json()
    assert type(criada["id"]) is int
    assert criada["status"] == "AGENDADA"
    assert criada["criada_em"]
    for campo, valor in entrada.items():
        assert criada[campo] == valor
    validar_valores(criada, frete="290.00", pedagio="0.00", total="290.00")
    assert consultar_viagem(client, criada["id"]) == criada
    verificar_viagens(client, [criada])


@pytest.mark.caso("CT-M05")
@pytest.mark.funcional
@pytest.mark.negativo
def test_rejeita_carga_perigosa_com_mopp_falso(client, viagem_valida):
    """RF02, RN11. O motorista informou explicitamente que não tem MOPP."""
    entrada = {**viagem_valida, "carga_perigosa": True, "motorista_mopp": False}
    resposta = client.post(VIAGENS, json=entrada)

    validar_erro(resposta, 422, "motorista_mopp")
    verificar_viagens(client, [])


@pytest.mark.caso("CT-C01")
@pytest.mark.funcional
@pytest.mark.negativo
def test_bloqueia_segunda_reserva_do_mesmo_cpf(client, viagem_agendada, viagem_valida):
    """RN02, RN10. Outra placa e a máscara do CPF não liberam o motorista."""
    segunda = {**viagem_valida, "placa": "DEF5678", "motorista_cpf": "386.520.147-44"}
    resposta = client.post(VIAGENS, json=segunda)

    validar_erro(resposta, 409)
    verificar_viagens(client, [viagem_agendada])


@pytest.mark.caso("CT-G01")
@pytest.mark.funcional
@pytest.mark.positivo
def test_consulta_viagem_por_id(client, viagem_agendada, viagem_valida):
    """RF03. A leitura preserva os dados recebidos e os gerados pela API."""
    obtida = consultar_viagem(client, viagem_agendada["id"])

    assert obtida == viagem_agendada
    for campo, valor in viagem_valida.items():
        assert obtida[campo] == valor
    assert obtida["criada_em"]
    validar_valores(obtida, frete="290.00", pedagio="0.00", total="290.00")


@pytest.mark.caso("CT-S02")
@pytest.mark.funcional
@pytest.mark.positivo
def test_inicia_viagem_agendada(client, viagem_agendada):
    """RF05, RN09. Só o status muda e a mudança persiste na consulta."""
    viagem_id = viagem_agendada["id"]
    resposta = alterar_status(client, viagem_id, "EM_TRANSITO")

    assert resposta.status_code == 200
    esperada = {**viagem_agendada, "status": "EM_TRANSITO"}
    assert resposta.json() == esperada
    assert consultar_viagem(client, viagem_id) == esperada


@pytest.mark.caso("CT-P01")
@pytest.mark.funcional
@pytest.mark.positivo
def test_lista_vazia_com_paginacao_padrao(client):
    """RF04. A primeira página de uma base vazia tem zero páginas no total."""
    resposta = client.get(VIAGENS)

    assert resposta.status_code == 200
    assert resposta.json() == {
        "itens": [],
        "pagina": 1,
        "tamanho": 10,
        "total_itens": 0,
        "total_paginas": 0,
    }


@pytest.mark.caso("CT-H02")
@pytest.mark.funcional
@pytest.mark.contrato
@pytest.mark.positivo
def test_reset_remove_viagem(client, viagem_agendada):
    """RF06. Após a limpeza a viagem desaparece da lista e da consulta por ID."""
    viagem_id = viagem_agendada["id"]
    assert consultar_viagem(client, viagem_id) == viagem_agendada
    resposta = client.post("/api/v1/_teste/reset")

    assert resposta.status_code == 204
    assert resposta.content == b""
    verificar_viagens(client, [])
    ausente = client.get(f"{VIAGENS}/{viagem_id}")
    # CT-G02 verifica o corpo do 404 independentemente da operação de reset.
    assert ausente.status_code == 404
