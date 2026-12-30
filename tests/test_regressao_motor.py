"""Testes de regressão dos bugs encontrados na avaliação da Fase 2."""

import math

from agroia.core.engine import MotorAgroIA, classificar_intencao, tentar_calculo, _numeros


def test_milhares_com_espaco_nao_sao_partidos():
    # Antes: «4 000» era lido como 4, 0 e 2 → cálculo errado sem aviso.
    assert _numeros("4 000 kg numa área de 2 hectares") == [4000.0, 2.0]
    d = tentar_calculo("Se produzi 4 000 kg numa área de 2 hectares, qual é a produtividade?")
    assert d and d.parametros == {"producao_total_kg": 4000.0, "area_ha": 2.0}


def test_palavras_com_acento_reconhecidas():
    assert classificar_intencao("Quantas plantas por hectare com espaçamento de 1 m entre linhas e 0,5 m entre plantas?") == "calculo_agronomico"
    d = tentar_calculo("Quantas plantas por hectare com espaçamento de 1 m entre linhas e 0,5 m entre plantas?")
    assert d and d.nome == "densidade_plantacao"
    assert d.parametros == {"espacamento_linha_m": 1.0, "espacamento_planta_m": 0.5}


def test_pergunta_de_conhecimento_nao_e_calculo():
    assert classificar_intencao("Qual é a produtividade média de café arábica em Angola?") == "pergunta_informativa"


def test_margem_sem_receita_rotulada_pede_esclarecimento():
    # Preço unitário × quantidade é ambíguo: não deve calcular a margem.
    assert tentar_calculo("Vendo a 500 kwanzas por kg, custos totais de 300 000 kwanzas e produção de 1 000 kg. Qual é a margem bruta?") is None


def test_margem_com_receita_rotulada():
    d = tentar_calculo("receita total de 500 000 e custos totais de 300 000, margem bruta?")
    assert d and d.parametros == {"receita_total": 500000.0, "custos_totais": 300000.0}


def test_motor_calcula_produtividade_com_milhares():
    r = MotorAgroIA().responder("Se produzi 4 000 kg numa área de 2 hectares, qual é a produtividade?", sessao_id="reg1")
    assert r.tipo == "calculo"
    assert math.isclose(r.calculo.resultado["produtividade_kg_ha"], 2000.0)
