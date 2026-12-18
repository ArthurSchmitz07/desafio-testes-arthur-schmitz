"""Operações de apoio pela API pública."""

from fastapi.testclient import TestClient
from httpx import Response

VIAGENS = "/api/v1/viagens"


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
