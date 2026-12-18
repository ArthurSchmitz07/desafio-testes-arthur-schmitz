"""Entradas Q e V da T3. Os opcionais ficam ausentes para testar os padrões."""

from datetime import date, timedelta

DIA_BASE = date(2026, 12, 18)


def dados_cotacao(**alteracoes: object) -> dict:
    """Cria uma cotação independente, sem validar ou converter as entradas."""
    return {
        "tipo_veiculo": "VUC",
        "distancia_km": 100,
        "peso_carga_kg": 1000,
        **alteracoes,
    }


def dados_viagem(**alteracoes: object) -> dict:
    """Cria uma viagem com dados fictícios e partida em D+1."""
    return {
        **dados_cotacao(),
        "placa": "ABC1234",
        "motorista_nome": "Lia Paiva",
        "motorista_cpf": "38652014744",
        "origem": "Recife",
        "destino": "Caruaru",
        "data_partida": (DIA_BASE + timedelta(days=1)).isoformat(),
        **alteracoes,
    }
