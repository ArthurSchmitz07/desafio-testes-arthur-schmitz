"""Operações de apoio pela API pública."""

from fastapi.testclient import TestClient
from httpx import Response

from tests.helpers.asserts import validar_erro, validar_valores

VIAGENS = "/api/v1/viagens"


def consultar_viagem(client: TestClient, viagem_id: int) -> dict:
    """Lê uma viagem que deve existir, por exemplo após uma transição."""
    resposta = client.get(f"{VIAGENS}/{viagem_id}")
    assert resposta.status_code == 200
    return resposta.json()


def verificar_viagens(client: TestClient, esperadas: list[dict]) -> None:
    """Confere os registros de uma base pequena sem depender do total de páginas."""
    resposta = client.get(VIAGENS)
    assert resposta.status_code == 200
    pagina = resposta.json()
    assert pagina["total_itens"] == len(esperadas)
    assert pagina["itens"] == esperadas


def criar_viagem(client: TestClient, dados: dict) -> dict:
    """Prepara um registro. Para testar rejeições, use o POST diretamente."""
    resposta = client.post(VIAGENS, json=dados)
    assert resposta.status_code == 201, (
        f"Falha na preparação: HTTP {resposta.status_code}"
    )
    viagem = resposta.json()
    assert type(viagem["id"]) is int
    assert viagem["status"] == "AGENDADA"
    return viagem


def alterar_status(client: TestClient, viagem_id: int, status: str) -> Response:
    """Devolve a resposta para o caso verificar sucesso, conflito ou rejeição."""
    return client.patch(f"{VIAGENS}/{viagem_id}/status", json={"status": status})


def preparar_viagem(client: TestClient, dados: dict, estado: str) -> dict:
    viagem = criar_viagem(client, dados)
    caminhos = {
        "AGENDADA": [],
        "CANCELADA": ["CANCELADA"],
        "EM_TRANSITO": ["EM_TRANSITO"],
        "ENTREGUE": ["EM_TRANSITO", "ENTREGUE"],
    }
    for destino in caminhos[estado]:
        resposta = alterar_status(client, viagem["id"], destino)
        assert resposta.status_code == 200
        viagem["status"] = destino
        assert resposta.json() == viagem
    return viagem


class EntradaValidaRecusada(AssertionError):
    """Rejeição 422 no campo válido em teste."""


class GravacaoIndevida(AssertionError):
    """A tentativa que deveria falhar criou um registro."""


def conferir_agendamento(client, dados, *, campo=None, frete="290.00"):
    """Valida a viagem V e suas variações sem pedágio."""
    resposta = client.post(VIAGENS, json=dados)
    if campo and resposta.status_code == 422:
        validar_erro(resposta, 422, campo)
        raise EntradaValidaRecusada(f"{campo}: esperado 201, obtido 422")
    assert resposta.status_code == 201
    criada = resposta.json()
    assert type(criada["id"]) is int
    assert criada["status"] == "AGENDADA"
    assert criada["criada_em"]
    esperados = {
        **dados,
        "placa": dados["placa"].strip().upper().replace("-", ""),
        "motorista_cpf": dados["motorista_cpf"].replace(".", "").replace("-", ""),
    }
    for chave, valor in esperados.items():
        if chave == "motorista_nome":
            assert criada[chave].strip() == valor.strip()
        else:
            assert criada[chave] == valor
    assert consultar_viagem(client, criada["id"]) == criada
    validar_valores(criada, frete=frete, pedagio="0.00", total=frete)
    return criada


def conferir_rejeicao(client, dados, campo, *, existentes=(), status=422):
    resposta = client.post(VIAGENS, json=dados)
    if resposta.status_code == 201:
        verificar_viagens(client, [*existentes, resposta.json()])
        raise GravacaoIndevida(f"Esperado {status}, obtido 201 com viagem persistida")
    verificar_viagens(client, list(existentes))
    validar_erro(resposta, status, campo)
