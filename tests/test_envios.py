from datetime import date

from app.envios import cuotas_con_envio_reciente, registrar_envios
from app.recordatorios import recordatorios_para

FECHA = date(2026, 12, 1)
CUOTA_MATEO = 22  # cuota de Mateo Araya, vencida el 25 de noviembre
CUOTA_LUCAS = 26  # cuota de Lucas Soto, vence el 3 de diciembre


def test_envio_bloquea_los_dos_dias_siguientes(conn):
    registrar_envios(conn, [(CUOTA_MATEO, "vencida")], FECHA)

    assert CUOTA_MATEO in cuotas_con_envio_reciente(conn, date(2026, 12, 2))
    assert CUOTA_MATEO in cuotas_con_envio_reciente(conn, date(2026, 12, 3))


def test_envio_deja_de_bloquear_al_tercer_dia(conn):
    registrar_envios(conn, [(CUOTA_MATEO, "vencida")], FECHA)

    assert CUOTA_MATEO not in cuotas_con_envio_reciente(conn, date(2026, 12, 4))


def test_cuota_vuelve_a_recibir_recordatorio_al_tercer_dia(conn):
    registrar_envios(conn, [(CUOTA_MATEO, "vencida")], FECHA)
    ids = {r["cuota_id"] for r in recordatorios_para(conn, date(2026, 12, 4))}

    assert CUOTA_MATEO in ids


def test_registrar_dos_veces_el_mismo_dia_no_duplica(conn):
    registrar_envios(conn, [(CUOTA_MATEO, "vencida")], FECHA)
    registrar_envios(conn, [(CUOTA_MATEO, "vencida")], FECHA)

    filas = conn.execute(
        "SELECT COUNT(*) FROM recordatorios_enviados WHERE cuota_id = ?", (CUOTA_MATEO,)
    ).fetchone()
    assert filas[0] == 1


def test_envio_de_una_cuota_no_bloquea_otra(conn):
    registrar_envios(conn, [(CUOTA_MATEO, "vencida")], FECHA)

    assert CUOTA_LUCAS not in cuotas_con_envio_reciente(conn, FECHA)
