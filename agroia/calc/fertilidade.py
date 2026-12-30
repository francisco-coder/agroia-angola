"""Cálculos de fertilidade e adubação (secção 8.4 da especificação)."""

from __future__ import annotations

from agroia.calc.base import (
    exigir_intervalo,
    exigir_nao_negativo,
    exigir_positivo,
    resultado,
)


def necessidade_nutriente_kg_ha(
    produtividade_t_ha: float,
    extracao_kg_por_t: float,
    eficiencia_aproveitamento_pct: float = 100.0,
):
    """Necessidade de nutriente (kg/ha) a partir da produtividade esperada.

    Fórmula: N = (produtividade × exportação por tonelada) / (eficiência/100)
    """
    prod = exigir_nao_negativo("produtividade esperada (t/ha)", produtividade_t_ha)
    extr = exigir_nao_negativo("exportação de nutriente (kg/t)", extracao_kg_por_t)
    ef = exigir_intervalo("eficiência de aproveitamento (%)", eficiencia_aproveitamento_pct, 1.0, 100.0)
    necessidade = prod * extr / (ef / 100.0)
    return resultado(
        nome="Necessidade de nutriente",
        formula="N (kg/ha) = produtividade (t/ha) × exportação (kg/t) / (eficiência/100)",
        resultado={"necessidade_kg_ha": round(necessidade, 2)},
        unidades={"necessidade_kg_ha": "kg/ha"},
        dados={
            "produtividade_t_ha": prod,
            "extracao_kg_por_t": extr,
            "eficiencia_aproveitamento_pct": ef,
        },
        substituicao=(
            f"N = {prod:g} × {extr:g} / ({ef:g}/100) = {necessidade:.2f} kg/ha"
        ),
        pressupostos=[
            "A exportação por tonelada é um valor de referência da cultura.",
            "A eficiência de aproveitamento depende do tipo de adubo e do método de aplicação.",
        ],
        limitacoes=[
            "Não substitui análise de solo.",
            "Os valores de exportação variam com a cultivar e a parte colhida.",
        ],
    )


def quantidade_adubo_kg_ha(
    necessidade_nutriente_kg_ha: float,
    teor_nutriente_pct: float,
    eficiencia_aproveitamento_pct: float = 100.0,
):
    """Quantidade de adubo (kg/ha) a aplicar.

    Fórmula: Q = N / [(teor/100) × (eficiência/100)]
    """
    n = exigir_positivo("necessidade de nutriente (kg/ha)", necessidade_nutriente_kg_ha)
    teor = exigir_intervalo("teor do nutriente no adubo (%)", teor_nutriente_pct, 0.01, 100.0)
    ef = exigir_intervalo("eficiência de aproveitamento (%)", eficiencia_aproveitamento_pct, 1.0, 100.0)
    q = n / ((teor / 100.0) * (ef / 100.0))
    return resultado(
        nome="Quantidade de adubo",
        formula="Q (kg/ha) = N / [(teor/100) × (eficiência/100)]",
        resultado={"adubo_kg_ha": round(q, 2), "adubo_g_m2": round(q * 1000.0 / 10000.0, 3)},
        unidades={"adubo_kg_ha": "kg/ha", "adubo_g_m2": "g/m²"},
        dados={
            "necessidade_nutriente_kg_ha": n,
            "teor_nutriente_pct": teor,
            "eficiencia_aproveitamento_pct": ef,
        },
        substituicao=(
            f"Q = {n:g} / ({teor/100:g} × {ef/100:g}) = {q:.2f} kg/ha"
        ),
        pressupostos=[
            "O teor do nutriente corresponde à garantia do fabricante.",
            "A eficiência de aproveitamento é estimada (ex.: ureia ~60–70%).",
        ],
        limitacoes=[
            "Não considera o efeito residual de aplicações anteriores.",
            "Doses devem ser fraccionadas e validadas por técnico.",
        ],
    )


def calagem_saturacao_bases(
    v_atual_pct: float,
    v_alvo_pct: float,
    t_soma_bases_cmolc_dm3: float,
    prnt_pct: float = 100.0,
):
    """Necessidade de calagem pelo método da saturação por bases.

    Fórmula: NC (t/ha) = (V_alvo − V_atual) × T / 100 × (100 / PRNT)
    onde T = soma de bases (Ca + Mg + K + Na) em cmolc/dm³.
    """
    v_atual = exigir_intervalo("saturação por bases actual (%)", v_atual_pct, 0.0, 100.0)
    v_alvo = exigir_intervalo("saturação por bases alvo (%)", v_alvo_pct, 0.0, 100.0)
    t = exigir_positivo("soma de bases T (cmolc/dm³)", t_soma_bases_cmolc_dm3)
    prnt = exigir_intervalo("PRNT do calcário (%)", prnt_pct, 1.0, 100.0)
    if v_alvo <= v_atual:
        raise ValueError("O V alvo deve ser superior ao V actual para haver necessidade de calagem.")
    nc = (v_alvo - v_atual) * t / 100.0 * (100.0 / prnt)
    return resultado(
        nome="Necessidade de calagem (saturação por bases)",
        formula="NC (t/ha) = (V_alvo − V_actual) × T / 100 × (100 / PRNT)",
        resultado={"calagem_t_ha": round(nc, 2)},
        unidades={"calagem_t_ha": "t/ha"},
        dados={
            "v_atual_pct": v_atual,
            "v_alvo_pct": v_alvo,
            "t_soma_bases_cmolc_dm3": t,
            "prnt_pct": prnt,
        },
        substituicao=(
            f"NC = ({v_alvo:g} − {v_atual:g}) × {t:g} / 100 × (100 / {prnt:g}) = {nc:.2f} t/ha"
        ),
        pressupostos=[
            "Método da saturação por bases, com PRNT do calcário conhecido.",
            "A amostra de solo é representativa da camada de 0–20 cm.",
        ],
        limitacoes=[
            "Requer análise de solo (V%, T).",
            "A fórmula não considera a correcção de magnésio nem a granulometria.",
            "Doses elevadas devem ser parceladas; validar com agrónomo.",
        ],
    )
