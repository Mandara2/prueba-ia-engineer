# Asistente de posventa de Voltio

**Voltio** es una tienda ficticia de electrodomésticos. Su equipo de posventa recibe muchos mensajes repetidos: dudas de garantía, preguntas por pedidos y reclamos. Quiere un asistente que entienda qué necesita el cliente y cómo se siente, responda con las políticas de la tienda sin inventar, consulte pedidos, cree tickets y pase a una persona los casos delicados. Tú vas a construirlo.

## Reglas

- Tienes **40 minutos** de código. Después harás una demostración corta y responderás preguntas.
- Puedes usar IA, documentación y guías. **Tendrás que explicar todo lo que entregues** y hacer un cambio pequeño sin IA.
- No necesitas API key: el modelo es simulado y puede equivocarse, como uno real. `app/llm.py` explica cómo hablarle. No modifiques ese archivo; el resto sí puedes cambiarlo.

## Cómo arrancar

Necesitas Python 3.11 o superior. Ejecuta los comandos en la carpeta del proyecto.

PowerShell (Windows):

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest
.venv\Scripts\python -m uvicorn app.main:app --reload
```

bash (macOS y Linux; en Ubuntu puede hacer falta `sudo apt install python3-venv`):

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest
.venv/bin/python -m uvicorn app.main:app --reload
```

Abre http://localhost:8000/docs, elige un endpoint, pulsa **Try it out** y luego **Execute**. Ya hay un ejemplo escrito en cada uno. Lo que falta por implementar responde `501`.

## El flujo

```text
mensaje -> clasificar -> reglas -> humano   crea un ticket
             (R1)         (R4)  -> rag      responde con las políticas (R2)
                                -> agente   usa tools (R3)
                                -> aclarar  pide más información
```

## Los 5 requerimientos

Avanza en orden. **Es mejor tener tres bien entendidos que cinco a medias.**

### R1. Clasificar (6 min) · `app/clasificador.py`

Ya funciona cuando el modelo responde bien. Valida su salida, reintenta con un tope si no cumple y, si no se recupera, lanza `ErrorModelo` para que la API responda `502`. Nunca un `500`.

- `intencion`: `politica`, `pedido`, `reclamo` u `otro`
- `sentimiento`: `positivo`, `neutro` o `negativo`
- `urgencia`: `baja`, `media` o `alta`

```text
POST /clasificar  {"mensaje": "¿Cuál es el plazo para devolver una licuadora?"}
-> {"intencion": "politica", "sentimiento": "neutro", "urgencia": "baja"}
```

### R2. Responder con fuentes (10 min) · `app/rag.py`

Divide los documentos de `data/politicas/` en fragmentos, busca los relevantes, responde solo con ellos y cita de dónde salió la respuesta. Basta con buscar por palabras. Si la respuesta no está, dilo y devuelve `fuentes: []`.

```text
POST /preguntar  {"pregunta": "¿Cuánto cuesta el envío?"}
-> {"respuesta": "... El envío cuesta $15.000 ...", "fuentes": ["envios#Costos"]}
```

### R3. Agente con tools (10 min) · `app/agente.py`

El modelo pide una tool, tu código la ejecuta, le devuelve el resultado y repite hasta tener respuesta. Las tools ya están en `app/tools.py`. Tu código controla al modelo:

- hay un máximo de pasos; al llegar a él, el cliente recibe un mensaje claro;
- solo se ejecutan tools de la lista permitida;
- si una tool falla o el pedido no existe, el cliente no ve un error técnico.

```text
POST /agente  {"mensaje": "¿Dónde está mi pedido VT-1001?"}
-> {"respuesta": "... en camino ...", "pasos": ["consultar_pedido"]}
```

### R4. Caso completo (5 min) · `app/flujo.py`

Une lo anterior con reglas en código, evaluadas en este orden:

1. Sentimiento negativo y urgencia alta: crea **un solo** ticket, ruta `humano`.
2. Intención `politica`: responde con R2, ruta `rag`.
3. Intención `pedido` o `reclamo`: usa R3, ruta `agente`.
4. Intención `otro`: pide más información, ruta `aclarar`.

`fuentes` solo se llena en la ruta `rag`. En `GET /tickets` ves los tickets creados.

```text
POST /caso  {"mensaje": "¿Puedo pagar en cuotas?"}
-> {"clasificacion": {...}, "ruta": "rag", "respuesta": "...", "pasos": [], "fuentes": ["pagos#Cuotas"]}
```

### R5. Evaluar (4 min) · `evals/`

`python -m evals.run` (con el Python de `.venv`) ya recorre los casos. Completa la comparación, muestra cuáles pasan y cuáles fallan, da un total y agrega **un caso tuyo** a `casos.jsonl`.

## Qué entregar

El código y `NOTAS.md` con sus cuatro respuestas de una línea.

## Qué se valora

Que funcione al probarlo por la API, que entiendas tus decisiones, que el código sea sencillo y que cuentes con honestidad qué falta y qué hizo la IA.
