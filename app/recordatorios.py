"""Recordatorios de pago que reciben los apoderados por correo."""

import sqlite3
from datetime import date, timedelta

from app.envios import cuotas_con_envio_reciente

AVISO_PREVIO = timedelta(days=3)
ATRASO_MAXIMO = timedelta(days=30)

CONSULTA = """
    SELECT c.id AS cuota_id,
           ap.nombre AS apoderado,
           ap.email,
           al.nombre AS alumno,
           co.nombre AS colegio,
           co.remitente,
           co.link_pago,
           c.periodo,
           c.monto_clp,
           c.vencimiento
      FROM cuotas c
      JOIN alumnos al ON al.id = c.alumno_id
      JOIN apoderados ap ON ap.id = al.apoderado_id
      JOIN colegios co ON co.id = al.colegio_id
     WHERE c.estado = 'pendiente'
       AND c.vencimiento BETWEEN ? AND ?
     ORDER BY ap.nombre, c.vencimiento, al.nombre
"""


def recordatorios_para(conn: sqlite3.Connection, fecha: date) -> list[dict]:
    """Recordatorios que salen en `fecha`: cuotas pendientes que vencen en los
    próximos tres días o que llevan entre 1 y 30 días vencidas, y que no
    recibieron un recordatorio en los últimos tres días."""
    filas = conn.execute(CONSULTA, (fecha - ATRASO_MAXIMO, fecha + AVISO_PREVIO))
    recientes = cuotas_con_envio_reciente(conn, fecha)
    recordatorios = []
    for fila in filas:
        if fila["cuota_id"] in recientes:
            continue
        tipo = "por_vencer" if fila["vencimiento"] >= fecha else "vencida"
        recordatorios.append({**dict(fila), "tipo": tipo})
    return recordatorios


def agrupar_por_apoderado(recordatorios: list[dict]) -> list[dict]:
    """Un correo por apoderado y colegio, con todas sus cuotas. Se agrupa por
    colegio porque cada colegio tiene su propio remitente y link de pago."""
    grupos: dict[tuple[str, str], dict] = {}
    for r in recordatorios:
        clave = (r["email"], r["colegio"])
        if clave not in grupos:
            grupos[clave] = {
                "apoderado": r["apoderado"],
                "email": r["email"],
                "colegio": r["colegio"],
                "remitente": r["remitente"],
                "link_pago": r["link_pago"],
                "cuotas": [],
            }
        grupos[clave]["cuotas"].append({
            "cuota_id": r["cuota_id"],
            "alumno": r["alumno"],
            "periodo": r["periodo"],
            "monto_clp": r["monto_clp"],
            "vencimiento": r["vencimiento"],
            "tipo": r["tipo"],
        })
    return list(grupos.values())
