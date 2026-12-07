"""Torno de control numerico y su alimentador FIFO."""

import math
from collections import deque

from simulacion.dominio.estados import EstadoPieza, EstadoTorno
from simulacion.dominio.pieza import Pieza


class Torno:
    def __init__(
        self,
        idTorno: int,
        reprogramacion: float,
        descarga: float,
        capacidadAlimentador: int = 3,
    ):
        self.numero = idTorno
        self.estado = EstadoTorno.LIBRE
        self.tiempoReprogramacion = reprogramacion
        self.tiempoDescarga = descarga
        self.capacidadAlimentador = capacidadAlimentador
        self.alimentador: deque[Pieza] = deque()

        # Infinito significa que el evento esta desprogramado.
        self.finReprogramacion = math.inf
        self.finMecanizado = math.inf
        self.proximaDescarga = math.inf
        self.finDescarga = math.inf

        self.tiempoRestantePiezaActual = 0.0
        self.desperdicioAcumulado = 0.0
        self.piezaActual: Pieza | None = None
        self.ultimoTipo: int | None = None
        self.tiempoOcioso = 0.0

    @property
    def tieneCapacidad(self) -> bool:
        return len(self.alimentador) < self.capacidadAlimentador

    @property
    def ultimoTipoAlimentador(self) -> int | None:
        return self.alimentador[-1].tipo if self.alimentador else None

    @property
    def cargaDesperdicio(self) -> float:
        if self.piezaActual is None:
            return 0.0
        if self.numero == 1:
            return 0.4 * self.piezaActual.tipo
        return 5 / self.piezaActual.tipo

    def agregarAlimentador(self, pieza: Pieza) -> None:
        if not self.tieneCapacidad:
            raise RuntimeError(f"El alimentador del TCN {self.numero} esta lleno")
        pieza.ingresarAlAlimentador()
        self.alimentador.append(pieza)

    def extraerAlimentador(self) -> Pieza | None:
        return self.alimentador.popleft() if self.alimentador else None

    def iniciarReprogramacion(self, reloj: float, pieza: Pieza) -> None:
        self.piezaActual = pieza
        pieza.ingresarAReprogramacion()
        self.estado = EstadoTorno.REPROGRAMANDO
        self.finReprogramacion = reloj + self.tiempoReprogramacion
        self.finMecanizado = math.inf
        self.proximaDescarga = math.inf

    def iniciarMecanizado(
        self,
        reloj: float,
        tiempoMecanizado: float,
        proximaDescarga: float,
    ) -> None:
        if self.piezaActual is None:
            raise RuntimeError("No hay una pieza cargada para mecanizar")
        self.piezaActual.ingresarAMecanizado(reloj)
        # Desde este instante el torno queda programado para este tipo de pieza.
        self.ultimoTipo = self.piezaActual.tipo
        self.estado = EstadoTorno.MECANIZANDO
        self.finReprogramacion = math.inf
        self.finMecanizado = reloj + tiempoMecanizado
        self.proximaDescarga = proximaDescarga

    def pausarPorDescarga(self, reloj: float) -> None:
        if self.piezaActual is None:
            raise RuntimeError("No hay una pieza para pausar")
        self.piezaActual.pausarPieza()
        self.tiempoRestantePiezaActual = max(0.0, self.finMecanizado - reloj)
        self.desperdicioAcumulado = 0.0
        self.finMecanizado = math.inf
        self.proximaDescarga = math.inf
        self.finDescarga = reloj + self.tiempoDescarga
        self.estado = EstadoTorno.DESCARGANDO

    def iniciarDescargaSinPieza(self, reloj: float) -> None:
        """Descarga cuando el llenado coincide con el fin de la pieza."""
        self.desperdicioAcumulado = 0.0
        self.finMecanizado = math.inf
        self.proximaDescarga = math.inf
        self.finDescarga = reloj + self.tiempoDescarga
        self.tiempoRestantePiezaActual = 0.0
        self.estado = EstadoTorno.DESCARGANDO

    def reanudarMecanizado(self, reloj: float, proximaDescarga: float) -> None:
        if self.piezaActual is None:
            raise RuntimeError("No hay una pieza para reanudar")
        self.piezaActual.estado = EstadoPieza.EN_MECANIZADO
        self.estado = EstadoTorno.MECANIZANDO
        self.finDescarga = math.inf
        self.finMecanizado = reloj + self.tiempoRestantePiezaActual
        self.proximaDescarga = proximaDescarga
        self.tiempoRestantePiezaActual = 0.0

    def retirarPiezaFinalizada(self) -> Pieza:
        if self.piezaActual is None:
            raise RuntimeError("No hay una pieza para finalizar")
        pieza = self.piezaActual
        pieza.finalizarPieza()
        self.piezaActual = None
        self.finMecanizado = math.inf
        self.proximaDescarga = math.inf
        return pieza

    def pasarALibre(self) -> None:
        self.estado = EstadoTorno.LIBRE
        self.finReprogramacion = math.inf
        self.finMecanizado = math.inf
        self.proximaDescarga = math.inf
        self.finDescarga = math.inf
        self.tiempoRestantePiezaActual = 0.0

    def acumularTiempoOcioso(self, relojActual: float, relojAnterior: float) -> None:
        if relojActual < relojAnterior:
            raise ValueError("El reloj actual no puede ser menor al anterior")
        if self.estado == EstadoTorno.LIBRE:
            self.tiempoOcioso += relojActual - relojAnterior

