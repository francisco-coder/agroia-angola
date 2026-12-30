"""Esquemas de dados validados (Pydantic v2).

Todos os resultados da plataforma passam por estes modelos, garantindo que
cálculos, diagnósticos e respostas têm estrutura consistente e auditável.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

Confianca = Literal["confirmado", "provavel", "hipotese", "insuficiente"]

NivelConfianca = {
    "confirmado": "Diagnóstico confirmado (com evidência directa)",
    "provavel": "Diagnóstico provável (evidência indirecta consistente)",
    "hipotese": "Hipótese (a necessitar de validação)",
    "insuficiente": "Informação insuficiente",
}


class Fonte(BaseModel):
    """Fonte de conhecimento consultada."""

    titulo: str
    autor: str | None = None
    instituicao: str | None = None
    ano: int | None = None
    url: str | None = None
    licenca: str | None = None
    confiabilidade: Literal["alta", "media", "baixa", "a_validar"] = "a_validar"


class Documento(BaseModel):
    """Metadados de um documento da biblioteca (secção 6 da especificação)."""

    id: str
    titulo: str
    autor: str | None = None
    instituicao: str | None = None
    ano: int | None = None
    area_cientifica: str
    cultura_relacionada: str | None = None
    regiao_geografica: str | None = None
    origem: str
    licenca: str | None = None
    nivel_confiabilidade: Literal["alta", "media", "baixa", "a_validar"] = "a_validar"
    data_actualizacao: str | None = None
    conteudo: str = ""
    embedding: list[float] | None = None


class CalcResult(BaseModel):
    """Resultado de um cálculo agronómico, sempre auditável."""

    nome: str
    dados: dict[str, Any] = Field(default_factory=dict)
    formula: str
    unidades: dict[str, str] = Field(default_factory=dict)
    substituicao: str = ""
    resultado: dict[str, Any]
    pressupostos: list[str] = Field(default_factory=list)
    limitacoes: list[str] = Field(default_factory=list)
    confianca: Confianca = "confirmado"

    def to_markdown(self) -> str:
        linhas = [f"### {self.nome}", "", f"**Resultado:** {self._fmt_resultado()}", ""]
        if self.formula:
            linhas.append(f"**Fórmula:** `{self.formula}`")
        if self.substituicao:
            linhas += ["", f"**Substituição:** {self.substituicao}"]
        if self.pressupostos:
            linhas += ["", "**Pressupostos:**"] + [f"- {p}" for p in self.pressupostos]
        if self.limitacoes:
            linhas += ["", "**Limitações:**"] + [f"- {l}" for l in self.limitacoes]
        return "\n".join(linhas)

    def _fmt_resultado(self) -> str:
        partes = []
        for chave, valor in self.resultado.items():
            unidade = self.unidades.get(chave, "")
            partes.append(f"{chave} = {valor} {unidade}".strip())
        return "; ".join(partes)


class PassoRaciocinio(BaseModel):
    """Um passo do processo estruturado de análise (secção 7)."""

    numero: int
    descricao: str
    resultado: str


class RastreioRaciocinio(BaseModel):
    """Rastreio completo do raciocínio, do problema à recomendação."""

    cultura_identificada: str | None = None
    provincia_identificada: str | None = None
    fase_fenologica: str | None = None
    parametros_recolhidos: dict[str, Any] = Field(default_factory=dict)
    causas_consideradas: list[str] = Field(default_factory=list)
    limitacoes_dados: list[str] = Field(default_factory=list)
    passos: list[PassoRaciocinio] = Field(default_factory=list)


class Resposta(BaseModel):
    """Resposta da plataforma a uma pergunta do utilizador."""

    texto: str
    confianca: Confianca = "insuficiente"
    tipo: Literal[
        "calculo",
        "diagnostico",
        "conhecimento",
        "investigacao",
        "recomendacao",
        "conversa",
        "erro",
    ] = "conversa"
    intencao: str | None = None
    calculo: CalcResult | None = None
    rastreio: RastreioRaciocinio | None = None
    fontes: list[Fonte] = Field(default_factory=list)
    perguntas_esclarecimento: list[str] = Field(default_factory=list)
    avisos: list[str] = Field(default_factory=list)

    def to_markdown(self) -> str:
        partes = [self.texto]
        if self.calculo:
            partes += ["", self.calculo.to_markdown()]
        if self.fontes:
            partes += ["", "**Fontes consultadas:**"]
            partes += [f"- {f.titulo}" + (f" ({f.instituicao}, {f.ano})" if f.ano else "") for f in self.fontes]
        if self.perguntas_esclarecimento:
            cabecalho = (
                "**Para precisar o diagnóstico, preciso de:**"
                if self.tipo == "diagnostico"
                else "**Esclarecimentos necessários:**"
            )
            partes += ["", cabecalho]
            partes += [f"- {p}" for p in self.perguntas_esclarecimento]
        if self.avisos:
            partes += ["", "**Avisos:**"] + [f"- {a}" for a in self.avisos]
        return "\n".join(partes)
