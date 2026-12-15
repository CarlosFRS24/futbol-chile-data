import time

from psycopg.types.json import Jsonb

from api import consultar, guardar_raw
from db import conectar
from ejecuciones import iniciar_ejecucion, finalizar_ejecucion
from registro import obtener_logger

PROCESO = "descargar_detalle"
MARGEN_SEGURIDAD = 10
MAX_PARTIDOS_POR_EJECUCION = 80
PAUSA_SEGUNDOS = 7

log = obtener_logger(PROCESO)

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


def ejecutar(progreso):
    """Descarga el detalle de los partidos pendientes. Actualiza 'progreso' a medida que avanza."""
    with conectar() as conn:
        pendientes = [fila[0] for fila in conn.execute(SQL_PENDIENTES).fetchall()]

    log.info("Partidos sin detalle: %s", len(pendientes))
    if not pendientes:
        log.info("No hay nada pendiente. Todo al día.")
        return

    disponibles = consultas_disponibles()
    cantidad = min(len(pendientes), disponibles, MAX_PARTIDOS_POR_EJECUCION)
    log.info("Consultas disponibles: %s | Procesaré: %s", disponibles, cantidad)

    if cantidad <= 0:
        log.warning("Sin cuota disponible por hoy. Vuelve a correrlo mañana.")
        return

    for numero, fixture_id in enumerate(pendientes[:cantidad], start=1):
        datos = consultar("fixtures", params={"id": fixture_id})
        ruta = guardar_raw(datos, f"detalle_{fixture_id}")

        filas = [(p["fixture"]["id"], Jsonb(p), ruta.name) for p in datos["response"]]
        if not filas:
            log.warning("Partido %s: la API no devolvió datos", fixture_id)

        with conectar() as conn:
            with conn.cursor() as cur:
                cur.executemany(SQL_INSERT, filas)
                progreso["insertados"] += cur.rowcount

        log.info("[%s/%s] Partido %s: %s insertado(s)", numero, cantidad, fixture_id, cur.rowcount)
        time.sleep(PAUSA_SEGUNDOS)


if __name__ == "__main__":
    progreso = {"insertados": 0}
    ejecucion_id = iniciar_ejecucion(PROCESO)
    log.info("Inicio de la ejecución %s", ejecucion_id)

    try:
        ejecutar(progreso)
    except (Exception, KeyboardInterrupt) as error:
        log.exception("La ejecución %s falló", ejecucion_id)
        finalizar_ejecucion(ejecucion_id, "error", progreso["insertados"], repr(error))
        raise SystemExit(1)
    else:
        finalizar_ejecucion(ejecucion_id, "ok", progreso["insertados"])
        log.info("Fin de la ejecución %s: %s partidos insertados", ejecucion_id, progreso["insertados"])