import json
import os
import time
from urllib.request import urlopen

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

# API gratuita, sin clave. Devuelve cuánto vale 1 DOP en otras monedas.
API_URL = "https://open.er-api.com/v6/latest/DOP"
CACHE_SEGUNDOS = 600  # evita llamar a la API en cada visita
MONEDAS = {"DOP": "Peso dominicano", "USD": "Dólar", "EUR": "Euro"}

_cache = {"datos": None, "ts": 0.0}


def obtener_tasas():
    """Devuelve {'DOP': 1, 'USD': ..., 'EUR': ...} (valor de 1 DOP) y metadatos."""
    ahora = time.time()
    if _cache["datos"] and ahora - _cache["ts"] < CACHE_SEGUNDOS:
        return _cache["datos"]
    try:
        with urlopen(API_URL, timeout=5) as r:
            data = json.load(r)
        rates = data["rates"]
        datos = {
            "tasas": {"DOP": 1.0, "USD": rates["USD"], "EUR": rates["EUR"]},
            "actualizado": data.get("time_last_update_utc", ""),
            "error": None,
        }
        _cache.update(datos=datos, ts=ahora)
        return datos
    except Exception as exc:  # red caída, API caída, JSON inesperado...
        if _cache["datos"]:
            return {**_cache["datos"], "error": "Mostrando la última tasa guardada."}
        return {"tasas": None, "actualizado": "", "error": f"No se pudo obtener la tasa: {exc}"}


def convertir(monto, origen, tasas):
    """Convierte 'monto' de 'origen' a todas las monedas, usando DOP como base."""
    en_dop = monto / tasas[origen]
    return {m: en_dop * tasas[m] for m in MONEDAS}


@app.get("/")
def home():
    info = obtener_tasas()
    origen = request.args.get("origen", "USD")
    if origen not in MONEDAS:
        origen = "USD"
    try:
        monto = float(request.args.get("monto", 1))
    except ValueError:
        monto = 1.0

    resultados = None
    precios = None
    if info["tasas"]:
        resultados = convertir(monto, origen, info["tasas"])
        # Cuántos pesos cuesta 1 dólar / 1 euro
        precios = {m: 1 / info["tasas"][m] for m in ("USD", "EUR")}

    return render_template(
        "index.html",
        monedas=MONEDAS,
        monto=monto,
        origen=origen,
        resultados=resultados,
        precios=precios,
        actualizado=info["actualizado"],
        error=info["error"],
    )


@app.get("/api/tasas")
def api_tasas():
    info = obtener_tasas()
    if not info["tasas"]:
        return jsonify(error=info["error"]), 503
    t = info["tasas"]
    return jsonify(
        dop_por_usd=round(1 / t["USD"], 4),
        dop_por_eur=round(1 / t["EUR"], 4),
        actualizado=info["actualizado"],
    )


@app.get("/health")
def health():
    return jsonify(status="ok"), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 8000)), debug=True)
