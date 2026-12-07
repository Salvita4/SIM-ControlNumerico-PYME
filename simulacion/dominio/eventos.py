"""Eventos futuros que compiten por ser el proximo evento de la simulacion."""

from dataclasses import dataclass

from simulacion.dominio.estados import TipoEvento


@dataclass(frozen=True, slots=True)
class Evento:
    tiempo: float
    tipo: TipoEvento
    numeroTorno: int | None = None

