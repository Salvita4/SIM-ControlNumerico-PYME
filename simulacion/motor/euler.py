"""Metodo de Euler y conversion de sus unidades al reloj de simulacion."""
import math
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class PuntoEuler:
    x: float
    y: float


@dataclass(frozen=True, slots=True)
class ResultadoEulerDesperdicio:
    """Tiempo se expresa en unidades Euler; una unidad equivale a 120 segundos."""

    tiempo: float
    desperdicioFinal: float
    cantidadPasos: int


def resolver_euler(
    derivada: Callable[[float, float], float],
    x_inicial: float,
    y_inicial: float,
    paso: float,
    cantidad_pasos: int,
) -> list[PuntoEuler]:
    """Resuelve y'=f(x,y). Puede reutilizarse para tiempos calculados por Euler."""
    if paso <= 0:
        raise ValueError("El paso debe ser mayor que cero")
    if cantidad_pasos < 0:
        raise ValueError("La cantidad de pasos no puede ser negativa")

    puntos = [PuntoEuler(x_inicial, y_inicial)]
    x, y = x_inicial, y_inicial
    for _ in range(cantidad_pasos):
        y += paso * derivada(x, y)
        x += paso
        puntos.append(PuntoEuler(x, y))
    return puntos


def calcular_tiempo_hasta_capacidad(
    desperdicio_inicial: float,
    tasa: float,
    paso: float,
    capacidad: float = 20.0,
) -> ResultadoEulerDesperdicio:
    """Integra D'=tasa con paso fijo hasta alcanzar o superar la capacidad.

    ``tiempo`` queda expresado en unidades de dos minutos. Para programar un
    evento en el reloj de la simulacion debe convertirse con ``tiempo * 120``.
    """
    if paso <= 0:
        raise ValueError("El paso de Euler debe ser mayor que cero")
    if tasa <= 0:
        raise ValueError("La tasa de desperdicio debe ser mayor que cero")
    if capacidad <= 0:
        raise ValueError("La capacidad debe ser mayor que cero")
    if desperdicio_inicial < 0:
        raise ValueError("El desperdicio inicial no puede ser negativo")
    if desperdicio_inicial >= capacidad:
        return ResultadoEulerDesperdicio(0.0, capacidad, 0)

    # La derivada es constante, por lo que puede calcularse en O(1) la cantidad
    # de pasos completos que Euler necesita para alcanzar o superar el umbral.
    tiempo_exacto = (capacidad - desperdicio_inicial) / tasa
    cantidad_pasos = math.ceil(tiempo_exacto / paso - 1e-12)
    tiempo = cantidad_pasos * paso
    desperdicio_final = desperdicio_inicial + tiempo * tasa

    return ResultadoEulerDesperdicio(
        tiempo=tiempo,
        desperdicioFinal=desperdicio_final,
        cantidadPasos=cantidad_pasos,
    )
