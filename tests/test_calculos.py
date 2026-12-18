"""RF01 e RF02. Valores de referência de RN04, RN06 e RN07 calculados na T3."""

import pytest

from tests.helpers.asserts import ValorMonetarioDivergente, validar_valores
from tests.helpers.cotacoes import cotar
from tests.helpers.dados import dados_cotacao, dados_viagem
from tests.helpers.viagens import consultar_viagem, criar_viagem, verificar_viagens

pytestmark = [pytest.mark.regressao, pytest.mark.funcional, pytest.mark.positivo]

ADICIONAL_INCORRETO = pytest.mark.xfail(
    reason="DEF-05: adicional de carga perigosa incide sobre a parcela fixa",
    raises=ValorMonetarioDivergente,
)


# CT-F03 (TRUCK) já pertence ao smoke.
@pytest.mark.parametrize(
    "tipo,frete,pedagio,total",
    [
        pytest.param(
            "VUC", "290.00", "29.60", "319.60", marks=pytest.mark.caso("CT-F01")
        ),
        pytest.param(
            "TOCO", "400.00", "29.60", "429.60", marks=pytest.mark.caso("CT-F02")
        ),
        pytest.param(
            "CARRETA", "750.00", "74.00", "824.00", marks=pytest.mark.caso("CT-F04")
        ),
        pytest.param(
            "BITREM",
            "960.00",
            "103.60",
            "1063.60",
            marks=[
                pytest.mark.caso("CT-F05"),
                pytest.mark.xfail(
                    reason="DEF-02: pedágio do BITREM considera seis eixos em vez de sete",
                    raises=ValorMonetarioDivergente,
                ),
            ],
        ),
    ],
    ids=["VUC", "TOCO", "CARRETA", "BITREM"],
)
def test_tarifas_por_veiculo(client, tipo, frete, pedagio, total):
    dados = dados_cotacao(tipo_veiculo=tipo, pracas_pedagio=2)
    corpo = cotar(client, dados)
    assert corpo["frete_minimo"] == frete
    validar_valores(corpo, frete=frete, pedagio=pedagio, total=total)


@pytest.mark.caso("CT-F06")
@pytest.mark.contrato
def test_cotacao_com_opcionais_omitidos(client, cotacao_valida):
    corpo = cotar(client, cotacao_valida)
    validar_valores(corpo, frete="290.00", pedagio="0.00", total="290.00")


@pytest.mark.limite
@pytest.mark.parametrize(
    "km,esperado",
    [
        pytest.param(999.9, "2179.79", marks=pytest.mark.caso("CT-F07")),
        pytest.param(
            1000,
            "1962.00",
            marks=[
                pytest.mark.caso("CT-F08"),
                pytest.mark.xfail(
                    reason="DEF-03: desconto não aplicado em exatamente 1000 km",
                    raises=ValorMonetarioDivergente,
                ),
            ],
        ),
        pytest.param(1000.1, "1962.19", marks=pytest.mark.caso("CT-F09")),
    ],
)
def test_fronteira_do_desconto(client, km, esperado):
    corpo = cotar(client, dados_cotacao(distancia_km=km))
    assert corpo["pedagio"] == "0.00"
    validar_valores(corpo, frete=esperado, pedagio="0.00", total=esperado)


@pytest.mark.caso("CT-F10")
@pytest.mark.limite
@pytest.mark.xfail(
    reason="DEF-04: meio centavo arredondado para baixo no frete do TRUCK",
    raises=ValorMonetarioDivergente,
)
def test_arredonda_meio_centavo_para_cima(client):
    """(3,50 × 1000,3 + 180) × 0,90 = 3312,945."""
    corpo = cotar(client, dados_cotacao(tipo_veiculo="TRUCK", distancia_km=1000.3))
    assert corpo["pedagio"] == "0.00"
    validar_valores(corpo, frete="3312.95", pedagio="0.00", total="3312.95")


@pytest.mark.caso("CT-F11")
@ADICIONAL_INCORRETO
def test_adicional_apenas_sobre_distancia(client):
    corpo = cotar(client, dados_cotacao(tipo_veiculo="CARRETA", carga_perigosa=True))
    assert corpo["pedagio"] == "0.00"
    validar_valores(corpo, frete="848.00", pedagio="0.00", total="848.00")


@pytest.fixture
def carga_perigosa_longa():
    return dados_cotacao(
        tipo_veiculo="CARRETA",
        distancia_km=1200.3,
        carga_perigosa=True,
        pracas_pedagio=3,
    )


@pytest.mark.caso("CT-F12")
@ADICIONAL_INCORRETO
def test_combina_adicional_desconto_e_pedagio(client, carga_perigosa_longa):
    corpo = cotar(client, carga_perigosa_longa)
    assert corpo["pedagio"] == "111.00"
    validar_valores(corpo, frete="6585.99", pedagio="111.00", total="6696.99")


@pytest.mark.caso("CT-F13")
@ADICIONAL_INCORRETO
def test_agendamento_preserva_valores_financeiros(client, carga_perigosa_longa):
    entrada = dados_viagem(**carga_perigosa_longa, motorista_mopp=True)
    criada = criar_viagem(client, entrada)
    for campo, valor in entrada.items():
        assert criada[campo] == valor
    assert criada["criada_em"]
    assert consultar_viagem(client, criada["id"]) == criada
    verificar_viagens(client, [criada])
    assert criada["pedagio"] == "111.00"
    validar_valores(criada, frete="6585.99", pedagio="111.00", total="6696.99")


@pytest.mark.caso("CT-F14")
def test_cotacao_preserva_viagem_existente(client, cotacao_valida, viagem_agendada):
    corpo = cotar(client, cotacao_valida, viagens=[viagem_agendada])
    validar_valores(corpo, frete="290.00", pedagio="0.00", total="290.00")
