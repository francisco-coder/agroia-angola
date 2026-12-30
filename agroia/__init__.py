"""AgroIA Angola — plataforma de inteligência artificial para a agricultura angolana.

Este pacote é a fundação tecnológica do projecto. A arquitectura é modular para
permitir evoluir de um protótipo funcional para uma plataforma completa.
"""

__version__ = "0.1.0"
__app_name__ = "AgroIA Angola"
__slogan__ = "Inteligência Artificial ao Serviço da Agricultura Angolana."

from agroia.config import settings

__all__ = ["__version__", "__app_name__", "__slogan__", "settings"]
