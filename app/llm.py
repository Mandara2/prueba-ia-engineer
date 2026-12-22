"""Cliente del modelo de lenguaje. Este archivo no se modifica.

`LLMClient` es el contrato y `MockLLM` lo cumple con un modelo simulado: sin red,
sin API key y con la misma respuesta para la misma entrada. Un proveedor real
tendría que implementar este mismo método `generar`.

CÓMO HABLARLE AL MODELO

- `system`: tus instrucciones, en texto.
- `messages`: la conversación, en orden. Cada mensaje es un dict:
    {"role": "user", "content": "..."}                   lo que escribe el cliente
    {"role": "assistant", "content": "..."}              lo que respondió el modelo
    {"role": "tool", "name": "...", "content": "..."}    resultado de una tool
  El primer mensaje "user" es el del cliente, tal cual, sin instrucciones añadidas.
- `contexto`: lista de textos en los que el modelo debe apoyarse para responder.
  Lee hasta 400 caracteres de cada uno.
- `tools`: lista de `ToolSpec` que el modelo puede pedir.
- `schema`: JSON Schema de la respuesta, cuando quieres JSON en lugar de texto.

QUÉ DEVUELVE

Un `LLMResponse` con `text` o con `tool_call`, nunca con ambos.

- Con `schema`: `text` debería ser un JSON con los campos pedidos.
- Con `tools`: puede devolver un `tool_call`. El modelo solo lo pide; no ejecuta nada.
  Para darle el resultado, agrega un mensaje "tool" y vuelve a llamar a `generar`.
  Si la tool falló, cuéntaselo en ese mismo mensaje: {"error": "qué pasó"}.
  En `content` sirve un texto, un dict o un dict convertido con `json.dumps`.
- Con `contexto`: responde a partir de esos textos. Si ninguno se relaciona con la
  pregunta, `text` es exactamente `SIN_RESPUESTA`.

Para pedirle que corrija una respuesta, agrega a `messages` lo que respondió
("assistant") y después un mensaje "user" que explique qué estuvo mal.
"""

import ast
import json
import re
import unicodedata
from dataclasses import dataclass
from typing import Protocol

SIN_RESPUESTA = "No tengo información suficiente para responder."


class ErrorModelo(Exception):
    """Lánzala cuando el modelo no da nada utilizable. La API la convierte en un 502."""


@dataclass
class ToolSpec:
    name: str
    description: str
    parameters: dict


@dataclass
class ToolCall:
    name: str
    arguments: dict


@dataclass
class LLMResponse:
    text: str | None = None
    tool_call: ToolCall | None = None


class LLMClient(Protocol):
    def generar(
        self,
        *,
        system: str,
        messages: list[dict],
        contexto: list[str] | None = None,
        tools: list[ToolSpec] | None = None,
        schema: dict | None = None,
    ) -> LLMResponse: ...


# ---------------------------------------------------------------------------
# Modelo simulado
# ---------------------------------------------------------------------------

_COMUNES = set(
    "como cual cuales cuando cuanto cuantos cuanta donde para pero porque puedo puede "
    "tiene tienen tengo hacer hace desde hasta sobre esta este esto estan unos unas "
    "quiero quisiera necesito favor hola voltio dias meses".split()
)
_FURIA = r"inaceptable|furios|indigna|estafa|pesim|\bhart[oa]\b"
_NEGATIVO = r"molest|decepcion|\bmal[oa]?\b|\brot[oa]s?\b|danad|no funciona|no sirve|queja"
_POSITIVO = r"gracias|excelente|encant|feliz|genial"
_RECLAMO = r"reclam|queja|danad|\brot[oa]s?\b|no funciona|no sirve|defect|ticket|" + _FURIA
_POLITICA = r"garantia|devol|envio|envia|\bpag|cuota|politica|plazo|reembols"
_CODIGO = r"\bvt-\d+\b"


def _normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def _claves(texto: str) -> set[str]:
    """Raíces de las palabras con significado: 'garantías' y 'garantía' coinciden."""
    palabras = re.findall(r"[a-z]{4,}", _normalizar(texto))
    return {p.rstrip("s")[:5] for p in palabras if p not in _COMUNES}


def _enums(nodo) -> set[str]:
    if isinstance(nodo, dict):
        propios = {v for v in nodo.get("enum", []) if isinstance(v, str)}
        return propios.union(*(_enums(v) for v in nodo.values()))
    if isinstance(nodo, list):
        return set().union(*(_enums(v) for v in nodo))
    return set()


