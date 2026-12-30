"""Testes das ferramentas de cálculo agronómico."""

import math

import pytest

from agroia.calc import calcular, obter_calculadora
from agroia.calc.plantio import densidade_plantacao, quantidade_sementes_kg, taxa_germinacao
from agroia.calc.unidades import converter, mm_para_m3_por_ha


def test_densidade_plantacao_milho():
    r = densidade_plantacao(0.8, 0.25)
    assert r.resultado["densidade_planta_ha"] == 50000
    assert r.confianca == "confirmado"
    assert "10000" in r.formula


def test_densidade_valida_parametros():
    with pytest.raises(ValueError):
        densidade_plantacao(0, 0.25)
    with pytest.raises(ValueError):
        densidade_plantacao(0.8, -1)


def test_quantidade_sementes_valor_conhecido():
    # 50 000 plantas/ha, PMG 300 g, TG 90%, pureza 100%, sem segurança
    r = quantidade_sementes_kg(50000, 300, 90, 100, 0)
    assert math.isclose(r.resultado["semente_kg_por_ha"], 50000 / 3000, abs_tol=1e-3)


def test_quantidade_sementes_com_area():
    r = quantidade_sementes_kg(50000, 300, 90, 95, 5, area_ha=2)
    assert "semente_total_kg" in r.resultado
    assert r.resultado["semente_total_kg"] > 0


def test_taxa_germinacao():
    r = taxa_germinacao(85, 100)
    assert r.resultado["taxa_germinacao_pct"] == 85


def test_taxa_germinacao_invalida():
    with pytest.raises(ValueError):
        taxa_germinacao(120, 100)


def test_necessidade_nutriente():
    r = calcular("necessidade_nutriente", produtividade_t_ha=3, extracao_kg_por_t=18,
                 eficiencia_aproveitamento_pct=70)
    assert math.isclose(r.resultado["necessidade_kg_ha"], 3 * 18 / 0.7, rel_tol=1e-3)


def test_quantidade_adubo():
    r = calcular("quantidade_adubo", necessidade_nutriente_kg_ha=54, teor_nutriente_pct=46,
                 eficiencia_aproveitamento_pct=70)
    assert math.isclose(r.resultado["adubo_kg_ha"], 54 / (0.46 * 0.7), rel_tol=1e-3)


def test_quantidade_adubo_teor_zero_invalido():
    with pytest.raises(ValueError):
        calcular("quantidade_adubo", necessidade_nutriente_kg_ha=54, teor_nutriente_pct=0,
                 eficiencia_aproveitamento_pct=70)


def test_calagem():
    r = calcular("calagem", v_atual_pct=35, v_alvo_pct=60, t_soma_bases_cmolc_dm3=3.0)
    assert math.isclose(r.resultado["calagem_t_ha"], 0.75, rel_tol=1e-6)


def test_calagem_invalida():
    with pytest.raises(ValueError):
        calcular("calagem", v_atual_pct=60, v_alvo_pct=35, t_soma_bases_cmolc_dm3=3.0)


def test_etc_e_irrigacao():
    etc = calcular("etc", et0_mm=5, kc=1.0)
    assert etc.resultado["etc_mm"] == 5
    rega = calcular("irrigacao", etc_mm=5, precipitacao_efetiva_mm=0, area_ha=1,
                    eficiencia_irrigacao_pct=80)
    assert rega.resultado["necessidade_liquida_mm"] == 5
    assert rega.resultado["necessidade_bruta_mm"] == 6.25
    assert rega.resultado["volume_m3"] == 50


def test_balanco_hidrico():
    r = calcular("balanco_hidrico", precipitacao_mm=100, eto_mm=120)
    assert r.resultado["balanco_hidrico_mm"] == -20
    assert r.resultado["situacao"] == "défice hídrico"


def test_produtividade_e_perdas():
    p = calcular("produtividade", producao_total_kg=3000, area_ha=1)
    assert p.resultado["produtividade_kg_ha"] == 3000
    perdas = calcular("perdas_pos_colheita", producao_total_kg=10000, perda_pct=20, area_ha=1)
    assert perdas.resultado["perda_kg"] == 2000
    assert perdas.resultado["aproveitavel_kg"] == 8000


def test_margem_bruta():
    r = calcular("margem_bruta", receita_total=500000, custos_totais=350000)
    assert r.resultado["margem_bruta"] == 150000
    assert math.isclose(r.resultado["margem_percentual"], 30, rel_tol=1e-6)


def test_ponto_equilibrio():
    r = calcular("ponto_equilibrio", custos_fixos=200000, preco_unitario=50, custo_variavel_unitario=30)
    assert r.resultado["ponto_equilibrio_unidades"] == 10000


def test_ponto_equilibrio_invalido():
    with pytest.raises(ValueError):
        calcular("ponto_equilibrio", custos_fixos=200000, preco_unitario=30, custo_variavel_unitario=30)


def test_conversoes():
    assert math.isclose(converter(1, "area", "ha", "m2").resultado["valor_convertido"], 10000)
    assert math.isclose(converter(1, "massa", "kg", "g").resultado["valor_convertido"], 1000)
    assert math.isclose(converter(1, "produtividade", "t/ha", "kg/ha").resultado["valor_convertido"], 1000)
    with pytest.raises(ValueError):
        converter(1, "area", "kg", "m2")


def test_mm_para_m3():
    assert mm_para_m3_por_ha(5).resultado["volume_m3_por_ha"] == 50


def test_calculadora_desconhecida():
    with pytest.raises(KeyError):
        obter_calculadora("inexistente")
