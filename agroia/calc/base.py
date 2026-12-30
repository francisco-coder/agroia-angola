"""Utilitários partilhados pelos módulos de cálculo."""

from __future__ import annotations

from typing import Any

from agroia.models.schemas import CalcResult


def exigir_positivo(nome: str, valor: float) -> float:
    if valor <= 0:
        raise ValueError(f"'{nome}' deve ser positivo (recebido: {valor}).")
    return valor


def exigir_nao_negativo(nome: str, valor: float) -> float:
    if valor < 0:
        raise ValueError(f"'{nome}' não pode ser negativo (recebido: {valor}).")
    return valor


def exigir_intervalo(nome: str, valor: float, minimo: float, maximo: float) -> float:
    if not (minimo <= valor <= maximo):
        raise ValueError(f"'{nome}' deve estar entre {minimo} e {maximo} (recebido: {valor}).")
    return valor


def resultado(
    nome: str,
    formula: str,
    resultado: dict[str, Any],
    unidades: dict[str, str] | None = None,
    dados: dict[str, Any] | None = None,
    substituicao: str = "",
    pressupostos: list[str] | None = None,
    limitacoes: list[str] | None = None,
) -> CalcResult:
    """Constrói um CalcResult consistente."""
    return CalcResult(
        nome=nome,
        formula=formula,
        resultado=resultado,
        unidades=unidades or {},
        dados=dados or {},
        substituicao=substituicao,
        pressupostos=pressupostos or [],
        limitacoes=limitacoes or [],
        confianca="confirmado",
    )
