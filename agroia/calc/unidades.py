"""Conversão de unidades agronómicas.

Factores base por grandeza; a conversão é feita em dois passos
(valor → unidade base → unidade de destino).
"""

from __future__ import annotations

from agroia.calc.base import resultado

# unidade base: (factor para a unidade base)
GRANDEZAS: dict[str, dict[str, float]] = {
    "comprimento": {"mm": 0.001, "cm": 0.01, "m": 1.0, "km": 1000.0},
    "area": {"m2": 1.0, "ha": 10000.0, "km2": 1_000_000.0},
    "massa": {"g": 1.0, "kg": 1000.0, "t": 1_000_000.0},
    "volume": {"ml": 0.001, "l": 1.0, "m3": 1000.0},
    "produtividade": {"kg/ha": 1.0, "t/ha": 1000.0},
}


def converter(valor: float, grandeza: str, de: str, para: str):
    """Converte um valor entre unidades da mesma grandeza.

    Retorna ``CalcResult``. Levanta ``ValueError`` para unidades incompatíveis.
    """
    if grandeza not in GRANDEZAS:
        raise ValueError(f"Grandeza desconhecida: {grandeza!r}.")
    tabela = GRANDEZAS[grandeza]
    if de not in tabela or para not in tabela:
        raise ValueError(f"Unidades inválidas para {grandeza}: {de!r}, {para!r}.")
    base = valor * tabela[de]
    convertido = base / tabela[para]
    return resultado(
        nome="Conversão de unidades",
        formula=f"{valor} {de} × ({tabela[de]} / {tabela[para]}) = {convertido:.6g} {para}",
        resultado={"valor_convertido": round(convertido, 6)},
        unidades={"valor_convertido": para},
        dados={"valor_original": valor, "grandeza": grandeza, "de": de, "para": para},
        substituicao=(
            f"valor base = {valor} × {tabela[de]} = {base:g} (unidade base de {grandeza}); "
            f"resultado = {base:g} ÷ {tabela[para]} = {convertido:.6g} {para}"
        ),
        pressupostos=["As unidades pertencem à mesma grandeza."],
        limitacoes=["Não converte entre grandezas diferentes (ex.: mm → kg)."],
    )


def mm_para_m3_por_ha(milimetros: float):
    """Converte lâmina de água (mm) em volume por hectare (m³/ha).

    1 mm sobre 1 ha = 10 m³. Relação derivada: 1 mm = 0,001 m sobre 10 000 m².
    """
    if milimetros < 0:
        raise ValueError("A lâmina não pode ser negativa.")
    volume = milimetros * 10.0
    return resultado(
        nome="Conversão de lâmina de água para volume",
        formula="V (m³/ha) = L (mm) × 10",
        resultado={"volume_m3_por_ha": volume},
        unidades={"volume_m3_por_ha": "m³/ha"},
        dados={"lâmina_mm": milimetros},
        substituicao=f"V = {milimetros} mm × 10 = {volume:g} m³/ha",
        pressupostos=["1 mm de lâmina equivale a 10 m³ por hectare."],
        limitacoes=["Não considera perdas por deriva, evaporação ou infiltração profunda."],
    )


def listar_grandezas() -> dict[str, list[str]]:
    return {g: list(unidades) for g, unidades in GRANDEZAS.items()}
