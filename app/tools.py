"""Tools del agente: las funciones, su descripción para el modelo y la lista permitida."""

from . import rag
from .llm import ToolSpec

PEDIDOS = {
    "VT-1001": {"producto": "Licuadora de vaso", "estado": "en camino", "entrega": "en 2 días"},
    "VT-1002": {"producto": "Horno microondas", "estado": "entregado", "entrega": "hace 3 días"},
    "VT-1003": {"producto": "Aspiradora vertical", "estado": "en preparación", "entrega": "en 5 días"},
    "VT-1004": {"producto": "Nevera de 300 litros", "estado": "actualizando", "entrega": "sin fecha"},
}

TICKETS: list[dict] = []  # se vacía al reiniciar la API


def buscar_politica(pregunta: str) -> dict:
    """Usa la búsqueda que implementas en rag.py."""
    fragmentos = rag.buscar(pregunta)
    return {"resultados": [f"{f.documento}#{f.seccion}\n{f.texto}" for f in fragmentos]}


def consultar_pedido(codigo: str) -> dict:
    if codigo not in PEDIDOS:
        raise ValueError(f"No existe un pedido con el código {codigo}.")
    return {"codigo": codigo, **PEDIDOS[codigo]}


def crear_ticket(resumen: str, prioridad: str = "media") -> dict:
    ticket = {"ticket": f"T-{len(TICKETS) + 1:03d}", "resumen": resumen, "prioridad": prioridad}
    TICKETS.append(ticket)
    return ticket


FUNCIONES = {
    "buscar_politica": buscar_politica,
    "consultar_pedido": consultar_pedido,
    "crear_ticket": crear_ticket,
}


def _spec(nombre: str, descripcion: str, **campos: str) -> ToolSpec:
    propiedades = {c: {"type": "string", "description": d} for c, d in campos.items()}
    esquema = {"type": "object", "properties": propiedades, "required": list(campos)}
    return ToolSpec(nombre, descripcion, esquema)


ESPECIFICACIONES = [
    _spec("buscar_politica", "Busca en las políticas de la tienda.", pregunta="Duda del cliente"),
    _spec("consultar_pedido", "Consulta el estado de un pedido.", codigo="Código, como VT-1001"),
    _spec(
        "crear_ticket",
        "Registra un caso para que lo revise una persona.",
        resumen="Qué pasó, en una frase",
        prioridad="baja, media o alta",
    ),
]
