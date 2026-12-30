"""Cálculos de irrigação e balanço hídrico (secção 8.6 da especificação)."""

from __future__ import annotations

from agroia.calc.base import (
    exigir_intervalo,
    exigir_nao_negativo,
    exigir_positivo,
    resultado,
)


def evapotranspiracao_cultura(et0_mm: float, kc: float):
    """Evapotranspiração da cultura: ETc = ETo × Kc.

    ETo = evapotranspiração de referência (mm/período); Kc = coeficiente da cultura.
    """
    eto = exigir_nao_negativo("evapotranspiração de referência (mm)", et0_mm)
    kc = exigir_intervalo("coeficiente da cultura (Kc)", kc, 0.1, 1.5)
    etc = eto * kc
    return resultado(
        nome="Evapotranspiração da cultura (ETc)",
        formula="ETc (mm) = ETo × Kc",
        resultado={"etc_mm": round(etc, 2)},
        unidades={"etc_mm": "mm"},
        dados={"et0_mm": eto, "kc": kc},
        substituicao=f"ETc = {eto:g} × {kc:g} = {etc:.2f} mm",
        pressupostos=[
            "ETo estimado por método padrão (ex.: Penman-Monteith).",
            "Kc corresponde à fase fenológica da cultura.",
        ],
        limitacoes=[
            "Kc varia com a variedade, o coberto e o maneio.",
            "O resultado é para o período usado no ETo (dia, décade ou mês).",
        ],
    )


def necessidade_irrigacao(
    etc_mm: float,
    precipitacao_efetiva_mm: float = 0.0,
    area_ha: float = 1.0,
    eficiencia_irrigacao_pct: float = 100.0,
):
    """Necessidade líquida e bruta de rega.

    NNL (mm) = max(0, ETc − Pe)
    Volume (m³) = NNL × 10 × área
    Necessidade bruta (mm) = NNL / (eficiência/100)
    """
    etc = exigir_nao_negativo("evapotranspiração da cultura (mm)", etc_mm)
    pe = exigir_nao_negativo("precipitação efectiva (mm)", precipitacao_efetiva_mm)
    area = exigir_positivo("área (ha)", area_ha)
    ef = exigir_intervalo("eficiência da rega (%)", eficiencia_irrigacao_pct, 1.0, 100.0)
    nnl = max(0.0, etc - pe)
    volume_m3 = nnl * 10.0 * area
    nbruta = nnl / (ef / 100.0)
    return resultado(
        nome="Necessidade de irrigação",
        formula="NNL = max(0, ETc − Pe);  Volume (m³) = NNL × 10 × área;  Nbruta = NNL / (eficiência/100)",
        resultado={
            "necessidade_liquida_mm": round(nnl, 2),
            "necessidade_bruta_mm": round(nbruta, 2),
            "volume_m3": round(volume_m3, 2),
            "volume_litros_dia_por_ha": round(nnl * 10.0 * 1000.0, 0),
        },
        unidades={
            "necessidade_liquida_mm": "mm",
            "necessidade_bruta_mm": "mm",
            "volume_m3": "m³",
            "volume_litros_dia_por_ha": "L/dia/ha",
        },
        dados={
            "etc_mm": etc,
            "precipitacao_efetiva_mm": pe,
            "area_ha": area,
            "eficiencia_irrigacao_pct": ef,
        },
        substituicao=(
            f"NNL = max(0, {etc:g} − {pe:g}) = {nnl:.2f} mm; "
            f"Volume = {nnl:.2f} × 10 × {area:g} = {volume_m3:.2f} m³; "
            f"Nbruta = {nnl:.2f} / {ef/100:g} = {nbruta:.2f} mm"
        ),
        pressupostos=[
            "A precipitação efectiva é a fracção aproveitável (exclui escoamento e perdas profundas).",
            "1 mm sobre 1 ha = 10 m³.",
        ],
        limitacoes=[
            "Não dimensiona bombas, condutas ou turnos de rega.",
            "A eficiência depende do método (gota-a-gota, aspersão, gravidade).",
        ],
    )


def balanco_hidrico(precipitacao_mm: float, eto_mm: float):
    """Balanço hídrico simplificado: BH = P − ETo.

    Valor positivo indica excedente; negativo indica défice hídrico.
    """
    p = exigir_nao_negativo("precipitação (mm)", precipitacao_mm)
    eto = exigir_nao_negativo("evapotranspiração de referência (mm)", eto_mm)
    bh = p - eto
    estado = "excedente hídrico" if bh > 0 else ("défice hídrico" if bh < 0 else "equilíbrio")
    return resultado(
        nome="Balanço hídrico simplificado",
        formula="BH (mm) = P − ETo",
        resultado={"balanco_hidrico_mm": round(bh, 2), "situacao": estado},
        unidades={"balanco_hidrico_mm": "mm"},
        dados={"precipitacao_mm": p, "eto_mm": eto},
        substituicao=f"BH = {p:g} − {eto:g} = {bh:.2f} mm ({estado})",
        pressupostos=[
            "Modelo simplificado, sem armazenamento no solo nem escoamento.",
        ],
        limitacoes=[
            "Para decisões de rega, usar o balanço hídrico de cultivo com capacidade de retenção do solo.",
            "Não considera a variabilidade temporal dentro do período.",
        ],
    )
