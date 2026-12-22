"""API del asistente de posventa de Voltio."""

from typing import Annotated

from fastapi import Body, FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from .agente import RespuestaAgente, ejecutar_agente
from .clasificador import Clasificacion, clasificar
from .flujo import ResultadoCaso, atender_caso
from .llm import ErrorModelo, MockLLM
from .rag import RespuestaRAG, responder
from .tools import TICKETS

app = FastAPI(title="Asistente de posventa de Voltio")
llm = MockLLM()  # aquí se conectaría un proveedor real


class Mensaje(BaseModel):
    mensaje: str = Field(min_length=1)


class Pregunta(BaseModel):
    pregunta: str = Field(min_length=1)


def ejemplo(**campos: str):
    return Body(examples=[campos])


@app.exception_handler(NotImplementedError)
def pendiente(_: Request, error: NotImplementedError) -> JSONResponse:
    return JSONResponse(status_code=501, content={"detail": str(error)})


@app.exception_handler(ErrorModelo)
def fallo_del_modelo(_: Request, error: ErrorModelo) -> JSONResponse:
    return JSONResponse(status_code=502, content={"detail": str(error)})


@app.get("/salud")
def salud() -> dict:
    return {"estado": "ok"}


@app.get("/tickets")
def ver_tickets() -> list[dict]:
    """Tickets creados desde que arrancó la API."""
    return TICKETS


@app.post("/clasificar", summary="R1. Clasificar un mensaje")
def r1(
    datos: Annotated[Mensaje, ejemplo(mensaje="¿Cuál es el plazo para devolver una licuadora?")],
) -> Clasificacion:
    return clasificar(datos.mensaje, llm)


@app.post("/preguntar", summary="R2. Responder con las políticas")
def r2(
    datos: Annotated[Pregunta, ejemplo(pregunta="¿Cuánto cuesta el envío?")],
) -> RespuestaRAG:
    return responder(datos.pregunta, llm)


@app.post("/agente", summary="R3. Atender con tools")
def r3(
    datos: Annotated[Mensaje, ejemplo(mensaje="¿Dónde está mi pedido VT-1001?")],
) -> RespuestaAgente:
    return ejecutar_agente(datos.mensaje, llm)


@app.post("/caso", summary="R4. Atender un caso completo")
def r4(
    datos: Annotated[Mensaje, ejemplo(mensaje="¿Puedo pagar en cuotas?")],
) -> ResultadoCaso:
    return atender_caso(datos.mensaje, llm)
