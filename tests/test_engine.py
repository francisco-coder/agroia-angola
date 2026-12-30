"""Testes do motor principal (intenção, cálculo, diagnóstico, conhecimento)."""

from agroia.config import Settings
from agroia.core.engine import MotorAgroIA, classificar_intencao, tentar_calculo
from agroia.models.llm import ProvedorGemini, ProvedorLLM, ProvedorOffline, _normalizar_papel, obter_provedor


def test_classificar_intencao():
    assert classificar_intencao("Olá, quem és?") == "saudacao"
    assert classificar_intencao("densidade de milho com espaçamento 0.8 x 0.25") == "calculo_agronomico"
    assert classificar_intencao("as folhas têm manchas") == "diagnostico_agronomico"
    assert classificar_intencao("época de sementeira do café") == "pergunta_informativa"
    assert classificar_intencao("Que cultura devo plantar no Huambo?") == "recomendacao_tecnica"
    assert (
        classificar_intencao(
            "Apresenta a temperatura média mensal, precipitação, solos e disponibilidade hídrica "
            "do município do Dande, no Bengo, com fontes oficiais."
        )
        == "investigacao"
    )


def test_aceitacao_dande_bengo_classificado_como_investigacao():
    pergunta = (
        "Apresenta a temperatura média mensal, precipitação, solos e disponibilidade hídrica "
        "do município do Dande, no Bengo, com fontes oficiais."
    )
    assert classificar_intencao(pergunta) == "investigacao"
    assert classificar_intencao(pergunta) != "calculo_agronomico"

    motor = MotorAgroIA()
    resp = motor.responder(pergunta, sessao_id="aceitacao-dande")
    assert resp.intencao == "investigacao"
    assert resp.tipo == "investigacao"
    assert resp.calculo is None
    assert not resp.perguntas_esclarecimento
    assert "INAMET" in resp.texto
    assert "Bengo" in resp.texto


def test_contexto_mensagens_anteriores_preservado():
    espiao = _ProvedorEspiao()
    motor = MotorAgroIA(provedor=espiao)
    motor.responder("O que é a cultura do café em Angola?", provincia="Uíge", sessao_id="ctx-hist")
    motor.responder("Que práticas recomendas para melhorar a produção?", sessao_id="ctx-hist")
    papeis = [m["papel"] for m in espiao.mensagens]
    assert papeis[0] == "system"
    assert "user" in papeis[1:-1]
    assert "assistant" in papeis[1:-1]
    assert espiao.mensagens[-1]["papel"] == "user"
    assert "Uíge" in espiao.mensagens[0]["conteudo"]


def test_provedor_offline():
    motor = MotorAgroIA()
    assert isinstance(motor.provedor, ProvedorOffline)
    assert "offline" in motor.provedor.descricao()


def test_provedor_gemini_quando_configurado():
    cfg = Settings(llm_provider="gemini", llm_model="gemini-2.5-flash", llm_api_key="chave-teste")
    provedor = obter_provedor(cfg)
    assert isinstance(provedor, ProvedorGemini)
    assert provedor.disponivel
    assert provedor.modelo == "gemini-2.5-flash"
    assert "generativelanguage.googleapis.com" in provedor.base_url
    assert "Gemini" in provedor.descricao()


def test_normalizar_papel_para_api():
    assert _normalizar_papel("utilizador") == "user"
    assert _normalizar_papel("assistente") == "assistant"
    assert _normalizar_papel("sistema") == "system"
    assert _normalizar_papel("user") == "user"
    assert _normalizar_papel("assistant") == "assistant"
    assert _normalizar_papel("system") == "system"


class _ProvedorEspiao(ProvedorLLM):
    def __init__(self, erro: RuntimeError | None = None):
        self.mensagens = []
        self.contexto = None
        self.erro = erro

    def gerar(self, mensagens, contexto=None):
        self.mensagens = mensagens
        self.contexto = contexto
        if self.erro:
            raise self.erro
        return "resposta-simulada"


def test_contexto_painel_lateral_enviado_ao_provedor():
    espiao = _ProvedorEspiao()
    motor = MotorAgroIA(provedor=espiao)
    r = motor.responder(
        "qual a época de sementeira do café",
        provincia="Huambo",
        cultura="café",
        fase="floração",
        perfil="técnico",
        sessao_id="painel1",
    )
    assert r.tipo == "conhecimento"
    sessao = motor.sessoes.obter("painel1")
    assert sessao.perfil == "técnico"
    assert espiao.mensagens[-1]["papel"] == "user"
    sistema = espiao.mensagens[0]["conteudo"]
    assert "Huambo" in sistema
    assert "café" in sistema
    assert "floração" in sistema
    assert "técnico" in sistema


def test_erro_provedor_devolve_resposta_erro():
    espiao = _ProvedorEspiao(erro=RuntimeError("Erro HTTP 400"))
    motor = MotorAgroIA(provedor=espiao)
    r = motor.responder("época de sementeira do café", sessao_id="erro1")
    assert r.tipo == "erro"
    assert r.confianca == "insuficiente"
    assert "Erro HTTP 400" in r.texto


def test_resposta_calculo():
    motor = MotorAgroIA()
    r = motor.responder("densidade de milho com espaçamento 0,8 x 0,25", sessao_id="t1")
    assert r.tipo == "calculo"
    assert r.confianca == "confirmado"
    assert r.calculo is not None
    assert r.calculo.resultado["densidade_planta_ha"] == 50000


def test_resposta_calculo_ambigua():
    motor = MotorAgroIA()
    r = motor.responder("quero calcular um adubo", sessao_id="t2")
    assert r.tipo == "conversa"
    assert r.confianca == "insuficiente"
    assert r.perguntas_esclarecimento


def test_resposta_diagnostico_incerteza():
    motor = MotorAgroIA()
    r = motor.responder("as folhas do meu café estão com manchas", provincia="Huambo", sessao_id="t3")
    assert r.tipo == "diagnostico"
    assert r.confianca == "insuficiente"
    assert r.rastreio is not None
    assert r.perguntas_esclarecimento
    assert any("fitofarmacêutico" in a for a in r.avisos)


def test_resposta_conhecimento():
    motor = MotorAgroIA()
    r = motor.responder("quantas províncias tem Angola", sessao_id="t4")
    assert r.tipo == "conhecimento"
    assert r.fontes


def test_sessao_preserva_contexto():
    motor = MotorAgroIA()
    r1 = motor.responder("densidade com espaçamento 0,8 x 0,25", provincia="Huambo", sessao_id="s1")
    assert r1.tipo == "calculo"
    sessao = motor.sessoes.obter("s1")
    assert sessao.provincia == "Huambo"


def test_calcular_direto():
    motor = MotorAgroIA()
    r = motor.calcular("produtividade", producao_total_kg=3000, area_ha=1)
    assert r.tipo == "calculo"
    assert r.calculo.resultado["produtividade_kg_ha"] == 3000


def test_calcular_erro():
    motor = MotorAgroIA()
    r = motor.calcular("produtividade", producao_total_kg=-5, area_ha=1)
    assert r.tipo == "erro"


def test_tentar_calculo_produtividade():
    d = tentar_calculo("qual a produtividade de 3000 kg em 1 ha")
    assert d is not None
    assert d.nome == "produtividade"
