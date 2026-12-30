"""Interface web da AgroIA Angola — protótipo Gradio (secção 5.4 e 10).

Funcionalidades:
- Assistente conversacional (com província, cultura, fase e perfil);
- Ferramentas de cálculo agronómico (resultados auditáveis);
- Consulta territorial (21 províncias);
- Pesquisa na biblioteca de conhecimento;
- Página «Sobre» com estado do sistema e limitações.

A interface usa apenas estilos inline, para funcionar no preview sem rede.
"""

from __future__ import annotations

import os

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mpl")

import gradio as gr

from agroia.calc import calcular, listar_calculadoras, obter_calculadora
from agroia.config import settings
from agroia.core.engine import MotorAgroIA, classificar_intencao
from agroia.core.reasoning import FASES_FENOLOGICAS, PERFIS
from agroia.territory.angola import listar_provincias, obter_provincia

MOTOR = MotorAgroIA()

LOGO_SVG = """
<svg width="46" height="46" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
  <circle cx="32" cy="32" r="30" fill="#ffffff" opacity="0.16"/>
  <path d="M32 10 C19 19 15 31 32 52 C49 31 45 19 32 10 Z" fill="#b7e4a8"/>
  <path d="M32 17 L32 47 M32 27 L25 22 M32 27 L39 22 M32 37 L26 32 M32 37 L38 32"
        stroke="#0b5d3b" stroke-width="2" stroke-linecap="round" fill="none"/>
</svg>
"""

CABECALHO = f"""
<div style="display:flex;align-items:center;gap:14px;padding:16px 18px;
            background:linear-gradient(90deg,#0b5d3b,#12835a);color:#fff;border-radius:12px;">
  {LOGO_SVG}
  <div>
    <div style="font-size:22px;font-weight:700;letter-spacing:.2px;">AgroIA Angola</div>
    <div style="font-size:13px;opacity:.92;">Inteligência Artificial ao Serviço da Agricultura Angolana</div>
    <div style="font-size:12px;opacity:.8;margin-top:4px;">Protótipo v0.1 · {MOTOR.descricao_provedor()}</div>
  </div>
</div>
"""

SELETORES = ["Nenhuma"] + listar_provincias()
FASES = ["Não indicada"] + list(FASES_FENOLOGICAS)
PERFIS_OPCOES = list(PERFIS)


def _selector(valor: str | None, opcoes: list[str]) -> str:
    return valor if valor in opcoes else opcoes[0]


# ------------------------------------------------------------------ chat ----
def enviar(mensagem: str, historico: list, provincia: str, cultura: str, fase: str, perfil: str, sessao_id: str):
    if not mensagem or not mensagem.strip():
        return historico, "", sessao_id
    resp = MOTOR.responder(
        mensagem,
        provincia=None if provincia == "Nenhuma" else provincia,
        cultura=None if cultura == "Nenhuma" else cultura,
        fase=None if fase == "Não indicada" else fase,
        perfil=perfil,
        sessao_id=sessao_id,
    )
    historico = list(historico or [])
    historico.append({"role": "user", "content": mensagem})
    historico.append({"role": "assistant", "content": resp.to_markdown()})
    return historico, "", sessao_id


def limpar_chat(sessao_id: str):
    MOTOR.sessoes.limpar(sessao_id)
    novo = MOTOR.sessoes.obter().id
    return [], novo


# ------------------------------------------------------------- calculos ----
def _linhas_calculadora(nome: str):
    c = obter_calculadora(nome)
    linhas = []
    for campo in c.campos:
        default = campo.default
        if default is None and campo.opcoes:
            default = campo.opcoes[0]
        descricao = campo.descricao or ""
        if not descricao and campo.opcoes:
            descricao = "Opções: " + ", ".join(campo.opcoes)
        linhas.append([
            campo.rotulo,
            campo.unidade or "—",
            descricao,
            "" if default is None else str(default),
        ])
    return linhas


def _extrair_linhas_tabela(df) -> list[list]:
    """Normaliza o retorno de gr.Dataframe (list, numpy array ou pandas DataFrame)."""
    if df is None:
        return []
    if hasattr(df, "values") and hasattr(df, "iloc"):
        # pandas.DataFrame
        return df.values.tolist()
    if hasattr(df, "tolist"):
        # numpy.ndarray
        return df.tolist()
    return list(df)


def atualizar_calculadora(nome: str):
    c = obter_calculadora(nome)
    descricao = f"**{c.titulo}** — {c.descricao}\n\nPreencha os valores e prima **Calcular**."
    return descricao, _linhas_calculadora(nome), "", ""


def executar_calculo(nome: str, df):
    c = obter_calculadora(nome)
    linhas = _extrair_linhas_tabela(df)
    parametros: dict = {}
    em_falta: list[str] = []
    for i, campo in enumerate(c.campos):
        valor = ""
        if i < len(linhas):
            linha = linhas[i]
            valor = linha[3] if len(linha) > 3 else ""
        if valor is None or str(valor).strip() in ("", "nan", "NaN", "None"):
            if campo.default is not None:
                parametros[campo.nome] = campo.default
            elif campo.obrigatorio:
                em_falta.append(campo.rotulo)
            continue
        texto = str(valor).strip().replace(",", ".")
        try:
            if campo.tipo == "int":
                parametros[campo.nome] = int(float(texto))
            elif campo.tipo == "float":
                parametros[campo.nome] = float(texto)
            else:
                parametros[campo.nome] = str(valor).strip()
        except ValueError:
            return "", f"**Valor inválido** em «{campo.rotulo}»: **{valor}**."
    if em_falta:
        return "", "**Parâmetros em falta:** " + ", ".join(f"**{f}**" for f in em_falta)
    try:
        res = calcular(nome, **parametros)
        return res.to_markdown(), ""
    except Exception as exc:  # noqa: BLE001 - mostrar erro na interface
        return "", f"**Erro no cálculo:** {exc}"


# ------------------------------------------------------------ territorio ----
def mostrar_territorio(nome: str):
    p = obter_provincia(nome)
    if p is None:
        return "Província não encontrada."
    return p.resumo()


# ------------------------------------------------------------- biblioteca ---
def pesquisar_biblioteca(consulta: str):
    resultados = MOTOR.conhecimento.pesquisar(consulta, k=5)
    if not resultados:
        return "Sem resultados na biblioteca actual."
    partes = []
    for meta, seg, score in resultados:
        partes.append(
            f"### {meta.titulo}\n\n{seg}\n\n"
            f"*Fonte: {meta.origem} · Confiabilidade: {meta.nivel_confiabilidade} · Relevância: {score}*"
        )
    return "\n\n---\n\n".join(partes)


def listar_biblioteca():
    docs = MOTOR.conhecimento.listar_documentos()
    linhas = [
        f"- **{d.titulo}** — {d.area_cientifica} ({d.instituicao or d.autor}, {d.ano or 's/d'})"
        for d in docs
    ]
    return f"**{len(docs)} documentos na biblioteca-semente:**\n\n" + "\n".join(linhas)


