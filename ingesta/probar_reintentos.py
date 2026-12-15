import logging
import time

import requests

from api import crear_sesion

# Muestra los mensajes internos de urllib3, incluidos los reintentos
logging.basicConfig(level=logging.DEBUG, format="%(asctime)s | %(message)s")

sesion = crear_sesion()
inicio = time.time()

try:
    sesion.get("https://httpbin.org/status/503", timeout=30)
except requests.exceptions.RetryError as error:
    print(f"\nSe rindió después de los reintentos: {error}")

print(f"Tiempo total: {time.time() - inicio:.1f} segundos")