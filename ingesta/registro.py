import logging
from pathlib import Path

CARPETA_LOGS = Path("logs")


def obtener_logger(nombre):
    """Devuelve un logger que escribe en consola y en logs/ingesta.log."""
    CARPETA_LOGS.mkdir(exist_ok=True)
    logger = logging.getLogger(nombre)

    if logger.handlers:          # ya estaba configurado: no duplicar
        return logger

    logger.setLevel(logging.INFO)

    formato = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    consola = logging.StreamHandler()
    consola.setFormatter(formato)

    archivo = logging.FileHandler(CARPETA_LOGS / "ingesta.log", encoding="utf-8")
    archivo.setFormatter(formato)

    logger.addHandler(consola)
    logger.addHandler(archivo)
    return logger