# ------------------------------------------------------------------ app -----
def create_app() -> gr.Blocks:
    with gr.Blocks(title="AgroIA Angola") as app:
        gr.HTML(CABECALHO)
        sessao_id = gr.State(MOTOR.sessoes.obter().id)

        with gr.Tabs():
            # ---------------------------------------------------- assistente --
            with gr.Tab("Assistente"):
                gr.Markdown(
                    "Faça perguntas agrícolas. Indique a **província** e a **cultura** para respostas "
                    "mais ajustadas. Os diagnósticos são sempre apresentados com nível de confiança."
                )
                with gr.Row():
                    with gr.Column(scale=1):
                        sel_provincia = gr.Dropdown(SELETORES, value="Nenhuma", label="Província")
                        sel_cultura = gr.Dropdown(
                            ["Nenhuma", "milho", "mandioca", "feijão", "café", "arroz", "batata",
                             "tomate", "banana", "cana-de-açúcar", "amendoim", "sorgo"],
                            value="Nenhuma", label="Cultura",
                        )
                        sel_fase = gr.Dropdown(FASES, value="Não indicada", label="Fase fenológica")
                        sel_perfil = gr.Dropdown(PERFIS_OPCOES, value="agricultor", label="Perfil")
                    with gr.Column(scale=3):
                        chat = gr.Chatbot(height=430, label="Conversa")
                        with gr.Row():
                            caixa = gr.Textbox(
                                placeholder="Ex.: «densidade de milho com espaçamento 0,8 m × 0,25 m»",
                                label="A sua pergunta", scale=5, lines=2,
                            )
                            enviar_btn = gr.Button("Enviar", variant="primary", scale=1)
                        limpar_btn = gr.Button("Limpar conversa", size="sm")

                gr.Markdown(
                    "⚠️ **Multimodalidade (fotografias e documentos)** — funcionalidade prevista para a "
                    "Fase 5; ainda não analisa imagens nem PDF."
                )

                enviar_btn.click(
                    enviar,
                    inputs=[caixa, chat, sel_provincia, sel_cultura, sel_fase, sel_perfil, sessao_id],
                    outputs=[chat, caixa, sessao_id],
                )
                caixa.submit(
                    enviar,
                    inputs=[caixa, chat, sel_provincia, sel_cultura, sel_fase, sel_perfil, sessao_id],
                    outputs=[chat, caixa, sessao_id],
                )
                limpar_btn.click(limpar_chat, inputs=[sessao_id], outputs=[chat, sessao_id])

            # ------------------------------------------------------ cálculos --
            with gr.Tab("Ferramentas de Cálculo"):
                gr.Markdown(
                    "Módulos independentes e testáveis. Cada resultado apresenta **fórmula, substituição, "
                    "unidades, pressupostos e limitações**."
                )
                nomes = [c.nome for c in listar_calculadoras()]
                sel_calc = gr.Dropdown(nomes, value=nomes[0], label="Calculadora")
                desc_calc = gr.Markdown()
                tabela = gr.Dataframe(
                    headers=["Parâmetro", "Unidade", "Descrição", "Valor"],
                    datatype="str",
                    type="array",
                    interactive=True,
                    row_count="dynamic",
                    column_count=4,
                    wrap=True,
                    label="Parâmetros",
                )
                calc_btn = gr.Button("Calcular", variant="primary")
                resultado_calc = gr.Markdown()
                erro_calc = gr.Markdown()

                sel_calc.change(
                    atualizar_calculadora,
                    inputs=[sel_calc],
                    outputs=[desc_calc, tabela, resultado_calc, erro_calc],
                )
                calc_btn.click(executar_calculo, inputs=[sel_calc, tabela], outputs=[resultado_calc, erro_calc])
                app.load(
                    atualizar_calculadora,
                    inputs=[sel_calc],
                    outputs=[desc_calc, tabela, resultado_calc, erro_calc],
                )

            # ---------------------------------------------------- território --
            with gr.Tab("Território"):
                gr.Markdown(
                    "As 21 províncias de Angola (Lei n.º 14/24, de 5 de Setembro). Os valores climáticos "
                    "são **estimativas de referência, a validar** com dados oficiais do INAMET/MINADER."
                )
                sel_territorio = gr.Dropdown(listar_provincias(), value=listar_provincias()[0], label="Província")
                texto_territorio = gr.Markdown()
                sel_territorio.change(mostrar_territorio, inputs=[sel_territorio], outputs=[texto_territorio])
                app.load(mostrar_territorio, inputs=[sel_territorio], outputs=[texto_territorio])

            # ----------------------------------------------------- biblioteca --
            with gr.Tab("Biblioteca"):
                gr.Markdown(
                    "Biblioteca agrícola digital. Pesquisa por relevância (BM25) sobre os documentos "
                    "indexados, com indicação da fonte e da confiabilidade."
                )
                consulta = gr.Textbox(label="Pesquisar", placeholder="Ex.: café, solos, época de sementeira")
                com_botao = gr.Button("Pesquisar", variant="primary")
                resultados_bib = gr.Markdown()
                com_botao.click(pesquisar_biblioteca, inputs=[consulta], outputs=[resultados_bib])
                consulta.submit(pesquisar_biblioteca, inputs=[consulta], outputs=[resultados_bib])
                listar_btn = gr.Button("Listar documentos")
                listar_btn.click(listar_biblioteca, outputs=[resultados_bib])
                app.load(listar_biblioteca, outputs=[resultados_bib])

            # --------------------------------------------------------- sobre --
            with gr.Tab("Sobre"):
                gr.Markdown(
                    f"""
### AgroIA Angola — v0.1.0

**Missão:** democratizar o acesso ao conhecimento agrícola e à assistência técnica
especializada, usando inteligência artificial para melhorar a produtividade, a
rentabilidade, a sustentabilidade e a competitividade da agricultura angolana.

**Estado do protótipo (v0.1)**
- ✅ Arquitectura modular (cálculo, conhecimento, raciocínio, território, interface);
- ✅ {len(listar_calculadoras())} ferramentas de cálculo agronómico, auditáveis e testadas;
- ✅ Base territorial com as 21 províncias (capitais oficiais) e clima estimado;
- ✅ Biblioteca-semente com {len(MOTOR.conhecimento)} documentos e pesquisa BM25;
- ✅ Motor de raciocínio com níveis de confiança e perguntas de esclarecimento;
- ✅ Interface Gradio com separador de cálculo, território e biblioteca;
- ✅ Suporte nativo ao modelo **Google Gemini** (`GEMINI_API_KEY`).

**A concluir**
- 🔲 Configurar `GEMINI_API_KEY` para activar respostas geradas pelo Gemini em produção;
- 🔲 Embeddings + FAISS (actual: BM25 leve);
- 🔲 Multimodalidade (imagens e documentos) — Fase 5;
- 🔲 Perfis de acesso, autenticação e monitorização — Fases 6–7;
- 🔲 Validação de campo com técnicos e produtores angolanos.

**Avisos de responsabilidade**
A AgroIA não substitui análises laboratoriais, técnicos especializados nem avaliações
presenciais. Nunca apresenta hipóteses como certezas. Em produtos fitofarmacêuticos,
a recomendação final é sempre do técnico responsável, respeitando a legislação angolana.
"""
                )

    return app


def main() -> None:
    from agroia.ui.web import run_web_server

    run_web_server()



