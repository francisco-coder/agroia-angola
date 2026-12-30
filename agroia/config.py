"""Configuração central da AgroIA Angola.

Todas as definições sensíveis (chaves de API, URLs) são lidas de variáveis de
ambiente. Nenhuma credencial é guardada no código.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
KNOWLEDGE_DIR = DATA_DIR / "knowledge"


@dataclass(frozen=True)
class Settings:
    """Definições de runtime. Usa variáveis de ambiente quando existem."""

    app_name: str = "AgroIA Angola"
    slogan: str = "Inteligência Artificial ao Serviço da Agricultura Angolana."
    language: str = "pt"

    # --- Provedor de modelo de linguagem (Gemini por omissão) ---
    # Define GEMINI_API_KEY (ou AGROIA_LLM_API_KEY) para activar o modelo Gemini.
    # Sem chave, activa o provedor offline (protótipo), que nunca inventa dados.
    llm_provider: str = field(default_factory=lambda: os.getenv("AGROIA_LLM_PROVIDER", "gemini"))
    llm_model: str = field(
        default_factory=lambda: os.getenv("AGROIA_LLM_MODEL")
        or os.getenv("GEMINI_MODEL")
        or "gemini-2.5-flash"
    )
    llm_base_url: str = field(default_factory=lambda: os.getenv("AGROIA_LLM_BASE_URL", ""))
    llm_api_key: str = field(
        default_factory=lambda: os.getenv("AGROIA_LLM_API_KEY")
        or os.getenv("GEMINI_API_KEY")
        or os.getenv("GOOGLE_API_KEY")
        or ""
    )
    llm_timeout_s: int = field(default_factory=lambda: int(os.getenv("AGROIA_LLM_TIMEOUT", "60")))

    # --- Diretórias ---
    data_dir: Path = DATA_DIR
    knowledge_dir: Path = KNOWLEDGE_DIR

    # --- Interface ---
    ui_host: str = field(default_factory=lambda: os.getenv("AGROIA_UI_HOST", "0.0.0.0"))
    ui_port: int = field(
        default_factory=lambda: int(os.getenv("AGROIA_UI_PORT") or os.getenv("PORT") or "7860")
    )
    ui_share: bool = field(default_factory=lambda: os.getenv("AGROIA_UI_SHARE", "0") == "1")

    @property
    def llm_configured(self) -> bool:
        """True se existir uma credencial de modelo externo."""
        return bool(self.llm_api_key)

    def describe_provider(self) -> str:
        if self.llm_configured:
            provedor = "Gemini" if self.llm_provider in ("gemini", "auto") else self.llm_provider
            return f"{provedor} configurado (modelo={self.llm_model or 'gemini-2.5-flash'})"
        return "provedor offline (protótipo) — defina GEMINI_API_KEY para activar o Gemini"


settings = Settings()