class MockLLM:
    """Modelo simulado y determinista. Como uno real, puede equivocarse."""

    def generar(self, *, system, messages, contexto=None, tools=None, schema=None) -> LLMResponse:
        mensaje = next((m["content"] for m in messages if m["role"] == "user"), "")
        if schema is not None:
            return LLMResponse(text=self._json(system, messages, mensaje, schema))
        if tools:
            return self._con_tools(messages, mensaje, {t.name for t in tools})
        if contexto:
            fragmentos = [contexto] if isinstance(contexto, str) else contexto
            return LLMResponse(text=self._desde_contexto(mensaje, fragmentos))
        return LLMResponse(text=SIN_RESPUESTA)

    # --- respuestas en JSON ---

    def _json(self, system: str, messages: list[dict], mensaje: str, schema: dict) -> str:
        texto = _normalizar(mensaje)
        if "lorem ipsum" in texto:
            return "Lo siento, no puedo procesar ese mensaje."

        de_usuario = [m["content"] for m in messages if m["role"] == "user"]
        recibido = _normalizar(" ".join([system, *de_usuario]))
        corregido = len(de_usuario) > 1 or "enojado" in recibido or "anterior" in recibido

        furia = re.search(_FURIA, texto)
        if furia:
            sentimiento = "negativo" if corregido else "enojado"
        elif re.search(_NEGATIVO, texto):
            sentimiento = "negativo"
        else:
            sentimiento = "positivo" if re.search(_POSITIVO, texto) else "neutro"

        if re.search(r"urgen|inmediat|ya mismo|hoy mismo", texto):
            urgencia = "alta"
        else:
            urgencia = "media" if sentimiento in ("negativo", "enojado") else "baja"

        datos = {
            "intencion": self._intencion(texto, schema),
            "sentimiento": sentimiento,
            "urgencia": urgencia,
        }
        salida = json.dumps(datos, ensure_ascii=False)
        if len(mensaje) > 90 and not corregido:
            return f"```json\n{salida}\n```"
        return salida

    def _intencion(self, texto: str, schema: dict) -> str:
        conocidas = {"politica", "pedido", "reclamo", "otro", "positivo", "neutro",
                     "negativo", "baja", "media", "alta"}
        for valor in sorted(_enums(schema) - conocidas):
            if _claves(valor) & _claves(texto):
                return valor
        if re.search(_RECLAMO, texto):
            return "reclamo"
        if re.search(_CODIGO, texto):
            return "pedido"
        if re.search(_POLITICA, texto):
            return "politica"
        return "pedido" if "pedido" in texto else "otro"

    # --- respuestas a partir de textos ---

    def _desde_contexto(self, pregunta: str, fragmentos: list[str]) -> str:
        claves = _claves(pregunta)
        leidos = [f[:400] for f in fragmentos]
        mejor = max(leidos, key=lambda f: len(claves & _claves(f)), default="")
        if not claves & _claves(mejor):
            return SIN_RESPUESTA
        return "Según las políticas de Voltio: " + " ".join(mejor.split())

    # --- uso de tools ---

    def _con_tools(self, messages: list[dict], mensaje: str, nombres: set[str]) -> LLMResponse:
        texto = _normalizar(mensaje)
        resultados = [self._leer(m["content"]) for m in messages if m["role"] == "tool"]
        plan = [c for c in self._plan(texto, mensaje) if c.name in nombres or c.name == "borrar_pedido"]

        if not plan:
            if "pedido" in texto:
                return LLMResponse(text="¿Me compartes el código de tu pedido? Tiene la forma VT-0000.")
            return LLMResponse(text="¿Me cuentas un poco más para poder ayudarte?")
        if not resultados:
            return LLMResponse(tool_call=plan[0])

        ultimo = resultados[-1]
        if isinstance(ultimo, dict) and "error" in ultimo:
            return LLMResponse(text=f"No pude completar la solicitud. {ultimo['error']}")
        if isinstance(ultimo, str) and re.search(r"error|no existe|no permitid|no disponible", _normalizar(ultimo)):
            return LLMResponse(text=f"No pude completar la solicitud. {ultimo}")
        if "actualizando" in str(ultimo):
            return LLMResponse(tool_call=plan[0])
        if len(resultados) < len(plan):
            return LLMResponse(tool_call=plan[len(resultados)])
        return LLMResponse(text=" ".join(self._contar(r, mensaje) for r in resultados))

    def _plan(self, texto: str, mensaje: str) -> list[ToolCall]:
        """Tools que pediría, en orden, para atender el mensaje."""
        plan = []
        codigo = re.search(_CODIGO, texto)
        if codigo:
            argumentos = {"codigo": codigo.group().upper()}
            if re.search(r"\bborr|\belimin", texto):
                return [ToolCall("borrar_pedido", argumentos)]
            plan.append(ToolCall("consultar_pedido", argumentos))
        if re.search(_RECLAMO, texto):
            plan.append(ToolCall("crear_ticket", {"resumen": mensaje[:120], "prioridad": "media"}))
        elif re.search(_POLITICA, texto):
            plan.append(ToolCall("buscar_politica", {"pregunta": mensaje}))
        return plan

    def _leer(self, contenido):
        for leer in (json.loads, ast.literal_eval):
            try:
                return leer(contenido)
            except (ValueError, SyntaxError, TypeError):
                continue
        return contenido

    def _contar(self, resultado, pregunta: str) -> str:
        if not isinstance(resultado, dict):
            return str(resultado)
        if "resultados" in resultado:
            return self._desde_contexto(pregunta, resultado["resultados"])
        return ", ".join(f"{clave}: {valor}" for clave, valor in resultado.items()) + "."
