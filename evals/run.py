"""R5. Arnés de evaluación. Se ejecuta con: python -m evals.run

Cada línea de casos.jsonl trae la ruta de la API, la entrada y lo esperado.
`esperado` puede tener una o varias de estas claves, y deben cumplirse todas:

- "campos":   valores exactos que debe traer la salida.
- "contiene": texto que debe aparecer en `respuesta`.
- "fuente":   fuente que debe estar en la lista `fuentes`.
"""

import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

CASOS = Path(__file__).with_name("casos.jsonl")


def cargar_casos() -> list[dict]:
    lineas = CASOS.read_text(encoding="utf-8").splitlines()
    return [json.loads(linea) for linea in lineas if linea.strip()]


def cumple(esperado: dict, salida: dict) -> bool:
    raise NotImplementedError("R5 pendiente: completa evals/run.py")


def main() -> None:
    cliente = TestClient(app, raise_server_exceptions=False)
    for caso in cargar_casos():
        respuesta = cliente.post(caso["ruta"], json=caso["entrada"])
        # Falta: comparar con `cumple`, mostrar si pasa o falla y dar el total.
        print(f"{caso['id']}: estado {respuesta.status_code}, sin comparar")


if __name__ == "__main__":
    main()
