from simulacion.api.esquemas import (
    ParametrosEuler,
    ParametrosMaquinas,
    ParametrosPiezas,
    ParametrosSimulacion,
    ParametrosTornos,
)
from simulacion.dominio.estados import EstadoTorno, TipoEvento
from simulacion.dominio.torno import Torno
from simulacion.motor.distribuciones import GeneradorVariablesAleatorias
from simulacion.motor.simulador import Simulador


def crear_simulador(iteraciones: int = 10) -> Simulador:
    return Simulador(
        parametrosSimulacion=ParametrosSimulacion(
            iteraciones=iteraciones,
            semilla=42,
            primeraFila=0,
            cantidadFilas=10,
        ),
        parametrosPiezas=ParametrosPiezas(
            mediaExponencial=5,
            probPiezaUno=0.4,
            probPiezaDos=0.3,
            probPiezaTres=0.3,
        ),
        parametrosMaquinas=ParametrosMaquinas(
            mediaPiezaUno=10,
            desviacionPiezaUno=1,
            mediaPiezaDos=12,
            desviacionPiezaDos=1,
            mediaPiezaTres=15,
            desviacionPiezaTres=1,
        ),
        parametrosEuler=ParametrosEuler(paso=0.1),
        parametrosTornos=ParametrosTornos(
            tiempoReprogramacion=2,
            tiempoDescarga=1,
        ),
    )


def test_genera_y_guarda_la_fila_inicial() -> None:
    simulador = crear_simulador()

    vector = simulador.simular()

    assert len(vector) == 10
    assert vector[0].evento == TipoEvento.INICIO
    assert vector[0].reloj == 0
    assert vector[0].llegada.proximaLlegada > 0
    assert vector[0].torno1.estado == EstadoTorno.LIBRE
    assert all(
        anterior.reloj <= actual.reloj
        for anterior, actual in zip(vector, vector[1:], strict=False)
    )


def test_proximo_evento_conserva_la_prioridad_en_empates() -> None:
    simulador = crear_simulador()
    simulador.proximaLlegada = 10
    simulador.torno1.finReprogramacion = 10
    simulador.torno1.finMecanizado = 12
    simulador.torno2.finReprogramacion = 10

    evento = simulador.obtenerProximoEvento()

    assert evento is not None
    assert evento.tipo == TipoEvento.LLEGADA_PIEZA
    assert evento.numeroTorno is None

    simulador.proximaLlegada = 20
    evento = simulador.obtenerProximoEvento()

    assert evento is not None
    assert evento.tipo == TipoEvento.FIN_REPROGRAMACION
    assert evento.numeroTorno == 1


def test_torno_acumula_ocio_solo_mientras_esta_libre() -> None:
    torno = Torno(1, reprogramacion=2, descarga=1)

    torno.acumularTiempoOcioso(relojActual=5, relojAnterior=0)
    torno.estado = EstadoTorno.MECANIZANDO
    torno.acumularTiempoOcioso(relojActual=9, relojAnterior=5)

    assert torno.tiempoOcioso == 5


def test_cada_fila_es_una_fotografia_independiente() -> None:
    vector = crear_simulador().simular()

    assert vector[0].torno1.estado == EstadoTorno.LIBRE
    assert vector[1].torno1.estado == EstadoTorno.REPROGRAMANDO
    assert vector[0].piezas == ()
    assert len(vector[1].piezas) == 1


def test_proxima_llegada_permanece_visible_entre_eventos() -> None:
    vector = crear_simulador().simular()

    assert all(fila.llegada.proximaLlegada is not None for fila in vector)


def test_ultimo_tipo_se_actualiza_al_comenzar_el_mecanizado() -> None:
    vector = crear_simulador().simular()
    filaMecanizando = next(
        fila for fila in vector if fila.torno1.estado == EstadoTorno.MECANIZANDO
    )
    piezaActual = next(
        pieza for pieza in filaMecanizando.piezas if pieza.id == filaMecanizando.torno1.piezaActual
    )

    assert filaMecanizando.torno1.ultimoTipo == piezaActual.tipo


def test_se_mantienen_las_invariantes_de_cada_estado() -> None:
    simulador = crear_simulador(iteraciones=500)

    vector = simulador.simular()

    activosEsperados = {
        EstadoTorno.LIBRE: 0,
        EstadoTorno.REPROGRAMANDO: 1,
        EstadoTorno.MECANIZANDO: 2,
        EstadoTorno.DESCARGANDO: 1,
    }
    for fila in vector:
        for torno in (fila.torno1, fila.torno2):
            eventosActivos = sum(
                instante is not None
                for instante in (
                    torno.finReprogramacion,
                    torno.finMecanizado,
                    torno.proximaDescarga,
                    torno.finDescarga,
                )
            )
            assert eventosActivos == activosEsperados[torno.estado]

    piezasPresentes = (
        len(simulador.colaGeneral)
        + len(simulador.torno1.alimentador)
        + len(simulador.torno2.alimentador)
        + int(simulador.torno1.piezaActual is not None)
        + int(simulador.torno2.piezaActual is not None)
    )
    assert len(simulador.piezas) == piezasPresentes
    assert simulador.piezasProcesadas > 0


def test_conserva_el_rango_solicitado_y_la_ultima_fila() -> None:
    simulador = crear_simulador(iteraciones=30)
    simulador.parametrosSimulacion.primeraFila = 5
    simulador.parametrosSimulacion.cantidadFilas = 3

    vector = simulador.simular()

    assert [fila.iteracion for fila in vector] == [5, 6, 7, 29]


def test_box_muller_conserva_y_reutiliza_la_segunda_normal() -> None:
    generador = GeneradorVariablesAleatorias(semilla=42)

    primera = generador.generarNormal(media=10, desviacion=2)
    normalPendiente = generador.normalPendiente
    segunda = generador.generarNormal(media=100, desviacion=3)
    tercera = generador.generarNormal(media=10, desviacion=2)

    assert primera.rndsGenerados is not None
    assert normalPendiente is not None
    assert segunda.rndsGenerados is None
    assert segunda.usoReserva is True
    assert segunda.valor == 100 + 3 * normalPendiente
    assert generador.normalPendiente is not None
    assert tercera.rndsGenerados is not None

