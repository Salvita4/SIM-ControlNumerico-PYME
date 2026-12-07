import httpx
import pytest

from simulacion.api.esquemas import ParametrosSimulacion
from simulacion.main import app


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.mark.anyio
async def test_salud() -> None:
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as cliente:
        respuesta = await cliente.get("/api/v1/salud")

    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "ok"


@pytest.mark.anyio
async def test_ejecutar_simulacion() -> None:
    solicitud = {
        "simulacion": {
            "iteraciones": 20,
            "semilla": 42,
            "primeraFila": 0,
            "cantidadFilas": 20,
        },
        "piezas": {
            "mediaExponencial": 200,
            "probPiezaUno": 0.23,
            "probPiezaDos": 0.37,
            "probPiezaTres": 0.4,
        },
        "maquinas": {
            "mediaPiezaUno": 150,
            "desviacionPiezaUno": 2,
            "mediaPiezaDos": 80,
            "desviacionPiezaDos": 3,
            "mediaPiezaTres": 82,
            "desviacionPiezaTres": 1,
        },
    }
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as cliente:
        respuesta = await cliente.post("/api/v1/simulaciones", json=solicitud)

    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert len(cuerpo["vectorEstado"]) == 20
    assert cuerpo["vectorEstado"][0]["evento"] == "inicio"


def test_rechaza_primera_fila_fuera_de_las_iteraciones() -> None:
    with pytest.raises(ValueError, match="primera fila debe ser menor"):
        ParametrosSimulacion(
            iteraciones=1_000_000,
            semilla=42,
            primeraFila=1_000_000,
            cantidadFilas=100,
        )



