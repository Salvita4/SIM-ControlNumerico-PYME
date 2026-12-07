"""Fotografias independientes que forman el vector de estado."""

from dataclasses import dataclass

from simulacion.dominio.estados import EstadoPieza, EstadoTorno, TipoEvento


@dataclass(frozen=True, slots=True)
class CeldasLlegada:
    rndLlegada: float | None = None
    tiempoLlegada: float | None = None
    proximaLlegada: float | None = None
    rndTipoPieza: float | None = None
    tipoPieza: int | None = None


@dataclass(frozen=True, slots=True)
class EstadoPiezaVector:
    id: int
    tipo: int
    estado: EstadoPieza
    inicioEspera: float
    finEspera: float | None


@dataclass(frozen=True, slots=True)
class EstadoTornoVector:
    numero: int
    estado: EstadoTorno
    ultimoTipo: int | None
    finReprogramacion: float | None
    rndMecanizado: tuple[float, float] | None
    usoNormalReservada: bool
    tiempoMecanizado: float | None
    finMecanizado: float | None
    desperdicioAcumulado: float
    proximaDescarga: float | None
    finDescarga: float | None
    tiempoRestantePieza: float
    cargaDesperdicio: float
    piezaActual: int | None


@dataclass(frozen=True, slots=True)
class FilaVectorEstado:
    iteracion: int
    evento: TipoEvento
    numeroTornoEvento: int | None
    reloj: float
    llegada: CeldasLlegada
    colaGeneral: tuple[int, ...]
    alimentadorTorno1: tuple[int, ...]
    alimentadorTorno2: tuple[int, ...]
    torno1: EstadoTornoVector
    torno2: EstadoTornoVector
    tiempoOciosoTorno1: float
    tiempoOciosoTorno2: float
    piezas: tuple[EstadoPiezaVector, ...]
    tiempoMaximoEspera: float
    normalBoxMullerPendiente: float | None

