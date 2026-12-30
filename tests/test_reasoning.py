"""Testes do motor de raciocínio."""

from agroia.core.reasoning import (
    construir_rastreio,
    identificar_cultura,
    identificar_fase,
    perguntas_esclarecimento,
)


def test_identificar_cultura():
    assert identificar_cultura("a minha cultura de milho está doente") == "milho"
    assert identificar_cultura("problemas no café") == "café"


def test_identificar_fase():
    assert identificar_fase("na floração apareceu uma praga") == "floração"


def test_rastreio_regista_limites():
    r = construir_rastreio("as folhas estão amarelas", provincia=None, cultura=None, fase=None)
    assert any("Localização" in l for l in r.limitacoes_dados)
    assert any("Cultura" in l for l in r.limitacoes_dados)
    assert len(r.passos) == 12


def test_rastreio_com_dados():
    r = construir_rastreio("manchas nas folhas", provincia="Huambo", cultura="café", fase="floração")
    assert r.provincia_identificada == "Huambo"
    assert r.cultura_identificada == "café"
    assert r.fase_fenologica == "floração"


def test_perguntas_esclarecimento():
    r = construir_rastreio("problema", None, None, None)
    perguntas = perguntas_esclarecimento(r)
    assert any("província" in p for p in perguntas)
    assert any("sintomas" in p for p in perguntas)
