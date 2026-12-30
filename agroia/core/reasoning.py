"""Motor de raciocínio agronómico estruturado (secção 7 da especificação).

O motor NÃO inventa diagnósticos. Estrutura o problema, regista o que se sabe
e o que falta, e atribui um nível de confiança explícito.
"""

from __future__ import annotations

from agroia.models.schemas import PassoRaciocinio, RastreioRaciocinio
from agroia.territory.angola import obter_provincia

FASES_FENOLOGICAS = (
    "germinação",
    "crescimento vegetativo",
    "floração",
    "formação de grão/fruto",
    "maturação",
    "colheita",
    "pousio",
)

PERFIS = (
    "agricultor",
    "técnico agrário",
    "engenheiro agrónomo",
    "estudante",
    "investigador",
    "empresa agrícola",
    "administrador",
)

CULTURAS_CONHECIDAS = (
    "milho", "massango", "arroz", "trigo", "sorgo", "mandioca", "batata-doce",
    "batata-inglesa", "feijão", "amendoim", "soja", "cacau", "café", "cana-de-açúcar",
    "banana", "citrinos", "manga", "abacate", "ananás", "tomate", "cebola", "alho",
    "cenoura", "alface", "repolho", "quiabo", "gergelim", "algodão", "tabaco",
    "girassol", "palmeira de óleo", "eucalipto", "pastagem", "gado",
)


def _normalizar(texto: str) -> str:
    import re
    import unicodedata

    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]+", " ", texto)


def identificar_cultura(texto: str) -> str | None:
    norm = _normalizar(texto)
    encontradas = [c for c in CULTURAS_CONHECIDAS if _normalizar(c) in norm]
    if encontradas:
        return max(encontradas, key=lambda c: len(_normalizar(c)))
    return None


def identificar_fase(texto: str) -> str | None:
    norm = _normalizar(texto)
    for fase in FASES_FENOLOGICAS:
        if _normalizar(fase) in norm:
            return fase
    return None


def construir_rastreio(
    pergunta: str,
    provincia: str | None = None,
    cultura: str | None = None,
    fase: str | None = None,
) -> RastreioRaciocinio:
    """Executa os passos 1–12 do processo de análise, registando limitações."""
    cultura_detectada = cultura or identificar_cultura(pergunta)
    provincia_obj = obter_provincia(provincia) if provincia else None
    provincia_nome = provincia_obj.nome if provincia_obj else None
    fase_detectada = fase or identificar_fase(pergunta)

    rastreio = RastreioRaciocinio(
        cultura_identificada=cultura_detectada,
        provincia_identificada=provincia_nome,
        fase_fenologica=fase_detectada,
    )

    limitacoes: list[str] = []
    if not cultura_detectada:
        limitacoes.append("Cultura não identificada na pergunta.")
    if not provincia_nome:
        limitacoes.append("Localização da exploração não indicada — não é possível particularizar por região agroecológica.")
    if not fase_detectada:
        limitacoes.append("Fase fenológica não indicada.")
    limitacoes.append("Sem análise de solo, clima local ou observação presencial.")
    rastreio.limitacoes_dados = limitacoes

    passos = [
        PassoRaciocinio(numero=1, descricao="Interpretar a questão",
                        resultado="Pergunta registada e intenção identificada."),
        PassoRaciocinio(numero=2, descricao="Identificar a cultura",
                        resultado=cultura_detectada or "Não identificada"),
        PassoRaciocinio(numero=3, descricao="Identificar a localização",
                        resultado=provincia_nome or "Não indicada (a IA deve solicitá-la)"),
        PassoRaciocinio(numero=4, descricao="Identificar a fase fenológica",
                        resultado=fase_detectada or "Não indicada"),
        PassoRaciocinio(numero=5, descricao="Recolher informação relevante",
                        resultado="Parâmetros disponíveis na pergunta e no contexto da sessão."),
        PassoRaciocinio(numero=6, descricao="Consultar a base documental",
                        resultado="Pesquisa BM25 na biblioteca da AgroIA."),
        PassoRaciocinio(numero=7, descricao="Analisar possíveis causas",
                        resultado="Somente com modelo configurado ou dados laboratoriais."),
        PassoRaciocinio(numero=8, descricao="Comparar hipóteses",
                        resultado="Depende de evidência; hipóteses não devem ser apresentadas como certezas."),
        PassoRaciocinio(numero=9, descricao="Identificar limitações dos dados",
                        resultado="; ".join(limitacoes)),
        PassoRaciocinio(numero=10, descricao="Produzir recomendação fundamentada",
                        resultado="Condicionada à existência de dados e de modelo/validação técnica."),
        PassoRaciocinio(numero=11, descricao="Indicar riscos e medidas preventivas",
                        resultado="Incluir sempre a necessidade de confirmação técnica."),
        PassoRaciocinio(numero=12, descricao="Apresentar fontes consultadas",
                        resultado="Referências da biblioteca e da base territorial."),
    ]
    rastreio.passos = passos
    return rastreio


def perguntas_esclarecimento(rastreio: RastreioRaciocinio) -> list[str]:
    """Gera perguntas de esclarecimento com base nas lacunas detectadas."""
    perguntas: list[str] = []
    if not rastreio.cultura_identificada:
        perguntas.append("Qual é a cultura (ex.: milho, café, mandioca)?")
    if not rastreio.provincia_identificada:
        perguntas.append("Em que província e município fica a exploração?")
    if not rastreio.fase_fenologica:
        perguntas.append("Em que fase fenológica está a cultura (vegetativo, floração, maturação)?")
    perguntas += [
        "Quais são os sintomas observados (folhas, caule, raízes, frutos) e há quanto tempo?",
        "Existe análise de solo ou climatologia local disponível?",
        "Já foram aplicados adubos ou produtos fitofarmacêuticos recentemente?",
    ]
    return perguntas


__all__ = [
    "FASES_FENOLOGICAS",
    "PERFIS",
    "CULTURAS_CONHECIDAS",
    "identificar_cultura",
    "identificar_fase",
    "construir_rastreio",
    "perguntas_esclarecimento",
]
