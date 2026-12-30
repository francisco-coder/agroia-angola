"""Recuperação de conhecimento (RAG leve, sem dependências pesadas).

Implementa:
- Normalização e tokenização em português (sem acentos, com remoção de stopwords).
- Indexação BM25 sobre segmentos de documentos.
- Reordenação simples e devolução de trechos com a sua fonte.

É um ponto de partida. Quando existirem recursos computacionais, pode ser
substituído por embeddings + FAISS sem alterar a interface ``MotorConhecimento``.
"""

from __future__ import annotations

import math
import re
import unicodedata
from dataclasses import dataclass, field

from agroia.models.schemas import Documento, Fonte

_STOPWORDS = {
    "a", "ao", "aos", "as", "com", "como", "da", "das", "de", "do", "dos", "e", "em",
    "entre", "é", "era", "essa", "esse", "estas", "este", "foi", "para", "na", "nas",
    "no", "nos", "não", "o", "os", "ou", "por", "que", "se", "sem", "sobre", "suas",
    "um", "uma", "dos", "das", "mais", "menos", "muito", "já", "também", "ser", "são",
}

# Documentos-semente: resumos originais baseados em fontes públicas.
# Nunca se copia texto protegido; cada registo cita a fonte e a licença.
_SEMENTES: list[dict] = [
    {
        "id": "divisao-administrativa",
        "titulo": "Divisão político-administrativa de Angola (21 províncias)",
        "autor": "República de Angola",
        "instituicao": "Assembleia Nacional",
        "ano": 2024,
        "area": "Território e administração",
        "regiao": "Nacional",
        "origem": "Lei n.º 14/24, de 5 de Setembro",
        "licenca": "Documento oficial (Diário da República)",
        "confiabilidade": "alta",
        "conteudo": (
            "Angola é constituída por 21 províncias, 326 municípios e 378 comunas, desde 5 de Setembro de 2024. "
            "As províncias são: Cabinda, Zaire, Uíge, Bengo, Luanda, Icolo e Bengo, Cuanza-Norte, Cuanza-Sul, "
            "Malanje, Lunda-Norte, Lunda-Sul, Moxico, Moxico Leste, Bié, Huambo, Benguela, Namibe, Huíla, "
            "Cunene, Cubango e Cuando."
        ),
    },
    {
        "id": "clima-epocas",
        "titulo": "Clima e épocas agrícolas em Angola",
        "autor": "FAO",
        "instituicao": "FAO / FEWS NET",
        "ano": 2017,
        "area": "Agrometeorologia",
        "regiao": "Nacional",
        "origem": "FAO — Estado da Biodiversidade para Alimentação e Agricultura; FEWS NET (2013)",
        "licenca": "Resumo original a partir de fonte pública",
        "confiabilidade": "alta",
        "conteudo": (
            "O clima angolano é tropical no norte e subtropical no centro, semiárido no sul e temperado nos planaltos. "
            "A estação das chuvas ocorre geralmente entre Outubro e Abril; o cacimbo (estação seca e fria) entre "
            "Maio e Setembro. A precipitação diminui de norte para sul: superior a 1200 mm no norte e planaltos, "
            "inferior a 100 mm no litoral sul e no deserto do Namibe. A corrente de Benguela torna o litoral árido."
        ),
    },
    {
        "id": "solos-angola",
        "titulo": "Solos e fertilidade em Angola",
        "autor": "FAO / MINADER",
        "instituicao": "FAO",
        "ano": 2017,
        "area": "Ciência do solo",
        "regiao": "Nacional",
        "origem": "FAO — Estado da Biodiversidade para Alimentação e Agricultura em Angola",
        "licenca": "Resumo original a partir de fonte pública",
        "confiabilidade": "media",
        "conteudo": (
            "Os solos são geralmente mais férteis no norte e no planalto central, onde a precipitação excede 1000 mm. "
            "Grande parte do território é coberta por florestas de miombo e Zambeziaco. A acidez, a baixa matéria orgânica "
            "e a degradação por erosão são problemas comuns. A análise de solo é indispensável antes de recomendar adubação."
        ),
    },
    {
        "id": "cafe-zoneamento",
        "titulo": "Zoneamento agroclimático do café em Angola",
        "autor": "Pesquisa Agropecuária Tropical",
        "instituicao": "UFGo / revista Pesquisa Agropecuária Tropical",
        "ano": 2018,
        "area": "Agronomia / fruticultura",
        "cultura": "Café",
        "regiao": "Planalto central e norte",
        "origem": "https://www.redalyc.org/journal/2530/253067973003/",
        "licenca": "Artigo científico (resumo)",
        "confiabilidade": "alta",
        "conteudo": (
            "O zoneamento agroclimático do café usou temperatura, precipitação efectiva e balanço hídrico. Para o arábica, "
            "a maioria do território é marginal ou impróprio por défice hídrico; as zonas adequadas estão nos planaltos "
            "(Huambo, Bié, Huíla, Benguela, Cuanza-Sul) e em áreas altas de Uíge e Lunda-Norte. O robusta adapta-se ao norte "
            "(Uíge, Lunda-Norte, Malanje, Cuanza-Sul)."
        ),
    },
    {
        "id": "mip-principios",
        "titulo": "Maneio integrado de pragas — princípios gerais",
        "autor": "FAO",
        "instituicao": "FAO",
        "ano": 2019,
        "area": "Fitossanidade",
        "regiao": "Nacional",
        "origem": "FAO — International Code of Conduct on Pesticide Management",
        "licenca": "Resumo original a partir de fonte pública",
        "confiabilidade": "alta",
        "conteudo": (
            "O maneio integrado de pragas (MIP) combina controlo cultural, biológico, físico e químico, dando prioridade "
            "aos métodos menos prejudiciais. Inclui monitorização regular, identificação correcta do organismo, respeito "
            "pelos níveis de equilíbrio e uso criterioso de produtos fitofarmacêuticos, sempre com equipamento de protecção "
            "e dentro dos prazos de segurança (carência)."
        ),
    },
    {
        "id": "irrigacao-eficiencia",
        "titulo": "Métodos de rega e eficiência",
        "autor": "Plano Nacional Director de Irrigação",
        "instituicao": "COBA / Ministério da Agricultura",
        "ano": 2010,
        "area": "Engenharia agrícola",
        "regiao": "Nacional",
        "origem": "Plano Nacional Director de Irrigação de Angola — síntese",
        "licenca": "Resumo original a partir de documento público",
        "confiabilidade": "media",
        "conteudo": (
            "A eficiência da rega depende do método: gravidade (cerca de 50–60%), aspersão (70–85%) e gota-a-gota (85–95%). "
            "A variabilidade sazonal da precipitação é o principal condicionante da irrigação; entre Junho e Setembro a "
            "precipitação é próxima de zero em quase todo o país. O dimensionamento requer estudo técnico e análise económica."
        ),
    },
    {
        "id": "pos-colheita",
        "titulo": "Redução de perdas pós-colheita",
        "autor": "FAO",
        "instituicao": "FAO",
        "ano": 2019,
        "area": "Pós-colheita",
        "regiao": "Nacional",
        "origem": "FAO — perdas e desperdício de alimentos",
        "licenca": "Resumo original a partir de fonte pública",
        "confiabilidade": "media",
        "conteudo": (
            "As perdas pós-colheita dependem do ponto de maturação na colheita, do manuseio, do transporte e do armazenamento. "
            "A secagem até teores de humidade seguros, o uso de embalagens adequadas e o controle de pragas de armazém "
            "reduzem significativamente as perdas. Registar quantidades colhidas, perdidas e comercializadas permite "
            "quantificar e gerir as perdas."
        ),
    },
    {
        "id": "seguranca-fitofarmacos",
        "titulo": "Segurança no uso de produtos fitofarmacêuticos",
        "autor": "FAO / OMS",
        "instituicao": "FAO",
        "ano": 2019,
        "area": "Fitossanidade / segurança",
        "regiao": "Nacional",
        "origem": "Código Internacional de Conduta para a Gestão de Praguicidas (FAO)",
        "licenca": "Resumo original a partir de fonte pública",
        "confiabilidade": "alta",
        "conteudo": (
            "A recomendação de qualquer produto fitofarmacêutico deve respeitar o princípio activo registado, a dose, "
            "o intervalo de segurança e as condições de aplicação indicadas no rótulo e na legislação angolana. "
            "A aplicação exige equipamento de protecção individual e não deve ocorrer com vento forte ou antes de chuva. "
            "A AgroIA nunca substitui o técnico responsável nem a análise laboratorial."
        ),
    },
]


