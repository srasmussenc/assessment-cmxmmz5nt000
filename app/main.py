from datetime import date
from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel

from app.db import cargar_datos_demo, conectar
from app.envios import registrar_envios
from app.recordatorios import agrupar_por_apoderado, recordatorios_para

app = FastAPI(title="recordatorios")


class EnvioRealizado(BaseModel):
    cuota_id: int
    tipo: Literal["por_vencer", "vencida"]


@app.get("/recordatorios")
def listar_recordatorios(fecha: date | None = None) -> list[dict]:
    """Correos que salen en `fecha` (por defecto, hoy), agrupados por apoderado y colegio."""
    conn = conectar()
    try:
        cargar_datos_demo(conn)
        return agrupar_por_apoderado(recordatorios_para(conn, fecha or date.today()))
    finally:
        conn.close()


@app.post("/envios", status_code=204)
def marcar_enviados(envios: list[EnvioRealizado], fecha: date | None = None) -> None:
    """Lo llama el servicio que manda los correos, con las cuotas que ya salieron."""
    conn = conectar()
    try:
        cargar_datos_demo(conn)
        registrar_envios(conn, [(e.cuota_id, e.tipo) for e in envios], fecha or date.today())
    finally:
        conn.close()
