"""R1. Clasifica el mensaje del cliente.

Esta versión funciona cuando el modelo responde bien. Falta validar su salida,
reintentar con un tope y terminar con `ErrorModelo` si no se recupera.
"""

import json

from pydantic import BaseModel

from .llm import LLMClient

ESQUEMA = {
    "type": "object",
    "properties": {
        "intencion": {"type": "string", "enum": ["politica", "pedido", "reclamo", "otro"]},
        "sentimiento": {"type": "string", "enum": ["positivo", "neutro", "negativo"]},
        "urgencia": {"type": "string", "enum": ["baja", "media", "alta"]},
    },
    "required": ["intencion", "sentimiento", "urgencia"],
}


class Clasificacion(BaseModel):
    intencion: str
    sentimiento: str
    urgencia: str


def clasificar(mensaje: str, llm: LLMClient) -> Clasificacion:
    respuesta = llm.generar(
        system="Clasifica el mensaje del cliente.",
        messages=[{"role": "user", "content": mensaje}],
        schema=ESQUEMA,
    )
    return Clasificacion(**json.loads(respuesta.text))
