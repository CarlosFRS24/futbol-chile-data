import json
from pathlib import Path

from psycopg.types.json import Jsonb

from db import conectar

CARPETA_RAW = Path("data/raw")

SQL_INSERT = """
    INSERT INTO raw.fixtures (fixture_id, league_id, season, payload, archivo_origen)
    VALUES (%s, %s, %s, %s, %s)
    ON CONFLICT (fixture_id) DO NOTHING
"""

archivos = sorted(CARPETA_RAW.glob("partidos_primera_*.json"))
if not archivos:
    raise SystemExit("No hay archivos de partidos en data/raw")

with conectar() as conn:
    with conn.cursor() as cur:
        for archivo in archivos:
            with open(archivo, encoding="utf-8") as f:
                datos = json.load(f)

            filas = [
                (
                    partido["fixture"]["id"],
                    partido["league"]["id"],
                    partido["league"]["season"],
                    Jsonb(partido),
                    archivo.name,
                )
                for partido in datos["response"]
            ]

            cur.executemany(SQL_INSERT, filas)
            print(f"{archivo.name}: {len(filas)} partidos leídos, {cur.rowcount} insertados")

print("Carga terminada.")