def tokenizar(texto: str) -> list[str]:
    """Normaliza e tokeniza texto em português, removendo stopwords."""
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    palavras = re.findall(r"[a-z0-9]+", texto)
    return [p for p in palavras if p not in _STOPWORDS and len(p) > 1]


@dataclass
class DocumentoConhecimento:
    """Documento indexado, com segmentos (chunking simples por parágrafos)."""

    meta: Documento
    segmentos: list[str] = field(default_factory=list)
    tokens: list[list[str]] = field(default_factory=list)
    tf: list[dict[str, int]] = field(default_factory=list)


class MotorConhecimento:
    """Motor de recuperação BM25 sobre a biblioteca documental."""

    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self._documentos: list[DocumentoConhecimento] = []
        self._avglen = 0.0

    # --- Indexação ---
    def adicionar(self, meta: Documento, segmentos: list[str] | None = None) -> None:
        segs = segmentos or [meta.conteudo]
        segs = [s for s in segs if s.strip()]
        doc = DocumentoConhecimento(meta=meta, segmentos=segs)
        for seg in segs:
            toks = tokenizar(seg)
            doc.tokens.append(toks)
            contagens: dict[str, int] = {}
            for t in toks:
                contagens[t] = contagens.get(t, 0) + 1
            doc.tf.append(contagens)
        self._documentos.append(doc)
        self._recalcular_media()

    def _recalcular_media(self) -> None:
        total = sum(len(t) for d in self._documentos for t in d.tokens)
        n = sum(len(d.tokens) for d in self._documentos)
        self._avglen = (total / n) if n else 0.0

    def _idf(self, termo: str) -> float:
        n = sum(len(d.tokens) for d in self._documentos)
        if n == 0:
            return 0.0
        df = sum(1 for d in self._documentos for t in d.tokens if termo in t)
        return math.log(1.0 + (n - df + 0.5) / (df + 0.5))

    # --- Pesquisa ---
    def pesquisar(self, consulta: str, k: int = 3) -> list[tuple[Documento, str, float]]:
        """Devolve [(metadados, segmento, pontuação)] ordenado por relevância."""
        termos = tokenizar(consulta)
        if not termos or not self._documentos:
            return []
        pontuacoes: list[tuple[Documento, str, float]] = []
        for doc in self._documentos:
            melhor = 0.0
            melhor_seg = doc.segmentos[0]
            for idx, toks in enumerate(doc.tokens):
                if not toks:
                    continue
                dl = len(toks)
                score = 0.0
                for termo in set(termos):
                    f = doc.tf[idx].get(termo, 0)
                    if f == 0:
                        continue
                    denominador = f + self.k1 * (1 - self.b + self.b * dl / (self._avglen or 1.0))
                    score += self._idf(termo) * (f * (self.k1 + 1.0)) / denominador
                if score > melhor:
                    melhor = score
                    melhor_seg = doc.segmentos[idx]
            if melhor > 0:
                pontuacoes.append((doc.meta, melhor_seg, round(melhor, 4)))
        pontuacoes.sort(key=lambda x: x[2], reverse=True)
        return pontuacoes[:k]

    def listar_documentos(self) -> list[Documento]:
        return [d.meta for d in self._documentos]

    def __len__(self) -> int:
        return len(self._documentos)


def base_documentos_semente() -> MotorConhecimento:
    """Constrói o motor com a biblioteca-semente (resumos originais com fontes)."""
    motor = MotorConhecimento()
    for s in _SEMENTES:
        meta = Documento(
            id=s["id"],
            titulo=s["titulo"],
            autor=s.get("autor"),
            instituicao=s.get("instituicao"),
            ano=s.get("ano"),
            area_cientifica=s["area"],
            cultura_relacionada=s.get("cultura"),
            regiao_geografica=s.get("regiao"),
            origem=s["origem"],
            licenca=s.get("licenca"),
            nivel_confiabilidade=s.get("confiabilidade", "a_validar"),
            data_actualizacao="2026-12-27",
            conteudo=s["conteudo"],
        )
        motor.adicionar(meta, [s["conteudo"]])
    return motor


__all__ = [
    "DocumentoConhecimento",
    "MotorConhecimento",
    "base_documentos_semente",
    "tokenizar",
]
