"""Backend web FastAPI da AgroIA Angola com interface MD3 Expressive (Design System).

Serve o frontend adaptado do template ``jobseeker-app`` e expõe endpoints JSON
para o Assistente IA (Gemini), Ferramentas de Cálculo, Território e Biblioteca.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import uvicorn
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from agroia.calc import calcular, listar_calculadoras
from agroia.config import settings
from agroia.core.engine import CATEGORIAS_INTENCAO, MotorAgroIA
from agroia.core.reasoning import FASES_FENOLOGICAS, PERFIS
from agroia.territory.angola import PROVINCIAS

STATIC_DIR = Path(__file__).resolve().parent / "static"

CULTURAS_COMUNS = [
    "milho",
    "mandioca",
    "feijão",
    "café",
    "arroz",
    "batata",
    "tomate",
    "banana",
    "cana-de-açúcar",
    "amendoim",
    "sorgo",
]

CATEGORIAS_CALC: dict[str, str] = {
    "densidade_plantacao": "plantio",
    "quantidade_sementes": "plantio",
    "taxa_germinacao": "plantio",
    "necessidade_nutriente": "fertilidade",
    "quantidade_adubo": "fertilidade",
    "calagem": "fertilidade",
    "etc": "irrigacao",
    "irrigacao": "irrigacao",
    "balanco_hidrico": "irrigacao",
    "produtividade": "economia",
    "perdas_pos_colheita": "economia",
    "margem_bruta": "economia",
    "ponto_equilibrio": "economia",
    "conversao": "unidades",
}


class ChatRequest(BaseModel):
    mensagem: str = Field(..., min_length=1)
    provincia: str | None = None
    cultura: str | None = None
    fase: str | None = None
    perfil: str | None = "agricultor"
    sessao_id: str | None = None


class LimparRequest(BaseModel):
    sessao_id: str | None = None


class CalculoRequest(BaseModel):
    nome: str
    parametros: dict[str, Any] = Field(default_factory=dict)


def create_web_app(motor: MotorAgroIA | None = None) -> FastAPI:
    """Cria a aplicação FastAPI que serve o Design System adaptado para a AgroIA."""
    engine = motor or MotorAgroIA()
    app = FastAPI(title="AgroIA Angola", version="0.1.0")

    if STATIC_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    @app.get("/", include_in_schema=False)
    def index():
        index_path = STATIC_DIR / "index.html"
        if not index_path.exists():
            raise HTTPException(status_code=404, detail="Frontend não encontrado.")
        return FileResponse(index_path)

    @app.get("/api/status")
    def api_status():
        return {
            "app_name": settings.app_name,
            "slogan": settings.slogan,
            "version": "0.1.0",
            "provedor": engine.descricao_provedor(),
            "llm_configurado": settings.llm_configured,
            "total_calculadoras": len(listar_calculadoras()),
            "total_provincias": len(PROVINCIAS),
            "total_documentos": len(engine.conhecimento),
            "fases": list(FASES_FENOLOGICAS),
            "perfis": list(PERFIS),
            "culturas": CULTURAS_COMUNS,
            "sessao_id": engine.sessoes.obter().id,
        }

    @app.post("/api/chat")
    def api_chat(req: ChatRequest):
        sessao = engine.sessoes.obter(req.sessao_id)
        resp = engine.responder(
            req.mensagem.strip(),
            provincia=None if req.provincia in (None, "", "Nenhuma") else req.provincia,
            cultura=None if req.cultura in (None, "", "Nenhuma") else req.cultura,
            fase=None if req.fase in (None, "", "Não indicada") else req.fase,
            perfil=req.perfil or "agricultor",
            sessao_id=sessao.id,
        )
        return {
            "sessao_id": sessao.id,
            "tipo": resp.tipo,
            "intencao": resp.intencao,
            "intencao_label": CATEGORIAS_INTENCAO.get(resp.intencao or "", resp.intencao or ""),
            "confianca": resp.confianca,
            "texto": resp.texto,
            "markdown": resp.to_markdown(),
            "fontes": [f.model_dump() for f in resp.fontes],
            "avisos": list(resp.avisos),
            "perguntas_esclarecimento": list(resp.perguntas_esclarecimento),
            "calculo": resp.calculo.model_dump() if resp.calculo else None,
        }

    @app.post("/api/chat/limpar")
    def api_chat_limpar(req: LimparRequest):
        if req.sessao_id:
            engine.sessoes.limpar(req.sessao_id)
        nova = engine.sessoes.obter()
        return {"sessao_id": nova.id}

    @app.get("/api/calculadoras")
    def api_calculadoras():
        itens = []
        for calc in listar_calculadoras():
            itens.append(
                {
                    "nome": calc.nome,
                    "titulo": calc.titulo,
                    "descricao": calc.descricao,
                    "categoria": CATEGORIAS_CALC.get(calc.nome, "geral"),
                    "campos": [
                        {
                            "nome": c.nome,
                            "rotulo": c.rotulo,
                            "unidade": c.unidade,
                            "descricao": c.descricao,
                            "tipo": c.tipo,
                            "default": c.default,
                            "minimo": c.minimo,
                            "maximo": c.maximo,
                            "opcoes": list(c.opcoes),
                            "obrigatorio": c.obrigatorio,
                        }
                        for c in calc.campos
                    ],
                }
            )
        return {"calculadoras": itens}

    @app.post("/api/calcular")
    def api_calcular(req: CalculoRequest):
        try:
            res = calcular(req.nome, **req.parametros)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except (ValueError, TypeError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {
            "resultado": res.model_dump(),
            "markdown": res.to_markdown(),
        }

    @app.get("/api/provincias")
    def api_provincias():
        return {
            "provincias": [
                {
                    "nome": p.nome,
                    "capital": p.capital,
                    "regiao": p.regiao,
                    "zona_agroecologica": p.zona_agroecologica,
                    "precipitacao_anual_mm": list(p.precipitacao_anual_mm),
                    "temperatura_anual_c": list(p.temperatura_anual_c),
                    "altitude_m": list(p.altitude_m),
                    "culturas_predominantes": list(p.culturas_predominantes),
                    "confianca": p.confianca,
                    "fonte": p.fonte,
                    "observacao": p.observacao,
                    "resumo": p.resumo(),
                }
                for p in PROVINCIAS
            ]
        }

    @app.get("/api/biblioteca")
    def api_biblioteca(q: str | None = Query(default=None)):
        consulta = (q or "").strip()
        if consulta:
            resultados = engine.conhecimento.pesquisar(consulta, k=8)
            return {
                "modo": "pesquisa",
                "consulta": consulta,
                "documentos": [
                    {
                        "id": meta.id,
                        "titulo": meta.titulo,
                        "area_cientifica": meta.area_cientifica,
                        "autor": meta.autor,
                        "instituicao": meta.instituicao,
                        "ano": meta.ano,
                        "origem": meta.origem,
                        "nivel_confiabilidade": meta.nivel_confiabilidade,
                        "trecho": seg,
                        "relevancia": score,
                    }
                    for meta, seg, score in resultados
                ],
            }
        docs = engine.conhecimento.listar_documentos()
        return {
            "modo": "lista",
            "consulta": "",
            "documentos": [
                {
                    "id": d.id,
                    "titulo": d.titulo,
                    "area_cientifica": d.area_cientifica,
                    "autor": d.autor,
                    "instituicao": d.instituicao,
                    "ano": d.ano,
                    "origem": d.origem,
                    "nivel_confiabilidade": d.nivel_confiabilidade,
                    "trecho": (d.conteudo[:420] + ("…" if len(d.conteudo) > 420 else "")) if d.conteudo else "",
                    "relevancia": None,
                }
                for d in docs
            ],
        }

    return app


def run_web_server() -> None:
    app = create_web_app()
    uvicorn.run(app, host=settings.ui_host, port=settings.ui_port)


__all__ = ["create_web_app", "run_web_server"]
