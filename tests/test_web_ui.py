"""Testes da nova interface web (Design System jobseeker-app adaptado à AgroIA)."""

from fastapi.testclient import TestClient

from agroia.ui.web import create_web_app


def _client() -> TestClient:
    return TestClient(create_web_app())


def test_index_e_assets_design_system():
    client = _client()
    r = client.get("/")
    assert r.status_code == 200
    assert "ds-jb-shell" in r.text
    assert "/static/styles/tokens.css" in r.text
    assert "/static/styles/components/jobseeker.css" in r.text
    assert "/static/scripts/agroia-app.js" in r.text

    assert client.get("/static/styles/tokens.css").status_code == 200
    assert client.get("/static/styles/components/jobseeker.css").status_code == 200
    assert client.get("/static/scripts/agroia-app.js").status_code == 200


def test_api_status_e_calculadoras():
    client = _client()
    st = client.get("/api/status").json()
    assert st["total_calculadoras"] == 14
    assert st["total_provincias"] == 21
    assert st["total_documentos"] > 0

    calcs = client.get("/api/calculadoras").json()["calculadoras"]
    assert len(calcs) == 14

    ok = client.post(
        "/api/calcular",
        json={"nome": "densidade_plantacao", "parametros": {"espacamento_linha_m": 0.8, "espacamento_planta_m": 0.25}},
    )
    assert ok.status_code == 200
    assert ok.json()["resultado"]["resultado"]["densidade_planta_ha"] == 50000

    bad = client.post(
        "/api/calcular",
        json={"nome": "quantidade_adubo", "parametros": {"necessidade_nutriente_kg_ha": 54, "teor_nutriente_pct": 0}},
    )
    assert bad.status_code == 400


def test_api_provincias_e_biblioteca():
    client = _client()
    provs = client.get("/api/provincias").json()["provincias"]
    assert len(provs) == 21
    assert any(p["nome"] == "Huambo" for p in provs)

    bib_all = client.get("/api/biblioteca").json()
    assert bib_all["modo"] == "lista"
    assert len(bib_all["documentos"]) > 0

    bib_q = client.get("/api/biblioteca?q=café").json()
    assert bib_q["modo"] == "pesquisa"
    assert len(bib_q["documentos"]) > 0


def test_api_chat_com_contexto():
    client = _client()
    res = client.post(
        "/api/chat",
        json={
            "mensagem": "densidade de milho com espaçamento 0,8 x 0,25",
            "provincia": "Huambo",
            "cultura": "milho",
            "fase": "sementeira",
            "perfil": "técnico",
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["tipo"] == "calculo"
    assert data["intencao"] == "calculo_agronomico"
    assert data["intencao_label"] == "CÁLCULO AGRONÓMICO"
    assert data["calculo"]["resultado"]["densidade_planta_ha"] == 50000


def test_api_chat_aceitacao_investigacao_dande():
    client = _client()
    res = client.post(
        "/api/chat",
        json={
            "mensagem": (
                "Apresenta a temperatura média mensal, precipitação, solos e disponibilidade "
                "hídrica do município do Dande, no Bengo, com fontes oficiais."
            )
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["intencao"] == "investigacao"
    assert data["intencao_label"] == "INVESTIGAÇÃO"
    assert data["tipo"] == "investigacao"
    assert data["calculo"] is None
    assert "INAMET" in data["texto"]
