"""Generador unico de las variables aleatorias usadas por la simulacion."""

import math
import random
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class MuestraExponencial:
    valor: float
    rnd: float


@dataclass(frozen=True, slots=True)
class MuestraNormal:
    valor: float
    rndsGenerados: tuple[float, float] | None
    usoReserva: bool


class GeneradorVariablesAleatorias:
    """Comparte una secuencia RND y conserva la segunda normal de Box-Muller."""

    def __init__(self, semilla: int):
        self._generador = random.Random(semilla)
        self.normalPendiente: float | None = None

    def generarUniforme(self) -> float:
        return self._generador.random()

    def generarExponencial(self, media: float) -> MuestraExponencial:
        if media <= 0:
            raise ValueError("La media exponencial debe ser mayor que cero")
        rnd = self.generarUniforme()
        return MuestraExponencial(valor=-media * math.log(1 - rnd), rnd=rnd)

    def generarNormal(self, media: float, desviacion: float) -> MuestraNormal:
        if desviacion < 0:
            raise ValueError("La desviacion no puede ser negativa")

        if self.normalPendiente is not None:
            normalEstandar = self.normalPendiente
            self.normalPendiente = None
            return MuestraNormal(
                valor=media + desviacion * normalEstandar,
                rndsGenerados=None,
                usoReserva=True,
            )

        rnd1 = max(self.generarUniforme(), 1e-15)
        rnd2 = self.generarUniforme()
        raiz = math.sqrt(-2 * math.log(rnd1))
        angulo = 2 * math.pi * rnd2
        normal1 = raiz * math.cos(angulo)
        self.normalPendiente = raiz * math.sin(angulo)
        return MuestraNormal(
            valor=media + desviacion * normal1,
            rndsGenerados=(rnd1, rnd2),
            usoReserva=False,
        )

