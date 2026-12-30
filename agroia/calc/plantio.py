"""Cálculos de plantação e sementeira (secção 8.1–8.3 da especificação)."""

from __future__ import annotations

from agroia.calc.base import (
    exigir_intervalo,
    exigir_nao_negativo,
    exigir_positivo,
    resultado,
)


def densidade_plantacao(espacamento_linha_m: float, espacamento_planta_m: float):
    """Densidade de plantação em plantas/ha a partir dos espaçamentos.

    Fórmula: D = 10 000 / (e_linha × e_planta)
    (1 ha = 10 000 m²; cada planta ocupa e_linha × e_planta m²)
    """
    e_linha = exigir_positivo("espaçamento entre linhas (m)", espacamento_linha_m)
    e_planta = exigir_positivo("espaçamento entre plantas (m)", espacamento_planta_m)
    area_planta = e_linha * e_planta
    densidade = 10000.0 / area_planta
    return resultado(
        nome="Densidade de plantação",
        formula="D (plantas/ha) = 10000 / (e_linha × e_planta)",
        resultado={"densidade_planta_ha": round(densidade, 0), "area_por_planta_m2": round(area_planta, 4)},
        unidades={"densidade_planta_ha": "plantas/ha", "area_por_planta_m2": "m²/planta"},
        dados={"espaçamento_linha_m": e_linha, "espaçamento_planta_m": e_planta},
        substituicao=(
            f"área por planta = {e_linha} × {e_planta} = {area_planta:g} m²; "
            f"D = 10000 / {area_planta:g} = {densidade:.0f} plantas/ha"
        ),
        pressupostos=[
            "O terreno é plano e os espaçamentos são uniformes.",
            "1 hectare = 10 000 m².",
        ],
        limitacoes=[
            "Não desconta estradas, caminhos de serviço ou falhas.",
            "Não se aplica a plantação em covacho ou em curvas de nível sem correcção.",
        ],
    )


def quantidade_sementes_kg(
    densidade_planta_ha: float,
    peso_mil_sementes_g: float,
    germinacao_pct: float,
    pureza_pct: float = 100.0,
    fator_seguranca_pct: float = 0.0,
    area_ha: float | None = None,
):
    """Quantidade de sementes (kg/ha) necessária para atingir a densidade final.

    Fórmula: kg/ha = (D / grãos_efectivos_por_kg) × (1 + segurança/100)
    onde grãos_efectivos_por_kg = (1 000 000 / PMG) × (TG/100) × (P/100).
    """
    d = exigir_positivo("densidade de plantação (plantas/ha)", densidade_planta_ha)
    pmg = exigir_positivo("peso de mil sementes (g)", peso_mil_sementes_g)
    tg = exigir_intervalo("taxa de germinação (%)", germinacao_pct, 0.0, 100.0)
    pu = exigir_intervalo("pureza (%)", pureza_pct, 0.0, 100.0)
    seg = exigir_intervalo("factor de segurança (%)", fator_seguranca_pct, 0.0, 50.0)

    graos_por_kg = 1_000_000.0 / pmg
    efetivos_por_kg = graos_por_kg * (tg / 100.0) * (pu / 100.0)
    if efetivos_por_kg <= 0:
        raise ValueError("Combinação de germinação/pureza inválida (zero sementes efectivas).")
    kg_ha = d / efetivos_por_kg * (1.0 + seg / 100.0)

    resultado_dict: dict[str, float] = {
        "semente_kg_por_ha": round(kg_ha, 3),
        "sementes_efetivas_por_kg": round(efetivos_por_kg, 1),
        "graos_por_kg": round(graos_por_kg, 1),
    }
    unidades = {
        "semente_kg_por_ha": "kg/ha",
        "sementes_efetivas_por_kg": "sementes/kg",
        "graos_por_kg": "grãos/kg",
    }
    subs = (
        f"grãos/kg = 1 000 000 / {pmg:g} = {graos_por_kg:.0f}; "
        f"efectivos/kg = {graos_por_kg:.0f} × {tg/100:g} × {pu/100:g} = {efetivos_por_kg:.1f}; "
        f"kg/ha = {d:.0f} / {efetivos_por_kg:.1f} × (1 + {seg/100:g}) = {kg_ha:.3f}"
    )
    if area_ha is not None:
        a = exigir_positivo("área (ha)", area_ha)
        resultado_dict["semente_total_kg"] = round(kg_ha * a, 2)
        unidades["semente_total_kg"] = "kg"
        subs += f"; total para {a:g} ha = {kg_ha:.3f} × {a:g} = {kg_ha * a:.2f} kg"

    return resultado(
        nome="Quantidade de sementes",
        formula="kg/ha = D / [(1 000 000 / PMG) × (TG/100) × (P/100)] × (1 + segurança)",
        resultado=resultado_dict,
        unidades=unidades,
        dados={
            "densidade_planta_ha": d,
            "peso_mil_sementes_g": pmg,
            "germinacao_pct": tg,
            "pureza_pct": pu,
            "fator_seguranca_pct": seg,
            **({"area_ha": area_ha} if area_ha is not None else {}),
        },
        substituicao=subs,
        pressupostos=[
            "O peso de mil sementes (PMG) foi obtido por amostragem representativa.",
            "A germinação e a pureza correspondem a uma análise recente do lote.",
        ],
        limitacoes=[
            "Não considera perdas no campo (pragas, encharcamento, sementeira em sequeiro).",
            "O factor de segurança deve ser definido pela equipa técnica.",
        ],
    )


def taxa_germinacao(n_sementes_germinadas: int, n_sementes_total: int):
    """Taxa de germinação em percentagem."""
    total = exigir_positivo("número total de sementes", float(n_sementes_total))
    germ = exigir_nao_negativo("número de sementes germinadas", float(n_sementes_germinadas))
    if germ > total:
        raise ValueError("O número de germinadas não pode exceder o total.")
    tg = 100.0 * germ / total
    return resultado(
        nome="Taxa de germinação",
        formula="TG (%) = (sementes germinadas / sementes total) × 100",
        resultado={"taxa_germinacao_pct": round(tg, 2)},
        unidades={"taxa_germinacao_pct": "%"},
        dados={"sementes_germinadas": int(germ), "sementes_total": int(total)},
        substituicao=f"TG = ({int(germ)} / {int(total)}) × 100 = {tg:.2f}%",
        pressupostos=["Amostra representativa e condições de teste adequadas (temperatura, humidade)."],
        limitacoes=["O resultado depende do tamanho e da aleatoriedade da amostra."],
    )
