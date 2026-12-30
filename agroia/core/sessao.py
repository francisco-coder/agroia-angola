"""Gestão de sessões e contexto de conversação (secção 5.3)."""

from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field


@dataclass
class Sessao:
    id: str
    criada_em: float = field(default_factory=time.time)
    ultima_atividade: float = field(default_factory=time.time)
    provincia: str | None = None
    municipio: str | None = None
    cultura: str | None = None
    fase_fenologica: str | None = None
    perfil: str = "agricultor"
    historico: list[dict[str, str]] = field(default_factory=list)

    def tocar(self) -> None:
        self.ultima_atividade = time.time()

    def registrar(self, papel: str, conteudo: str) -> None:
        self.historico.append({"papel": papel, "conteudo": conteudo})
        self.tocar()

    def expirada(self, ttl_s: float) -> bool:
        return (time.time() - self.ultima_atividade) > ttl_s


class GestorSessoes:
    """Dicionário de sessões em memória, com expiração por inactividade."""

    def __init__(self, ttl_s: float = 3600.0) -> None:
        self.ttl_s = ttl_s
        self._sessoes: dict[str, Sessao] = {}

    def obter(self, sessao_id: str | None = None) -> Sessao:
        if sessao_id and sessao_id in self._sessoes:
            sessao = self._sessoes[sessao_id]
            if not sessao.expirada(self.ttl_s):
                sessao.tocar()
                return sessao
        nova = Sessao(id=sessao_id or uuid.uuid4().hex[:12])
        self._sessoes[nova.id] = nova
        return nova

    def limpar(self, sessao_id: str) -> bool:
        return self._sessoes.pop(sessao_id, None) is not None

    def limpeza(self) -> int:
        expiradas = [sid for sid, s in self._sessoes.items() if s.expirada(self.ttl_s)]
        for sid in expiradas:
            self._sessoes.pop(sid, None)
        return len(expiradas)

    def __len__(self) -> int:
        return len(self._sessoes)
