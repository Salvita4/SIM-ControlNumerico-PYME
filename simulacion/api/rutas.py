from fastapi import APIRouter
from fastapi.encoders import jsonable_encoder

from simulacion.api.esquemas import (
    EstadoServicio,
    RespuestaSimulacion,
    SolicitudSimulacion,
)
from simulacion.config import obtener_configuracion
from simulacion.motor.simulador import Simulador

router = APIRouter()


@router.get("/salud", response_model=EstadoServicio, tags=["sistema"])
async def consultar_salud() -> EstadoServicio:
    configuracion = obtener_configuracion()
    return EstadoServicio(estado="ok", version=configuracion.version)


@router.post(
    "/simulaciones",
    response_model=RespuestaSimulacion,
    tags=["simulacion"],
)
async def ejecutar_simulacion(solicitud: SolicitudSimulacion) -> RespuestaSimulacion:
    simulador = Simulador(
        parametrosSimulacion=solicitud.simulacion,
        parametrosPiezas=solicitud.piezas,
        parametrosMaquinas=solicitud.maquinas,
        parametrosEuler=solicitud.euler,
        parametrosTornos=solicitud.tornos,
    )
    vector = simulador.simular()
    return RespuestaSimulacion(
        vectorEstado=jsonable_encoder(vector),
        piezasProcesadas=simulador.piezasProcesadas,
    )

