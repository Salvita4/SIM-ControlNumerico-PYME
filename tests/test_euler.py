import pytest

from simulacion.motor.euler import calcular_tiempo_hasta_capacidad


def test_euler_convierte_el_tiempo_a_bloques_de_120_segundos() -> None:
    resultado = calcular_tiempo_hasta_capacidad(
        desperdicio_inicial=0,
        tasa=0.4,
        paso=1,
        capacidad=20,
    )

    assert resultado.tiempo == pytest.approx(50)
    assert resultado.tiempo * 120 == pytest.approx(6000)
    assert resultado.desperdicioFinal == 20
    assert resultado.cantidadPasos == 50


def test_euler_mantiene_fijo_el_ultimo_paso() -> None:
    resultado = calcular_tiempo_hasta_capacidad(
        desperdicio_inicial=19,
        tasa=3,
        paso=1,
        capacidad=20,
    )

    assert resultado.tiempo == pytest.approx(1)
    assert resultado.tiempo * 120 == pytest.approx(120)
    assert resultado.desperdicioFinal == pytest.approx(22)
    assert resultado.cantidadPasos == 1


def test_euler_respeta_un_paso_configurable() -> None:
    resultado = calcular_tiempo_hasta_capacidad(
        desperdicio_inicial=10,
        tasa=2,
        paso=0.6,
        capacidad=20,
    )

    assert resultado.tiempo == pytest.approx(5.4)
    assert resultado.desperdicioFinal == pytest.approx(20.8)
    assert resultado.cantidadPasos == 9

