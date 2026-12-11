import os

import psycopg
from dotenv import load_dotenv

load_dotenv()

def conectar():
    """Abre una conexión a POSTGRESQL usando las variables de entorno definidas en el archivo .env"""
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )