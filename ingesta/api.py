import os
import json
from datetime import datetime
from pathlib import Path
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("API_FOOTBALL_KEY")
if not API_KEY:
    raise SystemExit("No encontré API_FOOTBALL_KEY. ¿Creaste el archivo .env?")

BASE_URL = "https://v3.football.api-sports.io"
HEADERS = {"x-apisports-key": API_KEY}
CARPETA_RAW = Path("data/raw")

def crear_sesion():
    """Sesión HTTP que reintenta sola los errores pasajeros."""
    reintentos = Retry(
        total=3,                                    # hasta 3 reintentos
        backoff_factor=2,                           # espera creciente: ~2, 4, 8 segundos
        status_forcelist=[429, 500, 502, 503, 504], # solo errores pasajeros
        allowed_methods=["GET"],                    # solo métodos seguros
        respect_retry_after_header=True,            # si la API dice "espera X segundos", obedece
    )
    sesion = requests.Session()
    sesion.mount("https://", HTTPAdapter(max_retries=reintentos))
    return sesion


SESION = crear_sesion()

class ErrorAPI(Exception):
    """Error que devuelve la API dentro de una respuesta 200."""


def consultar(endpoint, params=None):
    """Hace una petición a la API. Lanza ErrorAPI si vienen errores en la respuesta."""
    respuesta = SESION.get(
        f"{BASE_URL}/{endpoint}", headers=HEADERS, params=params, timeout=30
    )
    respuesta.raise_for_status()
    datos = respuesta.json()
    if datos.get("errors"):
        raise ErrorAPI(datos["errors"])
    return datos


def guardar_raw(datos, nombre):
    """Guarda la respuesta cruda con fecha y hora en el nombre."""
    CARPETA_RAW.mkdir(parents=True, exist_ok=True)
    marca = datetime.now().strftime("%Y%m%d_%H%M%S")
    ruta = CARPETA_RAW / f"{nombre}_{marca}.json"
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
    return ruta