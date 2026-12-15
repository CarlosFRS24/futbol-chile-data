from db import conectar


def iniciar_ejecucion(proceso):
    """Registra el inicio de una ejecución y devuelve su ID."""
    with conectar() as conn:
        fila = conn.execute(
            "INSERT INTO auditoria.ejecuciones (proceso) VALUES (%s) RETURNING ejecucion_id",
            (proceso,),
        ).fetchone()
    return fila[0]


def finalizar_ejecucion(ejecucion_id, estado, registros, mensaje_error=None):
    """Registra el fin de una ejecución con su resultado."""
    with conectar() as conn:
        conn.execute(
            """
            UPDATE auditoria.ejecuciones
            SET fin = now(),
                estado = %s,
                registros_insertados = %s,
                mensaje_error = %s
            WHERE ejecucion_id = %s
            """,
            (estado, registros, mensaje_error, ejecucion_id),
        )