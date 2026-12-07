from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from simulacion.api.rutas import router
from simulacion.config import obtener_configuracion


def crear_aplicacion() -> FastAPI:
    configuracion = obtener_configuracion()
    aplicacion = FastAPI(
        title=configuracion.nombre,
        version=configuracion.version,
        description="API para ejecutar simulaciones de un sistema de mecanizado.",
    )
    aplicacion.add_middleware(
        CORSMiddleware,
        allow_origins=configuracion.origenes_cors,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    aplicacion.include_router(router, prefix="/api/v1")
    return aplicacion


app = crear_aplicacion()

