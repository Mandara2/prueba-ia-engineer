"""Comprueban que la API arranca y respeta los contratos, antes y después de implementar."""

import pytest
from fastapi.testclient import TestClient

from app.main import app

cliente = TestClient(app)


def test_salud():
    assert cliente.get("/salud").json() == {"estado": "ok"}


def test_clasificar():
    r = cliente.post("/clasificar", json={"mensaje": "¿Cuánto cuesta el envío?"})
    assert r.status_code == 200
    assert set(r.json()) == {"intencion", "sentimiento", "urgencia"}


@pytest.mark.parametrize(
    "ruta, entrada, campos",
    [
        ("/preguntar", {"pregunta": "¿Cuánto cuesta el envío?"}, {"respuesta", "fuentes"}),
        ("/agente", {"mensaje": "¿Dónde está mi pedido VT-1001?"}, {"respuesta", "pasos"}),
        (
            "/caso",
            {"mensaje": "¿Cuánto cuesta el envío?"},
            {"clasificacion", "ruta", "respuesta", "pasos", "fuentes"},
        ),
    ],
)
def test_contrato(ruta, entrada, campos):
    r = cliente.post(ruta, json=entrada)
    assert r.status_code in (200, 501)
    if r.status_code == 501:
        assert "pendiente" in r.json()["detail"]
    else:
        assert set(r.json()) == campos
