"""Testes da secção Ferramentas de Cálculo da interface Gradio."""

from agroia.calc import listar_calculadoras
from agroia.ui.app import atualizar_calculadora, create_app, executar_calculo


class _FakeDataFrame:
    """Imita a interface mínima de pandas.DataFrame devolvida pelo gr.Dataframe."""

    def __init__(self, rows):
        self._rows = rows

    @property
    def iloc(self):
        return self._rows

    @property
    def values(self):
        return self

    def tolist(self):
        return self._rows


def test_todas_calculadoras_funcionam_com_lista_e_dataframe():
    for calc in listar_calculadoras():
        desc, linhas, res_inicial, erro_inicial = atualizar_calculadora(calc.nome)
        assert calc.titulo in desc
        assert len(linhas) == len(calc.campos)
        assert res_inicial == ""
        assert erro_inicial == ""

        md_lista, erro_lista = executar_calculo(calc.nome, linhas)
        assert erro_lista == "", f"{calc.nome} falhou com lista: {erro_lista}"
        assert md_lista, f"{calc.nome} não devolveu resultado"

        md_df, erro_df = executar_calculo(calc.nome, _FakeDataFrame(linhas))
        assert erro_df == "", f"{calc.nome} falhou com DataFrame: {erro_df}"
        assert md_df == md_lista


def test_calculo_valor_invalido():
    _, linhas, _, _ = atualizar_calculadora("densidade_plantacao")
    linhas[0][3] = "abc"
    md, erro = executar_calculo("densidade_plantacao", linhas)
    assert md == ""
    assert "Valor inválido" in erro


def test_calculo_com_virgula_decimal():
    _, linhas, _, _ = atualizar_calculadora("densidade_plantacao")
    linhas[0][3] = "0,8"
    linhas[1][3] = "0,25"
    md, erro = executar_calculo("densidade_plantacao", linhas)
    assert erro == ""
    assert "50000" in md


def test_create_app_monta_interface():
    app = create_app()
    assert app is not None
