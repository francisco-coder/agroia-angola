"""Motor de ferramentas de cálculo agronómico (secção 8 da especificação).

Cada calculadora é uma função pura que devolve um :class:`CalcResult`
auditável (dados, fórmula, substituição, resultado, pressupostos, limitações).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Literal

from agroia.calc.economico import margem_bruta, perdas_pos_colheita, ponto_equilibrio, produtividade
from agroia.calc.fertilidade import (
    calagem_saturacao_bases,
    necessidade_nutriente_kg_ha,
    quantidade_adubo_kg_ha,
)
from agroia.calc.irrigacao import (
    balanco_hidrico,
    evapotranspiracao_cultura,
    necessidade_irrigacao,
)
from agroia.calc.plantio import (
    densidade_plantacao,
    quantidade_sementes_kg,
    taxa_germinacao,
)
from agroia.calc.unidades import converter, listar_grandezas
from agroia.models.schemas import CalcResult


@dataclass
class Campo:
    nome: str
    rotulo: str
    unidade: str = ""
    descricao: str = ""
    tipo: Literal["float", "int", "str"] = "float"
    default: Any = None
    minimo: float | None = None
    maximo: float | None = None
    opcoes: list[str] = field(default_factory=list)
    obrigatorio: bool = True


@dataclass
class Calculadora:
    nome: str
    titulo: str
    descricao: str
    funcao: Callable[..., CalcResult]
    campos: list[Campo]


_GRANDEZAS = listar_grandezas()

_LISTA: list[Calculadora] = [
    Calculadora(
        nome="densidade_plantacao",
        titulo="Densidade de plantação",
        descricao="Plantas por hectare a partir dos espaçamentos entre linhas e entre plantas.",
        funcao=densidade_plantacao,
        campos=[
            Campo("espacamento_linha_m", "Espaçamento entre linhas", "m", "Distância entre linhas", default=0.8, minimo=0.1),
            Campo("espacamento_planta_m", "Espaçamento entre plantas", "m", "Distância entre plantas na linha", default=0.25, minimo=0.05),
        ],
    ),
    Calculadora(
        nome="quantidade_sementes",
        titulo="Quantidade de sementes",
        descricao="Kg de sementes por hectare, corrigidos por germinação, pureza e segurança.",
        funcao=quantidade_sementes_kg,
        campos=[
            Campo("densidade_planta_ha", "Densidade final de plantas", "plantas/ha", default=50000, minimo=1),
            Campo("peso_mil_sementes_g", "Peso de mil sementes (PMG)", "g", default=300, minimo=0.1),
            Campo("germinacao_pct", "Germinação", "%", default=90, minimo=0, maximo=100),
            Campo("pureza_pct", "Pureza", "%", default=95, minimo=0, maximo=100, obrigatorio=False),
            Campo("fator_seguranca_pct", "Factor de segurança", "%", default=5, minimo=0, maximo=50, obrigatorio=False),
            Campo("area_ha", "Área (opcional)", "ha", "Para total de sementes", obrigatorio=False, minimo=0.01),
        ],
    ),
    Calculadora(
        nome="taxa_germinacao",
        titulo="Taxa de germinação",
        descricao="Percentagem de sementes germinadas num teste.",
        funcao=taxa_germinacao,
        campos=[
            Campo("n_sementes_germinadas", "Sementes germinadas", "n.º", tipo="int", default=85, minimo=0),
            Campo("n_sementes_total", "Sementes testadas", "n.º", tipo="int", default=100, minimo=1),
        ],
    ),
    Calculadora(
        nome="necessidade_nutriente",
        titulo="Necessidade de nutriente",
        descricao="Kg/ha de nutriente a partir da produtividade esperada e da exportação da cultura.",
        funcao=necessidade_nutriente_kg_ha,
        campos=[
            Campo("produtividade_t_ha", "Produtividade esperada", "t/ha", default=3, minimo=0),
            Campo("extracao_kg_por_t", "Exportação do nutriente", "kg/t", "Ex.: N no milho ≈ 15–20 kg/t", default=18, minimo=0),
            Campo("eficiencia_aproveitamento_pct", "Eficiência de aproveitamento", "%", default=70, minimo=1, maximo=100, obrigatorio=False),
        ],
    ),
    Calculadora(
        nome="quantidade_adubo",
        titulo="Quantidade de adubo",
        descricao="Kg/ha de adubo comercial conforme o teor do nutriente.",
        funcao=quantidade_adubo_kg_ha,
        campos=[
            Campo("necessidade_nutriente_kg_ha", "Necessidade de nutriente", "kg/ha", default=54, minimo=0.01),
            Campo("teor_nutriente_pct", "Teor do nutriente no adubo", "%", "Ex.: ureia 46% N", default=46, minimo=0.01, maximo=100),
            Campo("eficiencia_aproveitamento_pct", "Eficiência de aproveitamento", "%", default=70, minimo=1, maximo=100, obrigatorio=False),
        ],
    ),
    Calculadora(
        nome="calagem",
        titulo="Necessidade de calagem (saturação por bases)",
        descricao="Calcário em t/ha pelo método da saturação por bases, a partir de análise de solo.",
        funcao=calagem_saturacao_bases,
        campos=[
            Campo("v_atual_pct", "V actual (saturação por bases)", "%", default=35, minimo=0, maximo=100),
            Campo("v_alvo_pct", "V alvo", "%", default=60, minimo=0, maximo=100),
            Campo("t_soma_bases_cmolc_dm3", "T (soma de bases)", "cmolc/dm³", "Ca+Mg+K+Na", default=3.0, minimo=0.1),
            Campo("prnt_pct", "PRNT do calcário", "%", default=100, minimo=1, maximo=100, obrigatorio=False),
        ],
    ),
    Calculadora(
        nome="etc",
        titulo="Evapotranspiração da cultura (ETc)",
        descricao="ETc = ETo × Kc, para um dado período.",
        funcao=evapotranspiracao_cultura,
        campos=[
            Campo("et0_mm", "ETo (evapotranspiração de referência)", "mm", default=5, minimo=0),
            Campo("kc", "Kc (coeficiente da cultura)", "—", "Depende da fase fenológica", default=1.0, minimo=0.1, maximo=1.5),
        ],
    ),
    Calculadora(
        nome="irrigacao",
        titulo="Necessidade de irrigação",
        descricao="Necessidade líquida/bruta de rega e volume de água por área.",
        funcao=necessidade_irrigacao,
        campos=[
            Campo("etc_mm", "ETc", "mm", default=5, minimo=0),
            Campo("precipitacao_efetiva_mm", "Precipitação efectiva", "mm", default=0, minimo=0, obrigatorio=False),
            Campo("area_ha", "Área", "ha", default=1, minimo=0.01),
            Campo("eficiencia_irrigacao_pct", "Eficiência da rega", "%", "Gota-a-gota ~90; aspersão ~75; gravidade ~55", default=80, minimo=1, maximo=100, obrigatorio=False),
        ],
    ),
    Calculadora(
        nome="balanco_hidrico",
        titulo="Balanço hídrico simplificado",
        descricao="BH = P − ETo, indicando excedente ou défice hídrico.",
        funcao=balanco_hidrico,
        campos=[
            Campo("precipitacao_mm", "Precipitação", "mm", default=100, minimo=0),
            Campo("eto_mm", "ETo", "mm", default=120, minimo=0),
        ],
    ),
    Calculadora(
        nome="produtividade",
        titulo="Produtividade",
        descricao="Rendimento em kg/ha e t/ha.",
        funcao=produtividade,
        campos=[
            Campo("producao_total_kg", "Produção total", "kg", default=3000, minimo=0),
            Campo("area_ha", "Área", "ha", default=1, minimo=0.01),
        ],
    ),
    Calculadora(
        nome="perdas_pos_colheita",
        titulo="Perdas pós-colheita",
        descricao="Quantificação de perdas em kg e t/ha.",
        funcao=perdas_pos_colheita,
        campos=[
            Campo("producao_total_kg", "Produção total", "kg", default=10000, minimo=0.01),
            Campo("perda_pct", "Perda", "%", default=20, minimo=0, maximo=100),
            Campo("area_ha", "Área (opcional)", "ha", obrigatorio=False, minimo=0.01),
        ],
    ),
    Calculadora(
        nome="margem_bruta",
        titulo="Margem bruta",
        descricao="Margem bruta e rentabilidade da exploração.",
        funcao=margem_bruta,
        campos=[
            Campo("receita_total", "Receita total", "Kz", default=500000, minimo=0),
            Campo("custos_totais", "Custos totais", "Kz", default=350000, minimo=0),
        ],
    ),
    Calculadora(
        nome="ponto_equilibrio",
        titulo="Ponto de equilíbrio",
        descricao="Volume de vendas que cobre custos fixos e variáveis.",
        funcao=ponto_equilibrio,
        campos=[
            Campo("custos_fixos", "Custos fixos", "Kz", default=200000, minimo=0),
            Campo("preco_unitario", "Preço unitário", "Kz", default=50, minimo=0.01),
            Campo("custo_variavel_unitario", "Custo variável unitário", "Kz", default=30, minimo=0),
        ],
    ),
    Calculadora(
        nome="conversao",
        titulo="Conversão de unidades",
        descricao="Conversão entre unidades de comprimento, área, massa, volume e produtividade.",
        funcao=converter,
        campos=[
            Campo("valor", "Valor", "—", default=1, minimo=0),
            Campo(
                "grandeza",
                "Grandeza",
                "—",
                "Opções: " + ", ".join(_GRANDEZAS.keys()),
                tipo="str",
                default="area",
                opcoes=list(_GRANDEZAS.keys()),
                obrigatorio=True,
            ),
            Campo(
                "de",
                "De",
                "—",
                "Ex.: ha, m2, kg, t, l, m3, kg/ha, t/ha",
                tipo="str",
                default="ha",
                opcoes=["m", "km", "cm", "mm", "m2", "ha", "km2", "g", "kg", "t", "ml", "l", "m3", "kg/ha", "t/ha"],
                obrigatorio=True,
            ),
            Campo(
                "para",
                "Para",
                "—",
                "Ex.: ha, m2, kg, t, l, m3, kg/ha, t/ha",
                tipo="str",
                default="m2",
                opcoes=["m", "km", "cm", "mm", "m2", "ha", "km2", "g", "kg", "t", "ml", "l", "m3", "kg/ha", "t/ha"],
                obrigatorio=True,
            ),
        ],
    ),
]

CALCULADORAS: dict[str, Calculadora] = {c.nome: c for c in _LISTA}


def listar_calculadoras() -> list[Calculadora]:
    return list(_LISTA)


def obter_calculadora(nome: str) -> Calculadora:
    try:
        return CALCULADORAS[nome]
    except KeyError as exc:
        raise KeyError(f"Calculadora desconhecida: {nome!r}") from exc


def calcular(nome: str, **parametros) -> CalcResult:
    """Executa uma calculadora pelo nome, validando os parâmetros obrigatórios."""
    calc = obter_calculadora(nome)
    obrigatorios = [c.nome for c in calc.campos if c.obrigatorio]
    em_falta = [c for c in obrigatorios if c not in parametros or parametros[c] in (None, "")]
    if em_falta:
        raise ValueError(f"Parâmetros em falta para '{nome}': {', '.join(em_falta)}")
    return calc.funcao(**parametros)


def nomes_calculadoras() -> list[str]:
    return list(CALCULADORAS.keys())


__all__ = [
    "Campo",
    "Calculadora",
    "CALCULADORAS",
    "listar_calculadoras",
    "obter_calculadora",
    "calcular",
    "nomes_calculadoras",
]
