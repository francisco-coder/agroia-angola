"""Camada de modelo de linguagem (secção 5.1 da especificação).

Princípio: a plataforma só usa geração por linguagem quando existe um
provedor configurado. Sem credencial, corre em **modo offline**, que recupera
trechos da biblioteca e declara limites — nunca inventa recomendações.

Para ligar um modelo externo (compatível com OpenAI), defina:
    AGROIA_LLM_PROVIDER=api
    AGROIA_LLM_BASE_URL=https://...
    AGROIA_LLM_API_KEY=...
    AGROIA_LLM_MODEL=nome-do-modelo
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from abc import ABC, abstractmethod

from agroia.config import settings


class ProvedorLLM(ABC):
    """Interface única para todos os provedores de geração."""

    nome: str = "abstrato"

    @abstractmethod
    def gerar(self, mensagens: list[dict[str, str]], contexto: list[str] | None = None) -> str:
        """Gera uma resposta. ``mensagens`` é uma lista {'papel','conteudo'}."""

    @property
    def disponivel(self) -> bool:
        return True

    def descricao(self) -> str:
        return self.nome


class ProvedorOffline(ProvedorLLM):
    """Modo protótipo, sem modelo de linguagem.

    Recupera trechos da biblioteca e apresenta-os com as fontes, declarando
    explicitamente que não há geração por IA nem validação técnica.
    """

    nome = "offline (protótipo sem modelo de linguagem)"

    def gerar(self, mensagens: list[dict[str, str]], contexto: list[str] | None = None) -> str:
        if contexto:
            trechos = "\n\n".join(f"- {t}" for t in contexto)
            return (
                "Modo offline: não está configurado nenhum modelo de linguagem, pelo que não posso "
                "redigir uma recomendação. Apresento apenas os trechos relevantes da biblioteca da "
                "AgroIA (com as respectivas fontes), que devem ser interpretados por um técnico:\n\n"
                f"{trechos}"
            )
        return (
            "Modo offline: não está configurado nenhum modelo de linguagem. Posso, mesmo assim, "
            "ajudar com as ferramentas de cálculo agronómico e com a pesquisa na biblioteca. "
            "Para diagnósticos e recomendações, configure um modelo (ver documentação) ou consulte "
            "um técnico agrário."
        )


_MAPA_PAPEIS = {
    "utilizador": "user",
    "usuario": "user",
    "user": "user",
    "human": "user",
    "assistente": "assistant",
    "modelo": "assistant",
    "assistant": "assistant",
    "bot": "assistant",
    "sistema": "system",
    "system": "system",
}


def _normalizar_papel(papel: str) -> str:
    """Converte papéis em português para os valores aceites pela API (system/user/assistant)."""
    chave = (papel or "user").strip().lower()
    return _MAPA_PAPEIS.get(chave, "user")


class ProvedorAPIExterna(ProvedorLLM):
    """Cliente de API compatível com OpenAI (chat/completions) via urllib."""

    nome = "api-externa"

    def __init__(
        self,
        base_url: str,
        api_key: str,
        modelo: str,
        timeout: int = 60,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.modelo = modelo
        self.timeout = timeout

    @property
    def disponivel(self) -> bool:
        return bool(self.base_url and self.api_key and self.modelo)

    def gerar(self, mensagens: list[dict[str, str]], contexto: list[str] | None = None) -> str:
        if not self.disponivel:
            raise RuntimeError(
                "Provedor externo incompleto: defina AGROIA_LLM_BASE_URL, AGROIA_LLM_API_KEY e AGROIA_LLM_MODEL."
            )
        corpo = list(mensagens)
        if contexto:
            texto_contexto = "\n\n".join(f"[Documento] {c}" for c in contexto)
            corpo = [{"papel": "system", "conteudo": f"Contexto documental:\n{texto_contexto}"}] + corpo
        payload = json.dumps(
            {
                "model": self.modelo,
                "messages": [
                    {"role": _normalizar_papel(m["papel"]), "content": m["conteudo"]}
                    for m in corpo
                ],
                "temperature": 0.2,
            }
        ).encode("utf-8")
        pedido = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(pedido, timeout=self.timeout) as resposta:
                dados = json.loads(resposta.read().decode("utf-8"))
            return dados["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as exc:
            detalhe = exc.read().decode("utf-8", errors="replace")[:500]
            raise RuntimeError(f"Erro HTTP {exc.code} do provedor de linguagem: {detalhe}") from exc
        except (urllib.error.URLError, KeyError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"Falha na comunicação com o provedor de linguagem: {exc}") from exc


class ProvedorGemini(ProvedorAPIExterna):
    """Provedor Google Gemini via endpoint oficial compatível com OpenAI."""

    nome = "gemini"
    DEFAULT_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai"
    DEFAULT_MODEL = "gemini-2.5-flash"

    def __init__(
        self,
        api_key: str,
        modelo: str | None = None,
        base_url: str | None = None,
        timeout: int = 60,
    ) -> None:
        super().__init__(
            base_url=base_url or self.DEFAULT_BASE_URL,
            api_key=api_key,
            modelo=modelo if modelo and modelo != "auto" else self.DEFAULT_MODEL,
            timeout=timeout,
        )

    def descricao(self) -> str:
        return f"Gemini ({self.modelo})"


def obter_provedor(config=None) -> ProvedorLLM:
    """Devolve o provedor configurado (Gemini por omissão); sem credencial, devolve o modo offline."""
    cfg = config or settings
    provider = (cfg.llm_provider or "gemini").lower()
    if not cfg.llm_configured or provider == "offline":
        return ProvedorOffline()
    if provider == "gemini" or (provider == "auto" and not cfg.llm_base_url):
        return ProvedorGemini(
            api_key=cfg.llm_api_key,
            modelo=cfg.llm_model,
            base_url=cfg.llm_base_url or None,
            timeout=cfg.llm_timeout_s,
        )
    if provider in ("api", "auto", "externo"):
        return ProvedorAPIExterna(
            base_url=cfg.llm_base_url,
            api_key=cfg.llm_api_key,
            modelo=cfg.llm_model if cfg.llm_model != "auto" else ProvedorGemini.DEFAULT_MODEL,
            timeout=cfg.llm_timeout_s,
        )
    return ProvedorOffline()


__all__ = [
    "ProvedorLLM",
    "ProvedorOffline",
    "ProvedorAPIExterna",
    "ProvedorGemini",
    "obter_provedor",
]
