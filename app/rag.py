"""R2. Responde preguntas con las políticas de la tienda y cita las fuentes."""

from dataclasses import dataclass

from pydantic import BaseModel

from .llm import LLMClient


@dataclass
class Fragmento:
    documento: str  # por ejemplo "envios"
    seccion: str  # por ejemplo "Costos"
    texto: str


class RespuestaRAG(BaseModel):
    respuesta: str
    fuentes: list[str]  # cada una con la forma "documento#sección"


def buscar(pregunta: str) -> list[Fragmento]:
    """Devuelve los fragmentos relevantes, del más al menos relevante."""
    raise NotImplementedError("R2 pendiente: implementa app/rag.py")


def responder(pregunta: str, llm: LLMClient) -> RespuestaRAG:
    raise NotImplementedError("R2 pendiente: implementa app/rag.py")
