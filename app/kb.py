"""Lee las políticas de la tienda. Entrega cada documento completo, sin dividir."""

from dataclasses import dataclass
from pathlib import Path

CARPETA = Path(__file__).resolve().parents[1] / "data" / "politicas"


@dataclass
class Documento:
    nombre: str  # nombre del archivo sin extensión, por ejemplo "envios"
    texto: str  # contenido completo en markdown


def cargar_documentos() -> list[Documento]:
    archivos = sorted(CARPETA.glob("*.md"))
    return [Documento(a.stem, a.read_text(encoding="utf-8")) for a in archivos]
