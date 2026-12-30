"""Testes da camada de conhecimento (BM25)."""

from agroia.knowledge import base_documentos_semente, tokenizar


def test_base_semente_tem_documentos():
    motor = base_documentos_semente()
    assert len(motor) > 0
    assert len(motor.listar_documentos()) == len(motor)


def test_pesquisa_cafe():
    motor = base_documentos_semente()
    resultados = motor.pesquisar("zoneamento agroclimático do café", k=3)
    assert resultados
    titulos = [meta.titulo for meta, _seg, _s in resultados]
    assert any("café" in t.lower() for t in titulos)


def test_pesquisa_provincias():
    motor = base_documentos_semente()
    resultados = motor.pesquisar("quantas províncias tem Angola", k=3)
    assert resultados
    assert any(meta.id == "divisao-administrativa" for meta, _s, _p in resultados)


def test_pesquisa_sem_resultados():
    motor = base_documentos_semente()
    assert motor.pesquisar("zzzqqqxxx", k=3) == []


def test_tokenizar_remove_acentos_e_stopwords():
    toks = tokenizar("A densidade de plantação em hectares")
    assert "densidade" in toks
    assert "plantação".replace("ç", "c").replace("ã", "a") in "".join(toks) or "plantacao" in toks
    assert "a" not in toks
    assert "em" not in toks
