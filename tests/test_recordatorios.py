from datetime import date

from app.envios import registrar_envios
from app.recordatorios import agrupar_por_apoderado, recordatorios_para

FECHA = date(2026, 12, 1)


def de(apoderado, recordatorios):
    return [r for r in recordatorios if r["apoderado"] == apoderado]


def test_cuota_vencida_recibe_recordatorio(conn):
    recordatorios = de("Felipe Araya", recordatorios_para(conn, FECHA))

    assert len(recordatorios) == 1
    assert recordatorios[0]["tipo"] == "vencida"
    assert recordatorios[0]["link_pago"] == "https://pagos.toku.example/cordillera-azul-puente-alto"


def test_cuota_pagada_no_recibe_recordatorio(conn):
    assert de("Sofía Herrera", recordatorios_para(conn, FECHA)) == []


def test_cuota_anulada_no_recibe_recordatorio(conn):
    assert de("Andrea Lagos", recordatorios_para(conn, FECHA)) == []


def test_cuota_en_proceso_no_recibe_recordatorio(conn):
    # Marcela Díaz, Paula Muñoz y Tomás Reyes tienen cuotas en proceso de pago.
    for apoderado in ("Marcela Díaz", "Paula Muñoz", "Tomás Reyes"):
        assert de(apoderado, recordatorios_para(conn, FECHA)) == [], apoderado


def test_cuota_que_vence_en_tres_dias_es_por_vencer(conn):
    recordatorios = de("Rodrigo Soto", recordatorios_para(conn, FECHA))

    assert len(recordatorios) == 3
    assert {r["tipo"] for r in recordatorios} == {"por_vencer"}


def test_cuota_que_vence_en_mas_de_tres_dias_no_recibe_recordatorio(conn):
    # El 29 de noviembre el aviso cubre hasta el 2 de diciembre; las cuotas del 3 no entran.
    assert de("Rodrigo Soto", recordatorios_para(conn, date(2026, 11, 29))) == []


def test_agrupa_cuotas_del_mismo_apoderado_y_colegio(conn):
    grupos = agrupar_por_apoderado(recordatorios_para(conn, FECHA))
    soto = {g["colegio"]: g for g in grupos if g["apoderado"] == "Rodrigo Soto"}

    # Rodrigo tiene dos hijos en La Florida (un correo con dos cuotas) y uno en Ñuñoa.
    assert len(soto) == 2
    assert len(soto["Cordillera Azul La Florida"]["cuotas"]) == 2
    assert len(soto["Cordillera Azul Ñuñoa"]["cuotas"]) == 1


def test_grupo_trae_remitente_y_link_del_colegio(conn):
    grupos = agrupar_por_apoderado(recordatorios_para(conn, FECHA))
    felipe = next(g for g in grupos if g["apoderado"] == "Felipe Araya")

    assert felipe["remitente"] == "Colegio Cordillera Azul Puente Alto"
    assert felipe["link_pago"] == "https://pagos.toku.example/cordillera-azul-puente-alto"


def test_cuota_con_envio_reciente_no_aparece(conn):
    registrar_envios(conn, [(22, "vencida")], FECHA)  # cuota de Mateo Araya

    assert de("Felipe Araya", recordatorios_para(conn, FECHA)) == []
