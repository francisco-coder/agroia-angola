"""Dados territoriais de Angola (secção 4 da especificação).

IMPORTANTE — princípio de rigor:
- A lista de províncias e capitais é factual e está de acordo com a
  Lei n.º 14/24, de 5 de Setembro (Lei da Divisão Político-Administrativa).
- Os valores climáticos são **estimativas de referência** derivadas de fontes
  públicas (FAO, FEWS NET, Plano Nacional Director de Irrigação) e estão
  marcados com ``confianca = "a_validar"``. Não substituem dados oficiais do
  INAMET/MINADER. A plataforma nunca os apresenta como definitivos.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

FONTE_CLIMA = (
    "FAO (2017) Estado da Biodiversidade; FEWS NET (2013) Livelihood Zones; "
    "Plano Nacional Director de Irrigação de Angola (COBA, 2010) — estimativas, a validar com INAMET"
)


@dataclass(frozen=True)
class Provincia:
    nome: str
    capital: str
    regiao: str  # Norte | Centro | Sul | Leste
    zona_agroecologica: str
    precipitacao_anual_mm: tuple[float, float]  # faixa estimada (mín, máx)
    temperatura_anual_c: tuple[float, float]  # faixa estimada
    altitude_m: tuple[float, float]
    culturas_predominantes: tuple[str, ...]
    confianca: str = "a_validar"
    fonte: str = FONTE_CLIMA
    observacao: str = (
        "Valores climáticos aproximados; devem ser validados com dados oficiais antes de recomendações."
    )

    def resumo(self) -> str:
        return (
            f"**{self.nome}** (capital: {self.capital}) — região {self.regiao}\n"
            f"- Zona agroecológica: {self.zona_agroecologica}\n"
            f"- Precipitação anual estimada: {self.precipitacao_anual_mm[0]:.0f}–"
            f"{self.precipitacao_anual_mm[1]:.0f} mm\n"
            f"- Temperatura média anual estimada: {self.temperatura_anual_c[0]:.0f}–"
            f"{self.temperatura_anual_c[1]:.0f} °C\n"
            f"- Altitude estimada: {self.altitude_m[0]:.0f}–{self.altitude_m[1]:.0f} m\n"
            f"- Culturas predominantes: {', '.join(self.culturas_predominantes)}\n"
            f"- Confiança dos dados: **{self.confianca}** (fonte: {self.fonte})"
        )


# As 21 províncias conforme Lei n.º 14/24, de 5 de Setembro de 2024.
PROVINCIAS: tuple[Provincia, ...] = (
    Provincia("Cabinda", "Cabinda", "Norte", "Zona húmida tropical", (900, 1800), (24, 26), (0, 400),
              ("Café robusta", "Cacau", "Palmeira de óleo", "Mandioca", "Banana")),
    Provincia("Zaire", "Mbanza Kongo", "Norte", "Zona húmida a sub-húmida", (800, 1400), (23, 26), (100, 900),
              ("Mandioca", "Amendoim", "Feijão", "Banana", "Cacau")),
    Provincia("Uíge", "Uíge", "Norte", "Zona sub-húmida a húmida", (1200, 1700), (22, 25), (500, 1200),
              ("Café", "Mandioca", "Feijão", "Amendoim", "Banana", "Milho")),
    Provincia("Bengo", "Dande (Caxito)", "Norte", "Zona sub-húmida costeira", (400, 900), (23, 25), (0, 800),
              ("Mandioca", "Milho", "Feijão", "Hortícolas", "Banana")),
    Provincia("Luanda", "Ingombota (Luanda)", "Centro", "Zona semi-árida costeira", (250, 600), (23, 26), (0, 120),
              ("Hortícolas", "Mandioca", "Milho", "Feijão", "Cana-de-açúcar")),
    Provincia("Icolo e Bengo", "Catete", "Centro", "Zona sub-húmida costeira", (400, 900), (23, 25), (0, 400),
              ("Mandioca", "Milho", "Feijão", "Hortícolas", "Amendoim")),
    Provincia("Cuanza-Norte", "Cazengo (N'dalatando)", "Norte", "Zona sub-húmida", (900, 1400), (22, 25), (300, 1100),
              ("Mandioca", "Milho", "Feijão", "Café", "Cana-de-açúcar", "Amendoim")),
    Provincia("Cuanza-Sul", "Sumbe", "Centro", "Zona sub-húmida a semi-árida", (600, 1100), (22, 25), (0, 1300),
              ("Milho", "Mandioca", "Feijão", "Café", "Cana-de-açúcar", "Batata-doce")),
    Provincia("Malanje", "Malanje", "Norte", "Zona sub-húmida", (1000, 1500), (21, 24), (800, 1400),
              ("Milho", "Mandioca", "Feijão", "Amendoim", "Café", "Cana-de-açúcar")),
    Provincia("Lunda-Norte", "Dundo", "Leste", "Zona húmida a sub-húmida", (1400, 1900), (22, 25), (500, 1100),
              ("Mandioca", "Milho", "Feijão", "Amendoim", "Arroz", "Café")),
    Provincia("Lunda-Sul", "Saurimo", "Leste", "Zona sub-húmida", (1100, 1600), (22, 25), (700, 1200),
              ("Mandioca", "Milho", "Feijão", "Amendoim", "Arroz")),
    Provincia("Moxico", "Luena", "Leste", "Zona sub-húmida de planalto", (900, 1400), (20, 24), (1000, 1500),
              ("Milho", "Mandioca", "Feijão", "Amendoim", "Sorgo")),
    Provincia("Moxico Leste", "Cazombo", "Leste", "Zona sub-húmida", (1000, 1500), (21, 25), (800, 1300),
              ("Mandioca", "Milho", "Feijão", "Amendoim", "Arroz")),
    Provincia("Bié", "Cuito", "Centro", "Zona de planalto sub-húmida", (1100, 1600), (17, 22), (1200, 1800),
              ("Milho", "Feijão", "Mandioca", "Batata", "Sorgo", "Café")),
    Provincia("Huambo", "Huambo", "Centro", "Zona de planalto sub-húmida", (1200, 1700), (16, 21), (1400, 2000),
              ("Milho", "Feijão", "Batata", "Sorgo", "Café", "Mandioca")),
    Provincia("Benguela", "Benguela", "Centro", "Transição planalto–costa semi-árida", (300, 1100), (18, 25), (0, 2000),
              ("Milho", "Mandioca", "Feijão", "Batata", "Sorgo", "Café", "Hortícolas")),
    Provincia("Namibe", "Moçâmedes", "Sul", "Zona árida e desértica", (15, 300), (18, 25), (0, 1000),
              ("Milho de sequeiro", "Mandioca", "Feijão", "Banana (em oásis/ribeiras)", "Gado")),
    Provincia("Huíla", "Lubango", "Sul", "Zona de planalto sub-húmida a semiárida", (700, 1200), (16, 23), (1200, 2100),
              ("Milho", "Feijão", "Batata", "Sorgo", "Café", "Mandioca")),
    Provincia("Cunene", "Cuanhama (Ondjiva)", "Sul", "Zona semi-árida", (300, 700), (19, 25), (800, 1400),
              ("Milho", "Sorgo", "Feijão", "Mandioca", "Gado")),
    Provincia("Cubango", "Menongue", "Sul", "Zona sub-húmida a semiárida", (600, 1100), (20, 26), (1000, 1500),
              ("Milho", "Mandioca", "Feijão", "Amendoim", "Gado")),
    Provincia("Cuando", "Mavinga", "Sul", "Zona sub-húmida", (700, 1200), (21, 26), (900, 1400),
              ("Milho", "Mandioca", "Feijão", "Amendoim", "Gado")),
)


def _normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFD", texto.lower().strip())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]+", "", texto)


_ALIASES: dict[str, str] = {
    "bengo": "bengo",
    "caxito": "bengo",
    "dande": "bengo",
    "kwanza norte": "cuanza norte",
    "cuanza norte": "cuanza norte",
    "kwanza sul": "cuanza sul",
    "cuanza sul": "cuanza sul",
    "ndalatando": "cuanza norte",
    "cazengo": "cuanza norte",
    "sumbe": "cuanza sul",
    "mbanza kongo": "zaire",
    "moxico leste": "moxico leste",
    "cazombo": "moxico leste",
    "luena": "moxico",
    "cuanhama": "cunene",
    "ondjiva": "cunene",
    "menongue": "cubango",
    "mavinga": "cuando",
    "lubango": "huila",
    "mocamedes": "namibe",
    "huambo": "huambo",
    "benguela": "benguela",
    "cabinda": "cabinda",
    "uige": "uige",
    "malanje": "malanje",
    "dundo": "lunda norte",
    "saurimo": "lunda sul",
    "cubango": "cubango",
    "cuando": "cuando",
    "catete": "icolo e bengo",
    "ingombota": "luanda",
    "luanda": "luanda",
    "bie": "bie",
    "cuito": "bie",
    "huila": "huila",
    "namibe": "namibe",
    "cunene": "cunene",
    "icolo e bengo": "icolo e bengo",
    "lunda norte": "lunda norte",
    "lunda sul": "lunda sul",
    "moxico": "moxico",
    "zaire": "zaire",
}


def listar_provincias() -> list[str]:
    return [p.nome for p in PROVINCIAS]


def obter_provincia(nome: str) -> Provincia | None:
    """Procura uma província por nome ou capital (tolerante a acentos/maiúsculas)."""
    chave = _normalizar(nome)
    alvo = _ALIASES.get(chave, chave)
    for p in PROVINCIAS:
        if _normalizar(p.nome) == alvo or _normalizar(p.capital.split("(")[0]) == chave:
            return p
    return None


def pesquisar_provincias(termo: str) -> list[Provincia]:
    chave = _normalizar(termo)
    if not chave:
        return list(PROVINCIAS)
    return [p for p in PROVINCIAS if chave in _normalizar(p.nome) or chave in _normalizar(p.capital)]


def validar_provincias() -> list[str]:
    """Verificações de integridade do dataset territorial."""
    erros: list[str] = []
    nomes = [p.nome for p in PROVINCIAS]
    if len(nomes) != len(set(nomes)):
        erros.append("Existem províncias duplicadas.")
    if len(PROVINCIAS) != 21:
        erros.append(f"Esperadas 21 províncias, encontradas {len(PROVINCIAS)}.")
    for p in PROVINCIAS:
        if not p.capital:
            erros.append(f"Província {p.nome} sem capital.")
        if p.precipitacao_anual_mm[0] > p.precipitacao_anual_mm[1]:
            erros.append(f"Faixa de precipitação inválida em {p.nome}.")
    return erros
