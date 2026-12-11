from psycopg.types.json import Jsonb

import time
from api import consultar, guardar_raw
from db import conectar

MARGEN_SEGURIDAD = 10
MAX_PARTIDOS_POR_EJECUCION = 80
PAUSA_SEGUNDOS = 7   # prueba con 1; después lo subimos

SQL_PENDIENTES = """
    SELECT f.fixture_id
    FROM raw.fixtures f
    LEFT JOIN raw.fixture_details d ON d.fixture_id = f.fixture_id
    WHERE d.fixture_id IS NULL
    ORDER BY f.fixture_id
"""

SQL_INSERT = """
    INSERT INTO raw.fixture_details (fixture_id, payload, archivo_origen)
    VALUES (%s, %s, %s)
    ON CONFLICT (fixture_id) DO NOTHING
"""


def consultas_disponibles():
    """Pregunta a /status cuántas consultas quedan hoy, descontando el margen."""
    cuota = consultar("status")["response"]["requests"]
    return cuota["limit_day"] - cuota["current"] - MARGEN_SEGURIDAD


# 1) ¿Qué falta?
with conectar() as conn:
    pendientes = [fila[0] for fila in conn.execute(SQL_PENDIENTES).fetchall()]

print(f"Partidos sin detalle: {len(pendientes)}")
if not pendientes:
    raise SystemExit("No hay nada pendiente. Todo al día.")

# 2) ¿Cuánto puedo gastar hoy?
disponibles = consultas_disponibles()
cantidad = min(len(pendientes), disponibles, MAX_PARTIDOS_POR_EJECUCION)
print(f"Consultas disponibles: {disponibles} | Procesaré: {cantidad}")

if cantidad <= 0:
    raise SystemExit("Sin cuota disponible por hoy. Vuelve a correrlo mañana.")

# 3) Un partido por consulta, cada uno en su propia transacción
for numero, fixture_id in enumerate(pendientes[:cantidad], start=1):
    datos = consultar("fixtures", params={"id": fixture_id})
    ruta = guardar_raw(datos, f"detalle_{fixture_id}")

    filas = [(p["fixture"]["id"], Jsonb(p), ruta.name) for p in datos["response"]]
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.executemany(SQL_INSERT, filas)

    print(f"[{numero}/{cantidad}] Partido {fixture_id}: {len(filas)} recibido(s), {cur.rowcount} insertado(s)")
    time.sleep(PAUSA_SEGUNDOS)

print("Ejecución terminada.")