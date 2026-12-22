"""R4. Une la clasificación, el RAG y el agente con reglas escritas en código."""

from pydantic import BaseModel

from .clasificador import Clasificacion
from .llm import LLMClient


class ResultadoCaso(BaseModel):
    clasificacion: Clasificacion
    ruta: str  # humano, rag, agente o aclarar
    respuesta: str
    pasos: list[str] = []
    fuentes: list[str] = []


def atender_caso(mensaje: str, llm: LLMClient) -> ResultadoCaso:
    raise NotImplementedError("R4 pendiente: implementa app/flujo.py")
