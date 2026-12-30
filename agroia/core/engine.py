"""Motor principal da AgroIA Angola.

Orquestra: sessão/contexto → classificação de intenção (5 categorias) →
encaminhamento rigoroso (pergunta informativa, investigação, diagnóstico,
recomendação técnica ou cálculo agronómico explícito) → biblioteca/território →
resposta auditável com nível de confiança e fontes.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

from agroia.calc import calcular
from agroia.core.reasoning import construir_rastreio, perguntas_esclarecimento
from agroia.core.sessao import GestorSessoes, Sessao
from agroia.knowledge.retriever import MotorConhecimento, base_documentos_semente
from agroia.models.llm import ProvedorLLM, ProvedorOffline, obter_provedor
from agroia.models.schemas import Fonte, Resposta
from agroia.territory.angola import PROVINCIAS, Provincia, obter_provincia

# --------------------------------------------------------------- categorias --
CATEGORIAS_INTENCAO: dict[str, str] = {
    "pergunta_informativa": "PERGUNTA INFORMATIVA",
    "investigacao": "INVESTIGAÇÃO",
    "diagnostico_agronomico": "DIAGNÓSTICO AGRONÓMICO",
    "recomendacao_tecnica": "RECOMENDAÇÃO TÉCNICA",
    "calculo_agronomico": "CÁLCULO AGRONÓMICO",
    "saudacao": "SAUDAÇÃO",
}

_SAUDACOES = (
    "ola", "bom dia", "boa tarde", "boa noite", "quem es", "quem e",
    "o que e a agroia", "obrigado", "obrigada",
)
# Correspondência por palavra inteira: evita que "ola" case com "Angola".
_RE_SAUDACAO = re.compile(r"\b(?:" + "|".join(re.escape(s) for s in _SAUDACOES) + r")\b")

_CALCULO = (
    "densidade", "espaçamento", "sementes", "germina", "adubo",
    "fertilizante", "calagem", "calcário", "calcrio", "rega", "irrig", "evapotranspir",
    "balanço hídrico", "balanco hidrico", "produtividade", "rendimento", "perda",
    "perdas", "margem", "ponto de equilíbrio", "ponto de equilibrio", "custo",
    "convers", "hectare", "kg/ha", "t/ha", "quantas plantas",
)

_RE_PEDIDO_CALCULO_EXPLICITO = re.compile(
    r"\b("
    r"calcul[ae]r?|calcula|calcule|calculo|"
    r"quantas plantas|quantos kg|quantos quilos|quantos litros|quantos sacos|"
    r"quanto de adubo|quanto de semente|quanto de agua|quanto preciso|"
    r"converter|converta|conversao de"
    r")\b"
)

_INVESTIGACAO = (
    "fontes oficiais", "fonte oficial", "dados oficiais", "dados climaticos",
    "temperatura media", "precipitacao", "disponibilidade hidrica",
    "estatisticas", "levantamento", "investiga", "pesquisa dados",
    "estudo de", "relatorio", "municipio", "municipios",
    "solos de", "solos do", "solos da", "clima de", "clima do", "clima da",
    "caracterizacao", "inventario", "referencias oficiais",
)

_RE_INVESTIGACAO_VERBO = re.compile(
    r"\b(apresenta|apresente|levanta|investiga|investigue|compila|enumera|lista os dados|mostra os dados|busca dados)\b"
)

_DIAGNOSTICO = (
    "praga", "pragas", "doença", "doenca", "mancha", "manchas", "folha", "folhas",
    "diagnóstico", "diagnostico", "morre", "morrendo", "murcha", "murchando",
    "lagarta", "fungo", "fungos", "bactér", "sintoma", "sintomas",
    "insecto", "inseto", "nematóide", "nematode", "infestante", "ervas daninhas",
    "clorose", "amarel", "podre", "podridao", "queima", "necrose",
)

_RE_RECOMENDACAO = re.compile(
    r"\b("
    r"recomend[ae]r?|recomenda|recomendacao|recomendacoes|"
    r"o que plantar|o que semear|que cultura|qual cultura|"
    r"como controlar|como tratar|como adubar|como regar|como melhorar|como corrigir|"
    r"plano de adubacao|plano de rega|plano de cultivo|maneio|manejo|"
    r"devo aplicar|posso aplicar|qual o melhor adubo|melhor estrategia"
    r")\b"
)


def _norm(texto: str) -> str:
    t = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


_CALCULO_N = tuple(_norm(k) for k in _CALCULO)
_INVESTIGACAO_N = tuple(_norm(k) for k in _INVESTIGACAO)
_DIAGNOSTICO_N = tuple(_norm(k) for k in _DIAGNOSTICO)


# ---------------------------------------------------------------- parsing ---
_RE_NUMERO = re.compile(r"\d{1,3}(?:[ \u00a0]\d{3})+(?:,\d+)?|\d+(?:[.,]\d+)?")


def _numeros(texto: str) -> list[float]:
    """Extrai números. Aceita separador de milhares com espaço («4 000» → 4000).
    Vírgula é decimal; ponto é decimal (convenção usada nesta versão)."""
    valores = []
    for x in _RE_NUMERO.findall(texto):
        limpo = x.replace(" ", "").replace("\u00a0", "").replace(",", ".")
        valores.append(float(limpo))
    return valores


@dataclass
class _CalculoDetectado:
    nome: str
    parametros: dict


def tentar_calculo(pergunta: str) -> _CalculoDetectado | None:
    """Extrai parâmetros de padrões comuns. Devolve None quando não é seguro adivinhar."""
    n = _norm(pergunta)
    nums = _numeros(pergunta)

    if ("densidade" in n or "espacamento" in n) and len(nums) >= 2:
        m_linha = re.search(r"(\d+(?:[.,]\d+)?)\s*m?\s*entre\s+linhas", pergunta, re.IGNORECASE)
        m_planta = re.search(r"(\d+(?:[.,]\d+)?)\s*m?\s*entre\s+(?:as\s+)?plantas", pergunta, re.IGNORECASE)
        if m_linha and m_planta:
            return _CalculoDetectado("densidade_plantacao", {
                "espacamento_linha_m": float(m_linha.group(1).replace(",", ".")),
                "espacamento_planta_m": float(m_planta.group(1).replace(",", ".")),
            })
        m = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:m|metros)?\s*[x×]\s*(\d+(?:[.,]\d+)?)", pergunta)
        if m:
            return _CalculoDetectado("densidade_plantacao", {
                "espacamento_linha_m": float(m.group(1).replace(",", ".")),
                "espacamento_planta_m": float(m.group(2).replace(",", ".")),
            })
        # Sem «A × B» explícito a ordem é ambígua (linha vs. planta): não calcular.
        return None

    if ("produtividade" in n or "rendimento" in n) and re.search(r"\bha\b|hectare", n) and len(nums) >= 2:
        return _CalculoDetectado("produtividade", {
            "producao_total_kg": nums[0], "area_ha": nums[1],
        })

    # Margem bruta só com receita total rotulada; preço unitário × quantidade é ambíguo aqui.
    if "margem" in n and re.search(r"receita (total )?de", n) and "custo" in n:
        m_rec = re.search(r"receita (?:total )?de\s*([\d\s.,]+)", pergunta, re.IGNORECASE)
        m_cus = re.search(r"custos? (?:totais? )?de\s*([\d\s.,]+)", pergunta, re.IGNORECASE)
        if m_rec and m_cus:
            return _CalculoDetectado("margem_bruta", {
                "receita_total": _numeros(m_rec.group(1))[0],
                "custos_totais": _numeros(m_cus.group(1))[0],
            })
        return None

    if "precipita" in n and ("eto" in n or "evapotranspir" in n) and len(nums) >= 2:
        return _CalculoDetectado("balanco_hidrico", {
            "precipitacao_mm": nums[0], "eto_mm": nums[1],
        })

    if "eto" in n and "kc" in n and len(nums) >= 2:
        return _CalculoDetectado("etc", {"et0_mm": nums[0], "kc": nums[1]})

    return None


def _detetar_provincia_no_texto(texto: str) -> Provincia | None:
    """Identifica uma província angolana mencionada na mensagem (se existir)."""
    n = _norm(texto)
    # Ordena por comprimento decrescente para evitar que 'Bengo' case antes de 'Icolo e Bengo'
    for prov in sorted(PROVINCIAS, key=lambda p: len(p.nome), reverse=True):
        if re.search(rf"\b{re.escape(_norm(prov.nome))}\b", n):
            return prov
    return None


def classificar_intencao(pergunta: str) -> str:
    """Classifica a intenção da mensagem numa das 5 categorias agronómicas (ou saudação).

    Regras:
    - CÁLCULO AGRONÓMICO só é activado quando existe pedido explícito de cálculo
      ou parâmetros numéricos inequívocos de uma calculadora.
    - Nunca interpreta automaticamente uma pergunta agronómica ou investigação
      como pedido de cálculo.
    """
    n = _norm(pergunta)

    # 1. Saudação curta (sem conteúdo técnico/investigativo)
    if (
        _RE_SAUDACAO.search(n)
        and len(n) < 60
        and not any(k in n for k in _INVESTIGACAO_N)
        and not any(k in n for k in _DIAGNOSTICO_N)
        and not _RE_PEDIDO_CALCULO_EXPLICITO.search(n)
    ):
        return "saudacao"

    # 2. Cálculo agronómico — apenas com pedido explícito ou parâmetros inequívocos
    if tentar_calculo(pergunta) is not None:
        return "calculo_agronomico"
    if _RE_PEDIDO_CALCULO_EXPLICITO.search(n) and any(k in n for k in _CALCULO_N):
        return "calculo_agronomico"

    # 3. Investigação — pedido de dados verificáveis, clima, solos, recursos hídricos, fontes oficiais
    if any(k in n for k in _INVESTIGACAO_N) or (
        _RE_INVESTIGACAO_VERBO.search(n) and ("fonte" in n or "dados" in n or _detetar_provincia_no_texto(pergunta) is not None)
    ):
        return "investigacao"

    # 4. Diagnóstico agronómico — sintomas, pragas, doenças
    if any(k in n for k in _DIAGNOSTICO_N):
        return "diagnostico_agronomico"

    # 5. Recomendação técnica — avaliação de condições e plano/sugestão fundamentada
    if _RE_RECOMENDACAO.search(n):
        return "recomendacao_tecnica"

    # 6. Pergunta informativa (conhecimento técnico directo)
    return "pergunta_informativa"


# ------------------------------------------------------------------ motor ---
class MotorAgroIA:
    """Fronteira única entre a interface e as capacidades da plataforma."""

    def __init__(
        self,
        provedor: ProvedorLLM | None = None,
        conhecimento: MotorConhecimento | None = None,
    ) -> None:
        self.provedor = provedor or obter_provedor()
        self.conhecimento = conhecimento or base_documentos_semente()
        self.sessoes = GestorSessoes()

    # -- utilitários -------------------------------------------------------
    def _fontes(self, resultados: list[tuple]) -> list[Fonte]:
        fontes: list[Fonte] = []
        vistos: set[str] = set()
        for meta, _seg, _score in resultados:
            if meta.id in vistos:
                continue
            vistos.add(meta.id)
            fontes.append(Fonte(
                titulo=meta.titulo,
                autor=meta.autor,
                instituicao=meta.instituicao,
                ano=meta.ano,
                licenca=meta.licenca,
                confiabilidade=meta.nivel_confiabilidade,
            ))
        return fontes

    def _contexto(self, pergunta: str, k: int = 3) -> list[tuple]:
        return self.conhecimento.pesquisar(pergunta, k=k)

    def _construir_mensagens_llm(
        self,
        pergunta: str,
        intencao: str,
        provincia: str | None = None,
        cultura: str | None = None,
        fase: str | None = None,
        perfil: str | None = None,
        sessao: Sessao | None = None,
        instrucoes_extra: str = "",
    ) -> list[dict[str, str]]:
        categoria_label = CATEGORIAS_INTENCAO.get(intencao, intencao.upper())
        detalhes = []
        if provincia:
            detalhes.append(f"Província: {provincia}")
        if cultura:
            detalhes.append(f"Cultura: {cultura}")
        if fase:
            detalhes.append(f"Fase fenológica: {fase}")
        if perfil:
            detalhes.append(f"Perfil do utilizador: {perfil}")

        regras = (
            f"És a AgroIA Angola, assistente técnica para a agricultura angolana. "
            f"Categoria deste pedido: {categoria_label}. "
            "Responde em português e exactamente ao que foi solicitado. "
            "REGRAS OBRIGATÓRIAS: nunca inventes dados numéricos, médias mensais, referências, "
            "municípios ou resultados; quando não possuíres dados verificados no contexto fornecido, "
            "declara explicitamente essa limitação e indica quais fontes oficiais são necessárias "
            "(ex.: INAMET, MINADER, IIA, DNA/MINEA, INE); não substituas a pergunta original por "
            "pedidos de esclarecimento desnecessários."
        )
        if detalhes:
            regras += " Contexto da exploração: " + "; ".join(detalhes) + "."
        if instrucoes_extra:
            regras += " " + instrucoes_extra

        mensagens: list[dict[str, str]] = [{"papel": "system", "conteudo": regras}]

        # Preserva contexto das mensagens anteriores da sessão (excluindo a mensagem actual já registada)
        if sessao and len(sessao.historico) > 1:
            anteriores = sessao.historico[:-1][-6:]
            for item in anteriores:
                papel = item.get("papel", "user")
                conteudo = item.get("conteudo", "")
                if conteudo:
                    mensagens.append({"papel": papel, "conteudo": conteudo})

        mensagens.append({"papel": "user", "conteudo": pergunta})
        return mensagens

    def _gerar_com_provedor(
        self,
        mensagens: list[dict[str, str]],
        contexto: list[str] | None = None,
    ) -> tuple[str, bool]:
        try:
            return self.provedor.gerar(mensagens, contexto=contexto), False
        except RuntimeError as exc:
            return f"Não foi possível obter resposta do modelo de IA: {exc}", True

    # -- API principal -----------------------------------------------------
    def responder(
        self,
        pergunta: str,
        provincia: str | None = None,
        cultura: str | None = None,
        fase: str | None = None,
        perfil: str | None = None,
        sessao_id: str | None = None,
    ) -> Resposta:
        sessao = self.sessoes.obter(sessao_id)
        prov_texto = _detetar_provincia_no_texto(pergunta)
        if provincia:
            p = obter_provincia(provincia)
            sessao.provincia = p.nome if p else provincia
        elif prov_texto:
            sessao.provincia = prov_texto.nome
        if cultura:
            sessao.cultura = cultura
        if fase:
            sessao.fase_fenologica = fase
        if perfil:
            sessao.perfil = perfil

        provincia = provincia or (prov_texto.nome if prov_texto else None) or sessao.provincia
        cultura = cultura or sessao.cultura
        fase = fase or sessao.fase_fenologica
        perfil = perfil or sessao.perfil

        sessao.registrar("user", pergunta)
        intencao = classificar_intencao(pergunta)

        if intencao == "saudacao":
            resposta = self._responder_saudacao()
        elif intencao == "calculo_agronomico":
            resposta = self._responder_calculo(pergunta)
        elif intencao == "investigacao":
            resposta = self._responder_investigacao(pergunta, provincia, cultura, fase, perfil, sessao)
        elif intencao == "diagnostico_agronomico":
            resposta = self._responder_diagnostico(pergunta, provincia, cultura, fase, perfil, sessao)
        elif intencao == "recomendacao_tecnica":
            resposta = self._responder_recomendacao(pergunta, provincia, cultura, fase, perfil, sessao)
        else:
            resposta = self._responder_pergunta_informativa(pergunta, provincia, cultura, fase, perfil, sessao)

        resposta.intencao = intencao
        sessao.registrar("assistant", resposta.texto[:500])
        return resposta

    def _responder_saudacao(self) -> Resposta:
        return Resposta(
            texto=(
                "Olá! Sou a **AgroIA Angola** — assistente de inteligência artificial para a "
                "agricultura angolana. Posso ajudar com:\n"
                "- **Perguntas informativas** sobre agronomia e culturas;\n"
                "- **Investigação** de dados territoriais e fontes oficiais;\n"
                "- **Diagnósticos agronómicos** (com incerteza explícita);\n"
                "- **Recomendações técnicas** fundamentadas;\n"
                "- **Cálculos agronómicos** quando solicitados explicitamente.\n\n"
                f"Estado actual do modelo: **{self.provedor.descricao()}**.\n"
                "Para resultados mais completos, indique a **província** e a **cultura**."
            ),
            tipo="conversa",
            intencao="saudacao",
            confianca="confirmado",
            avisos=["As recomendações devem ser validadas por um técnico agrário."],
        )

    def _responder_calculo(self, pergunta: str) -> Resposta:
        detectado = tentar_calculo(pergunta)
        if detectado is None:
            return Resposta(
                texto=(
                    "Detectei um pedido explícito de **cálculo agronómico**, mas faltam parâmetros "
                    "numéricos inequívocos. Podes usar o separador **Cálculos** ou indicar os valores "
                    "explicitamente (ex.: «densidade com espaçamento 0,8 m × 0,25 m»)."
                ),
                tipo="conversa",
                intencao="calculo_agronomico",
                confianca="insuficiente",
                perguntas_esclarecimento=[
                    "Que cálculo pretende (densidade, sementes, adubo, rega, produtividade, custos)?",
                    "Quais são os valores de entrada e as respectivas unidades?",
                ],
                avisos=["Não executo um cálculo com parâmetros ambíguos para evitar resultados errados."],
            )
        try:
            resultado = calcular(detectado.nome, **detectado.parametros)
        except (ValueError, KeyError) as exc:
            return Resposta(
                texto=f"Não foi possível concluir o cálculo: {exc}",
                tipo="erro",
                intencao="calculo_agronomico",
                confianca="insuficiente",
                avisos=["Verifique se os valores são válidos e as unidades correctas."],
            )
        return Resposta(
            texto=(
                f"Calculei **{resultado.nome}** com os valores indicados. O resultado é determinístico "
                "e auditável (fórmula e substituição apresentadas em baixo)."
            ),
            tipo="calculo",
            intencao="calculo_agronomico",
            confianca="confirmado",
            calculo=resultado,
        )

    def _responder_investigacao(
        self,
        pergunta: str,
        provincia: str | None,
        cultura: str | None,
        fase: str | None,
        perfil: str | None,
        sessao: Sessao,
    ) -> Resposta:
        resultados = self._contexto(pergunta, k=4)
        contexto = [f"{meta.titulo} — {seg}" for meta, seg, _ in resultados]
        prov_obj = obter_provincia(provincia) if provincia else None
        if prov_obj:
            contexto.insert(0, f"Base Territorial AgroIA (nível provincial, estimativas a validar) — {prov_obj.resumo()}")

        eh_offline = isinstance(self.provedor, ProvedorOffline)
        fontes_oficiais_recomendadas = (
            "- **INAMET** (Instituto Nacional de Meteorologia e Geofísica): séries históricas de temperatura média mensal e precipitação por estação.\n"
            "- **IIA** (Instituto de Investigação Agronómica) / **MINADER**: cartas de solos, textura, pH e fertilidade local.\n"
            "- **DNA / MINEA** (Direcção Nacional de Águas) e **GABHIC**: disponibilidade hídrica, caudais fluviais e balanço hidrográfico municipal.\n"
            "- **INE / IDA**: estatísticas agrárias e caracterização municipal oficial."
        )

        if eh_offline:
            partes = [
                "**Classificação:** INVESTIGAÇÃO (pesquisa de dados e fontes verificáveis).",
                "",
                "**Limitação de dados declarada:** a base local da AgroIA não dispõe de séries climáticas "
                "mensais nem de dados laboratoriais ou hidrológicos detalhados ao nível municipal. "
                "Para evitar inventar valores, apresento apenas os registos de referência existentes e as fontes oficiais necessárias.",
            ]
            if prov_obj:
                partes += ["", "### Referência provincial disponível (estimativas a validar)", prov_obj.resumo()]
            if resultados:
                partes += ["", "### Trechos relevantes na biblioteca local"]
                partes += [f"- **{meta.titulo}**: {seg}" for meta, seg, _ in resultados[:3]]
            partes += ["", "### Fontes oficiais necessárias para confirmação", fontes_oficiais_recomendadas]
            texto_final = "\n".join(partes)
            houve_erro = False
        else:
            instrucoes = (
                "Este é um pedido de INVESTIGAÇÃO. "
                "1) Apresenta apenas os dados verificáveis que constam no contexto fornecido (identificando claramente quando são estimativas provinciais a validar). "
                "2) Declara explicitamente quais dados pedidos NÃO existem na base (por exemplo: séries mensais detalhadas, dados específicos de um município, análises de solo locais ou disponibilidade hídrica medida) — NUNCA inventes tabelas mensais nem números sem fonte. "
                "3) Indica claramente as fontes oficiais necessárias (INAMET, IIA/MINADER, DNA/MINEA, INE) para obter os dados oficiais em falta. "
                "4) Não peças parâmetros numéricos nem redirecciones para calculadoras."
            )
            mensagens = self._construir_mensagens_llm(
                pergunta,
                intencao="investigacao",
                provincia=provincia,
                cultura=cultura,
                fase=fase,
                perfil=perfil,
                sessao=sessao,
                instrucoes_extra=instrucoes,
            )
            texto_final, houve_erro = self._gerar_com_provedor(mensagens, contexto=contexto)

        avisos = [
            "Dados ao nível municipal e séries mensais exigem validação directa nas instituições oficiais (INAMET, MINADER/IIA, DNA/MINEA).",
        ]
        if prov_obj:
            avisos.append(f"Os valores climáticos de {prov_obj.nome} na base AgroIA são estimativas provinciais a validar.")

        return Resposta(
            texto=texto_final,
            tipo="erro" if houve_erro else "investigacao",
            intencao="investigacao",
            confianca="insuficiente",
            fontes=self._fontes(resultados),
            avisos=avisos,
        )

    def _responder_diagnostico(
        self,
        pergunta: str,
        provincia: str | None,
        cultura: str | None,
        fase: str | None,
        perfil: str | None,
        sessao: Sessao,
    ) -> Resposta:
        rastreio = construir_rastreio(pergunta, provincia, cultura, fase)
        resultados = self._contexto(pergunta, k=3)
        contexto = [f"{meta.titulo} — {seg}" for meta, seg, _ in resultados]
        instrucoes = (
            "Este é um DIAGNÓSTICO AGRONÓMICO. Recolhe os dados necessários antes de concluir, "
            "apresenta apenas hipóteses fundamentadas (nunca certezas) e não prescrevas pesticidas "
            "sem recomendação de técnico responsável."
        )
        mensagens = self._construir_mensagens_llm(
            pergunta,
            intencao="diagnostico_agronomico",
            provincia=provincia,
            cultura=cultura,
            fase=fase,
            perfil=perfil,
            sessao=sessao,
            instrucoes_extra=instrucoes,
        )
        texto_modelo, houve_erro = self._gerar_com_provedor(mensagens, contexto=contexto)
        eh_offline = isinstance(self.provedor, ProvedorOffline)

        introducao = (
            "**Nota de rigor:** um diagnóstico agronómico fiável exige observação presencial e, "
            "muitas vezes, análise laboratorial. Sem esses elementos, não posso confirmar "
            "diagnósticos nem apresentar hipóteses como certezas."
        )
        return Resposta(
            texto=f"{introducao}\n\n{texto_modelo}",
            tipo="erro" if houve_erro else "diagnostico",
            intencao="diagnostico_agronomico",
            confianca="insuficiente" if (eh_offline or houve_erro) else "provavel",
            rastreio=rastreio,
            fontes=self._fontes(resultados),
            perguntas_esclarecimento=perguntas_esclarecimento(rastreio),
            avisos=[
                "Não aplique produtos fitofarmacêuticos sem recomendação de um técnico e respeito pelo intervalo de segurança.",
                "Uma fotografia, por si só, não confirma um diagnóstico.",
                "Procure o técnico do município ou do IDA para validação presencial.",
            ],
        )

    def _responder_recomendacao(
        self,
        pergunta: str,
        provincia: str | None,
        cultura: str | None,
        fase: str | None,
        perfil: str | None,
        sessao: Sessao,
    ) -> Resposta:
        resultados = self._contexto(pergunta, k=4)
        contexto = [f"{meta.titulo} — {seg}" for meta, seg, _ in resultados]
        prov_obj = obter_provincia(provincia) if provincia else None
        if prov_obj:
            contexto.insert(0, f"Base Territorial AgroIA (estimativas a validar) — {prov_obj.resumo()}")

        instrucoes = (
            "Este é um pedido de RECOMENDAÇÃO TÉCNICA. Avalia as condições conhecidas da exploração "
            "(província, cultura, fase fenológica, perfil) e apresenta recomendações práticas fundamentadas, "
            "declarando claramente quaisquer pressupostos ou dados locais em falta (como análise de solo)."
        )
        mensagens = self._construir_mensagens_llm(
            pergunta,
            intencao="recomendacao_tecnica",
            provincia=provincia,
            cultura=cultura,
            fase=fase,
            perfil=perfil,
            sessao=sessao,
            instrucoes_extra=instrucoes,
        )
        texto_modelo, houve_erro = self._gerar_com_provedor(mensagens, contexto=contexto)
        eh_offline = isinstance(self.provedor, ProvedorOffline)
        avisos = ["Recomendações técnicas gerais devem ser ajustadas à análise de solo e validadas por um técnico local."]
        if prov_obj:
            avisos.append(f"Os valores climáticos de {prov_obj.nome} são estimativas a validar com o INAMET.")

        return Resposta(
            texto=texto_modelo,
            tipo="erro" if houve_erro else "recomendacao",
            intencao="recomendacao_tecnica",
            confianca="insuficiente" if (eh_offline or houve_erro) else "provavel",
            fontes=self._fontes(resultados),
            avisos=avisos,
        )

    def _responder_pergunta_informativa(
        self,
        pergunta: str,
        provincia: str | None,
        cultura: str | None,
        fase: str | None,
        perfil: str | None,
        sessao: Sessao,
    ) -> Resposta:
        resultados = self._contexto(pergunta, k=3)
        eh_offline = isinstance(self.provedor, ProvedorOffline)
        if resultados or not eh_offline:
            contexto = [f"{meta.titulo} — {seg}" for meta, seg, _ in resultados]
            prov_obj = obter_provincia(provincia) if provincia else None
            if prov_obj:
                contexto.append(f"Referência provincial ({prov_obj.nome}, a validar) — {prov_obj.resumo()}")
            mensagens = self._construir_mensagens_llm(
                pergunta,
                intencao="pergunta_informativa",
                provincia=provincia,
                cultura=cultura,
                fase=fase,
                perfil=perfil,
                sessao=sessao,
                instrucoes_extra="Responde directamente com conhecimento técnico rigoroso e claro.",
            )
            texto_modelo, houve_erro = self._gerar_com_provedor(mensagens, contexto=contexto or None)
            avisos = ["Informação de carácter geral; validar com dados locais (INAMET, MINADER, técnicos)."]
            if prov_obj:
                avisos.append(f"Os valores climáticos de {prov_obj.nome} são estimativas a validar.")
            return Resposta(
                texto=texto_modelo,
                tipo="erro" if houve_erro else "conhecimento",
                intencao="pergunta_informativa",
                confianca="insuficiente" if (houve_erro or not resultados and eh_offline) else "provavel",
                fontes=self._fontes(resultados),
                avisos=avisos,
            )
        return Resposta(
            texto=(
                "Não encontrei documentos relevantes na biblioteca local actual para responder "
                "com dados verificados a essa pergunta (modo offline). Para confirmar esta informação, "
                "configure o modelo Gemini (`GEMINI_API_KEY`) ou consulte fontes oficiais (MINADER, IIA, INAMET)."
            ),
            tipo="conhecimento",
            intencao="pergunta_informativa",
            confianca="insuficiente",
        )

    # -- cálculo directo ---------------------------------------------------
    def calcular(self, nome: str, **parametros) -> Resposta:
        try:
            resultado = calcular(nome, **parametros)
        except KeyError as exc:
            return Resposta(texto=f"Calculadora desconhecida: {exc}", tipo="erro", intencao="calculo_agronomico", confianca="insuficiente")
        except ValueError as exc:
            return Resposta(texto=f"Parâmetros inválidos: {exc}", tipo="erro", intencao="calculo_agronomico", confianca="insuficiente")
        return Resposta(
            texto=f"Resultado de **{resultado.nome}**.",
            tipo="calculo",
            intencao="calculo_agronomico",
            confianca="confirmado",
            calculo=resultado,
        )

    def descricao_provedor(self) -> str:
        return self.provedor.descricao()


__all__ = [
    "CATEGORIAS_INTENCAO",
    "MotorAgroIA",
    "classificar_intencao",
    "tentar_calculo",
]
