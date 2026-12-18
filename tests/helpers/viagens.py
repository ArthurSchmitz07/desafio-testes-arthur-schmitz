"""Operações de apoio pela API pública."""

from fastapi.testclient import TestClient
from httpx import Response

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
