"""Registro de los recordatorios enviados, para respetar la cadencia entre envíos."""

import sqlite3
from datetime import date, timedelta

# Una cuota recibe un recordatorio como máximo cada tres días.
CADENCIA = timedelta(days=3)


def cuotas_con_envio_reciente(conn: sqlite3.Connection, fecha: date) -> set[int]:
    """Cuotas que recibieron un recordatorio dentro de la cadencia antes de `fecha`.
    Un envío el día d permite volver a enviar el día d + 3."""
    filas = conn.execute(
        "SELECT DISTINCT cuota_id FROM recordatorios_enviados WHERE fecha_envio > ?",
        (fecha - CADENCIA,),
    )
    return {fila["cuota_id"] for fila in filas}


def registrar_envios(conn: sqlite3.Connection, pares: list[tuple[int, str]], fecha: date) -> None:
    """Registra los envíos (cuota_id, tipo) del día `fecha`. Repetir el mismo día no hace nada."""
    with conn:
        conn.executemany(
            "INSERT OR IGNORE INTO recordatorios_enviados (cuota_id, tipo, fecha_envio)"
            " VALUES (?, ?, ?)",
            [(cuota_id, tipo, fecha) for cuota_id, tipo in pares],
        )
