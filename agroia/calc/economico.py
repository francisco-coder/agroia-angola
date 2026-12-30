"""Cálculos económicos e de pós-colheita (secções 8.8 e 8.9 da especificação)."""

from __future__ import annotations

from agroia.calc.base import (
    exigir_nao_negativo,
    exigir_positivo,
    resultado,
)


def produtividade(producao_total_kg: float, area_ha: float):
    """Produtividade em kg/ha e t/ha."""
    prod = exigir_nao_negativo("produção total (kg)", producao_total_kg)
    area = exigir_positivo("área (ha)", area_ha)
    kg_ha = prod / area
    return resultado(
        nome="Produtividade",
        formula="produtividade (kg/ha) = produção total (kg) / área (ha)",
        resultado={"produtividade_kg_ha": round(kg_ha, 2), "produtividade_t_ha": round(kg_ha / 1000.0, 4)},
        unidades={"produtividade_kg_ha": "kg/ha", "produtividade_t_ha": "t/ha"},
        dados={"producao_total_kg": prod, "area_ha": area},
        substituicao=f"produtividade = {prod:g} / {area:g} = {kg_ha:.2f} kg/ha = {kg_ha/1000:.4f} t/ha",
        pressupostos=["A área é a efectivamente cultivada/colhida."],
        limitacoes=["Não normaliza por humidade do produto nem por qualidade comercial."],
    )


def perdas_pos_colheita(producao_total_kg: float, perda_pct: float, area_ha: float | None = None):
    """Quantificação de perdas pós-colheita."""
    prod = exigir_positivo("produção total (kg)", producao_total_kg)
    perda = exigir_nao_negativo("perda (%)", perda_pct)
    if perda > 100:
        raise ValueError("A percentagem de perda não pode exceder 100%.")
    perdido_kg = prod * perda / 100.0
    aproveitavel = prod - perdido_kg
    res: dict[str, float] = {
        "perda_kg": round(perdido_kg, 2),
        "aproveitavel_kg": round(aproveitavel, 2),
        "perda_pct": round(perda, 2),
    }
    unidades = {"perda_kg": "kg", "aproveitavel_kg": "kg", "perda_pct": "%"}
    subs = f"perda = {prod:g} × {perda:g}% = {perdido_kg:.2f} kg; aproveitável = {aproveitavel:.2f} kg"
    if area_ha is not None:
        area = exigir_positivo("área (ha)", area_ha)
        res["perda_t_ha"] = round(perdido_kg / area / 1000.0, 4)
        unidades["perda_t_ha"] = "t/ha"
        subs += f"; perda = {perdido_kg/area/1000:.4f} t/ha"
    return resultado(
        nome="Perdas pós-colheita",
        formula="perda (kg) = produção × (perda% / 100)",
        resultado=res,
        unidades=unidades,
        dados={"producao_total_kg": prod, "perda_pct": perda, **({"area_ha": area_ha} if area_ha else {})},
        substituicao=subs,
        pressupostos=["A percentagem de perda é representativa da fase considerada."],
        limitacoes=["As perdas variam com variedade, ponto de colheita, transporte e armazenamento."],
    )


def margem_bruta(receita_total: float, custos_totais: float):
    """Margem bruta e margem percentual."""
    receita = exigir_nao_negativo("receita total", receita_total)
    custos = exigir_nao_negativo("custos totais", custos_totais)
    margem = receita - custos
    margem_pct = (margem / receita * 100.0) if receita > 0 else 0.0
    return resultado(
        nome="Margem bruta",
        formula="margem = receita − custos;  margem% = margem / receita × 100",
        resultado={
            "margem_bruta": round(margem, 2),
            "margem_percentual": round(margem_pct, 2),
            "rentabilidade": "positiva" if margem > 0 else ("nula" if margem == 0 else "negativa"),
        },
        unidades={"margem_bruta": "Kz", "margem_percentual": "%"},
        dados={"receita_total": receita, "custos_totais": custos},
        substituicao=(
            f"margem = {receita:g} − {custos:g} = {margem:.2f}; "
            f"margem% = {margem:.2f} / {receita:g} × 100 = {margem_pct:.2f}%"
        ),
        pressupostos=["Receita e custos referem-se ao mesmo período e à mesma unidade produtiva."],
        limitacoes=["Não inclui impostos, depreciações nem custo de oportunidade do capital."],
    )


def ponto_equilibrio(custos_fixos: float, preco_unitario: float, custo_variavel_unitario: float):
    """Ponto de equilíbrio em unidades e em receita.

    PE (unidades) = custos fixos / (preço − custo variável unitário)
    """
    cf = exigir_nao_negativo("custos fixos", custos_fixos)
    p = exigir_positivo("preço unitário", preco_unitario)
    cv = exigir_nao_negativo("custo variável unitário", custo_variavel_unitario)
    if cv >= p:
        raise ValueError("O custo variável unitário deve ser inferior ao preço unitário.")
    pe_un = cf / (p - cv)
    return resultado(
        nome="Ponto de equilíbrio",
        formula="PE (unidades) = custos fixos / (preço unitário − custo variável unitário)",
        resultado={
            "ponto_equilibrio_unidades": round(pe_un, 2),
            "ponto_equilibrio_receita": round(pe_un * p, 2),
            "margem_contribuicao_unitaria": round(p - cv, 2),
        },
        unidades={
            "ponto_equilibrio_unidades": "unidades",
            "ponto_equilibrio_receita": "Kz",
            "margem_contribuicao_unitaria": "Kz/unidade",
        },
        dados={"custos_fixos": cf, "preco_unitario": p, "custo_variavel_unitario": cv},
        substituicao=(
            f"MC = {p:g} − {cv:g} = {p-cv:.2f}; "
            f"PE = {cf:g} / {p-cv:.2f} = {pe_un:.2f} unidades; "
            f"receita de equilíbrio = {pe_un:.2f} × {p:g} = {pe_un*p:.2f}"
        ),
        pressupostos=[
            "Comportamento linear de custos e receita.",
            "Toda a produção é vendida ao mesmo preço.",
        ],
        limitacoes=["Não se aplica a explorações com múltiplos produtos sem rateio de custos fixos."],
    )
