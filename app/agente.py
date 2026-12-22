"""R3. Agente: el modelo pide tools y este código decide si las ejecuta."""

from pydantic import BaseModel

from .llm import LLMClient


class RespuestaAgente(BaseModel):
    respuesta: str
    pasos: list[str]  # nombres de las tools ejecutadas, en orden


def ejecutar_agente(mensaje: str, llm: LLMClient, max_pasos: int = 5) -> RespuestaAgente:
    raise NotImplementedError("R3 pendiente: implementa app/agente.py")
