"""Pieza que circula por la cola, los alimentadores y los tornos."""

from simulacion.dominio.estados import EstadoPieza


class Pieza:
    def __init__(self, idPieza: int, tipoPieza: int, inicioEspera: float):
        self.id = idPieza
        self.tipo = tipoPieza
        self.estado = EstadoPieza.ESPERANDO
        self.inicioEspera = inicioEspera
        self.finEspera: float | None = None

    def ingresarACola(self) -> None:
        self.estado = EstadoPieza.ESPERANDO

    def ingresarAlAlimentador(self) -> None:
        self.estado = EstadoPieza.EN_ALIMENTADOR

    def ingresarAReprogramacion(self) -> None:
        self.estado = EstadoPieza.EN_REPROGRAMACION

    def ingresarAMecanizado(self, reloj: float) -> None:
        self.estado = EstadoPieza.EN_MECANIZADO
        if self.finEspera is None:
            self.finEspera = reloj

    def pausarPieza(self) -> None:
        self.estado = EstadoPieza.PAUSADA

    def finalizarPieza(self) -> None:
        self.estado = EstadoPieza.FINALIZADA

