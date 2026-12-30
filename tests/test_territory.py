"""Testes da base territorial de Angola."""

from agroia.territory.angola import (
    PROVINCIAS,
    listar_provincias,
    obter_provincia,
    validar_provincias,
)


def test_existem_21_provincias():
    assert len(PROVINCIAS) == 21
    assert len(set(p.nome for p in PROVINCIAS)) == 21
    assert len(listar_provincias()) == 21


def test_capitais_oficiais():
    esperadas = {
        "Cabinda": "Cabinda", "Zaire": "Mbanza Kongo", "Uíge": "Uíge",
        "Icolo e Bengo": "Catete", "Cuanza-Sul": "Sumbe", "Lunda-Norte": "Dundo",
        "Lunda-Sul": "Saurimo", "Moxico Leste": "Cazombo", "Bié": "Cuito",
        "Huambo": "Huambo", "Benguela": "Benguela", "Namibe": "Moçâmedes",
        "Huíla": "Lubango", "Cubango": "Menongue", "Cuando": "Mavinga",
    }
    por_nome = {p.nome: p.capital for p in PROVINCIAS}
    for provincia, capital in esperadas.items():
        assert capital in por_nome[provincia]


def test_procura_por_nome_e_capital():
    assert obter_provincia("Luanda").nome == "Luanda"
    assert obter_provincia("Caxito").nome == "Bengo"
    assert obter_provincia("Mavinga").nome == "Cuando"
    assert obter_provincia("menongue").nome == "Cubango"
    assert obter_provincia("Inexistente") is None


def test_integridade():
    assert validar_provincias() == []


def test_confianca_dados_clima():
    for p in PROVINCIAS:
        assert p.confianca == "a_validar"
        assert p.fonte
        assert p.precipitacao_anual_mm[0] <= p.precipitacao_anual_mm[1]
