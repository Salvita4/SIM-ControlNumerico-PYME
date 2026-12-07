"""Motor de eventos discretos para los dos tornos de control numerico."""

import math
from collections import deque
from dataclasses import dataclass, field

from simulacion.api.esquemas import (
    ParametrosEuler,
    ParametrosMaquinas,
    ParametrosPiezas,
    ParametrosSimulacion,
    ParametrosTornos,
)
from simulacion.dominio.estados import EstadoTorno, TipoEvento
from simulacion.dominio.eventos import Evento
from simulacion.dominio.pieza import Pieza
from simulacion.dominio.torno import Torno
from simulacion.motor.distribuciones import GeneradorVariablesAleatorias
from simulacion.motor.euler import calcular_tiempo_hasta_capacidad
from simulacion.resultados.vector_estado import (
    CeldasLlegada,
    EstadoPiezaVector,
    EstadoTornoVector,
    FilaVectorEstado,
)


@dataclass(slots=True)
class CeldasGeneradasEvento:
    """Valores que se generan solamente en la fila del evento actual."""

    llegada: CeldasLlegada = field(default_factory=CeldasLlegada)
    rndMecanizado: dict[int, tuple[float, float]] = field(default_factory=dict)
    tiempoMecanizado: dict[int, float] = field(default_factory=dict)
    usoNormalReservada: dict[int, bool] = field(default_factory=dict)


class Simulador:
    def __init__(
        self,
        parametrosSimulacion: ParametrosSimulacion,
        parametrosPiezas: ParametrosPiezas,
        parametrosMaquinas: ParametrosMaquinas,
        parametrosEuler: ParametrosEuler,
        parametrosTornos: ParametrosTornos,
    ):
        self.parametrosSimulacion = parametrosSimulacion
        self.parametrosPiezas = parametrosPiezas
        self.parametrosMaquinas = parametrosMaquinas
        self.parametrosEuler = parametrosEuler
        self.parametrosTornos = parametrosTornos

        self.generador = GeneradorVariablesAleatorias(parametrosSimulacion.semilla)
        self.reloj = 0.0
        self.proximaLlegada = math.inf
        self.siguienteIdPieza = 1
        self.tiempoMaximoEspera = 0.0
        self.piezasProcesadas = 0
        self.iteracionActual = 0

        self.colaGeneral: deque[Pieza] = deque()
        # Solo piezas presentes en el sistema. Las finalizadas se resumen en el contador.
        self.piezas: dict[int, Pieza] = {}
        self.torno1 = Torno(
            1,
            parametrosTornos.tiempoReprogramacion,
            parametrosTornos.tiempoDescarga,
            parametrosTornos.capacidadAlimentador,
        )
        self.torno2 = Torno(
            2,
            parametrosTornos.tiempoReprogramacion,
            parametrosTornos.tiempoDescarga,
            parametrosTornos.capacidadAlimentador,
        )

        self.filaAnterior: FilaVectorEstado | None = None
        self.filaActual: FilaVectorEstado | None = None
        self.vectorEstado: list[FilaVectorEstado] = []
        self.ultimoEvento: Evento | None = None
        self.ultimasCeldas: CeldasGeneradasEvento | None = None

    def simular(self) -> list[FilaVectorEstado]:
        """Inicializa el sistema y procesa una fila por evento."""
        if self.vectorEstado:
            raise RuntimeError("Cada instancia de Simulador puede ejecutarse una sola vez")
        if self.parametrosSimulacion.iteraciones <= 0:
            return []

        celdasIniciales = CeldasGeneradasEvento(llegada=self._programarLlegada())
        self._guardarFila(Evento(0.0, TipoEvento.INICIO), celdasIniciales)

        for iteracion in range(1, self.parametrosSimulacion.iteraciones):
            proximoEvento = self.obtenerProximoEvento()
            if proximoEvento is None:
                break
            self.iteracionActual = iteracion
            self.generarFilaActual(proximoEvento)

        self._guardarUltimaFilaSiCorresponde()
        return self.vectorEstado

    def obtenerProximoEvento(self) -> Evento | None:
        """Selecciona el menor de los nueve instantes programables."""
        mejorTiempo = self.proximaLlegada
        mejorTipo = TipoEvento.LLEGADA_PIEZA
        mejorTorno: int | None = None

        # Comparar con < conserva la prioridad del primer candidato en empates.
        for torno in (self.torno1, self.torno2):
            if torno.finReprogramacion < mejorTiempo:
                mejorTiempo = torno.finReprogramacion
                mejorTipo = TipoEvento.FIN_REPROGRAMACION
                mejorTorno = torno.numero
            if torno.finMecanizado < mejorTiempo:
                mejorTiempo = torno.finMecanizado
                mejorTipo = TipoEvento.FIN_MECANIZADO
                mejorTorno = torno.numero
            if torno.proximaDescarga < mejorTiempo:
                mejorTiempo = torno.proximaDescarga
                mejorTipo = TipoEvento.LLENADO_RECIPIENTE
                mejorTorno = torno.numero
            if torno.finDescarga < mejorTiempo:
                mejorTiempo = torno.finDescarga
                mejorTipo = TipoEvento.FIN_DESCARGA
                mejorTorno = torno.numero

        if math.isinf(mejorTiempo):
            return None
        return Evento(mejorTiempo, mejorTipo, mejorTorno)

    def generarFilaActual(self, evento: Evento) -> None:
        """Actualiza las celdas comunes, procesa el evento y fotografia el resultado."""
        if evento.tiempo < self.reloj:
            raise RuntimeError("El proximo evento no puede estar en el pasado")

        # Estas columnas corresponden al intervalo que acaba de finalizar.
        self.torno1.acumularTiempoOcioso(evento.tiempo, self.reloj)
        self.torno2.acumularTiempoOcioso(evento.tiempo, self.reloj)
        self._actualizarDesperdicios(evento.tiempo - self.reloj)
        self.reloj = evento.tiempo

        # Las funciones particulares generan solo las celdas propias de su evento.
        celdas = self._procesarEvento(evento)
        self._guardarFila(evento, celdas)

    def _procesarEvento(self, evento: Evento) -> CeldasGeneradasEvento:
        celdas = CeldasGeneradasEvento(
            llegada=CeldasLlegada(
                proximaLlegada=self._finitoONulo(self.proximaLlegada)
            )
        )
        if evento.tipo == TipoEvento.LLEGADA_PIEZA:
            self._procesarLlegada(celdas)
        elif evento.tipo == TipoEvento.FIN_REPROGRAMACION:
            self._procesarFinReprogramacion(evento, celdas)
        elif evento.tipo == TipoEvento.FIN_MECANIZADO:
            self._procesarFinMecanizado(evento, celdas)
        elif evento.tipo == TipoEvento.LLENADO_RECIPIENTE:
            self._procesarLlenado(evento)
        elif evento.tipo == TipoEvento.FIN_DESCARGA:
            self._procesarFinDescarga(evento, celdas)
        else:
            raise NotImplementedError(f"Evento no implementado: {evento.tipo}")
        return celdas

    def _procesarLlegada(self, celdas: CeldasGeneradasEvento) -> None:
        nuevaLlegada = self._programarLlegada()
        rndTipo = self.generador.generarUniforme()
        tipo = self.obtenerTipoPieza(rndTipo)
        celdas.llegada = CeldasLlegada(
            rndLlegada=nuevaLlegada.rndLlegada,
            tiempoLlegada=nuevaLlegada.tiempoLlegada,
            proximaLlegada=nuevaLlegada.proximaLlegada,
            rndTipoPieza=rndTipo,
            tipoPieza=tipo,
        )

        pieza = Pieza(self.siguienteIdPieza, tipo, self.reloj)
        self.siguienteIdPieza += 1
        self.piezas[pieza.id] = pieza
        self.colaGeneral.append(pieza)
        self._distribuirPiezas()

    def _procesarFinReprogramacion(
        self,
        evento: Evento,
        celdas: CeldasGeneradasEvento,
    ) -> None:
        torno = self._obtenerTorno(evento.numeroTorno)
        torno.finReprogramacion = math.inf
        self._iniciarMecanizado(torno, celdas)

    def _procesarFinMecanizado(
        self,
        evento: Evento,
        celdas: CeldasGeneradasEvento,
    ) -> None:
        torno = self._obtenerTorno(evento.numeroTorno)
        llenadoSimultaneo = math.isclose(torno.proximaDescarga, self.reloj)
        piezaFinalizada = torno.retirarPiezaFinalizada()
        del self.piezas[piezaFinalizada.id]
        self.piezasProcesadas += 1

        if llenadoSimultaneo:
            torno.iniciarDescargaSinPieza(self.reloj)
            return

        self._distribuirPiezas()
        self._iniciarSiguientePieza(torno, celdas)

    def _procesarLlenado(self, evento: Evento) -> None:
        torno = self._obtenerTorno(evento.numeroTorno)
        torno.pausarPorDescarga(self.reloj)

    def _procesarFinDescarga(
        self,
        evento: Evento,
        celdas: CeldasGeneradasEvento,
    ) -> None:
        torno = self._obtenerTorno(evento.numeroTorno)
        torno.finDescarga = math.inf
        if torno.piezaActual is not None:
            proximaDescarga = self._calcularProximaDescarga(torno)
            torno.reanudarMecanizado(self.reloj, proximaDescarga)
            return

        self._distribuirPiezas()
        self._iniciarSiguientePieza(torno, celdas)

    def _iniciarSiguientePieza(
        self,
        torno: Torno,
        celdas: CeldasGeneradasEvento,
    ) -> None:
        pieza = torno.extraerAlimentador()
        if pieza is None:
            torno.pasarALibre()
            self._distribuirPiezas()
            return

        if pieza.tipo == torno.ultimoTipo:
            torno.piezaActual = pieza
            self._iniciarMecanizado(torno, celdas)
        else:
            torno.iniciarReprogramacion(self.reloj, pieza)
        self._distribuirPiezas()

    def _iniciarMecanizado(
        self,
        torno: Torno,
        celdas: CeldasGeneradasEvento,
    ) -> None:
        rnds, tiempo, usoReserva = self._generarTiempoMecanizado(torno)
        proximaDescarga = self._calcularProximaDescarga(torno)
        pieza = torno.piezaActual
        if pieza is None:
            raise RuntimeError("No hay pieza para iniciar el mecanizado")
        torno.iniciarMecanizado(self.reloj, tiempo, proximaDescarga)
        espera = self.reloj - pieza.inicioEspera
        self.tiempoMaximoEspera = max(self.tiempoMaximoEspera, espera)
        if rnds is not None:
            celdas.rndMecanizado[torno.numero] = rnds
        celdas.tiempoMecanizado[torno.numero] = tiempo
        celdas.usoNormalReservada[torno.numero] = usoReserva

    def _generarTiempoMecanizado(
        self,
        torno: Torno,
    ) -> tuple[tuple[float, float] | None, float, bool]:
        if torno.piezaActual is None:
            raise RuntimeError("No hay pieza para generar tiempo de mecanizado")
        tipo = torno.piezaActual.tipo
        media = getattr(self.parametrosMaquinas, f"mediaPieza{self._numeroEnTexto(tipo)}")
        desviacion = getattr(
            self.parametrosMaquinas,
            f"desviacionPieza{self._numeroEnTexto(tipo)}",
        )

        rndsGenerados = None
        while True:
            muestra = self.generador.generarNormal(media, desviacion)
            if muestra.rndsGenerados is not None:
                rndsGenerados = muestra.rndsGenerados
            if muestra.valor > 0:
                usoReservaAnterior = muestra.usoReserva and rndsGenerados is None
                return rndsGenerados, muestra.valor, usoReservaAnterior

    def _programarLlegada(self) -> CeldasLlegada:
        muestra = self.generador.generarExponencial(
            self.parametrosPiezas.mediaExponencial
        )
        self.proximaLlegada = self.reloj + muestra.valor
        return CeldasLlegada(muestra.rnd, muestra.valor, self.proximaLlegada)

    def obtenerTipoPieza(self, rndTipoPieza: float) -> int:
        limitePieza1 = self.parametrosPiezas.probPiezaUno
        limitePieza2 = limitePieza1 + self.parametrosPiezas.probPiezaDos
        if rndTipoPieza < limitePieza1:
            return 1
        if rndTipoPieza < limitePieza2:
            return 2
        return 3

    def _distribuirPiezas(self) -> None:
        """Mueve la cola general a alimentadores y carga tornos libres."""
        while self.colaGeneral:
            pieza = self.colaGeneral[0]
            torno = self._seleccionarAlimentador(pieza)
            if torno is None:
                break
            self.colaGeneral.popleft()
            torno.agregarAlimentador(pieza)
            if torno.estado == EstadoTorno.LIBRE:
                piezaACargar = torno.extraerAlimentador()
                if piezaACargar is not None:
                    torno.iniciarReprogramacion(self.reloj, piezaACargar)

    def _seleccionarAlimentador(self, pieza: Pieza) -> Torno | None:
        disponibles = [
            torno for torno in (self.torno1, self.torno2) if torno.tieneCapacidad
        ]
        if not disponibles:
            return None
        if len(disponibles) == 1:
            return disponibles[0]

        coinciden = [
            torno for torno in disponibles if torno.ultimoTipoAlimentador == pieza.tipo
        ]
        if len(coinciden) == 1:
            return coinciden[0]

        # min conserva TCN 1 en caso de igualdad porque aparece primero.
        return min(disponibles, key=lambda torno: len(torno.alimentador))

    def _actualizarDesperdicios(self, deltaTiempo: float) -> None:
        for torno in (self.torno1, self.torno2):
            if torno.estado == EstadoTorno.MECANIZANDO:
                incremento = (deltaTiempo / 120) * torno.cargaDesperdicio
                torno.desperdicioAcumulado = min(
                    self.parametrosTornos.capacidadDesperdicio,
                    torno.desperdicioAcumulado + incremento,
                )

    def _calcularProximaDescarga(self, torno: Torno) -> float:
        tasa = torno.cargaDesperdicio
        if tasa <= 0:
            return math.inf
        resultado = calcular_tiempo_hasta_capacidad(
            desperdicio_inicial=torno.desperdicioAcumulado,
            tasa=tasa,
            paso=self.parametrosEuler.paso,
            capacidad=self.parametrosTornos.capacidadDesperdicio,
        )
        tiempoEnSegundos = resultado.tiempo * 120
        return self.reloj + tiempoEnSegundos

    def _guardarFila(
        self,
        evento: Evento,
        celdas: CeldasGeneradasEvento,
    ) -> None:
        """Fotografia solo las filas pedidas; conserva la ultima para el resultado."""
        self.ultimoEvento = evento
        self.ultimasCeldas = celdas
        if not self._correspondeGuardarFila(self.iteracionActual):
            return
        self._crearYAgregarFotografia(evento, celdas)

    def _crearYAgregarFotografia(
        self,
        evento: Evento,
        celdas: CeldasGeneradasEvento,
    ) -> None:
        """Carga cada grupo de columnas a partir del estado estabilizado."""
        self.filaAnterior = self.filaActual
        self.filaActual = FilaVectorEstado(
            iteracion=self.iteracionActual,
            evento=evento.tipo,
            numeroTornoEvento=evento.numeroTorno,
            reloj=self.reloj,
            llegada=celdas.llegada,
            colaGeneral=tuple(pieza.id for pieza in self.colaGeneral),
            alimentadorTorno1=tuple(pieza.id for pieza in self.torno1.alimentador),
            alimentadorTorno2=tuple(pieza.id for pieza in self.torno2.alimentador),
            torno1=self._fotografiarTorno(self.torno1, celdas),
            torno2=self._fotografiarTorno(self.torno2, celdas),
            tiempoOciosoTorno1=self.torno1.tiempoOcioso,
            tiempoOciosoTorno2=self.torno2.tiempoOcioso,
            piezas=tuple(
                self._fotografiarPieza(pieza) for pieza in self.piezas.values()
            ),
            tiempoMaximoEspera=self.tiempoMaximoEspera,
            normalBoxMullerPendiente=self.generador.normalPendiente,
        )
        self.vectorEstado.append(self.filaActual)

    def _correspondeGuardarFila(self, iteracion: int) -> bool:
        primera = self.parametrosSimulacion.primeraFila
        ultimaExclusiva = primera + self.parametrosSimulacion.cantidadFilas
        return primera <= iteracion < ultimaExclusiva

    def _guardarUltimaFilaSiCorresponde(self) -> None:
        if self.ultimoEvento is None or self.ultimasCeldas is None:
            return
        if not self.vectorEstado or self.vectorEstado[-1].iteracion != self.iteracionActual:
            self._crearYAgregarFotografia(self.ultimoEvento, self.ultimasCeldas)

    def _fotografiarTorno(
        self,
        torno: Torno,
        celdas: CeldasGeneradasEvento,
    ) -> EstadoTornoVector:
        return EstadoTornoVector(
            numero=torno.numero,
            estado=torno.estado,
            ultimoTipo=torno.ultimoTipo,
            finReprogramacion=self._finitoONulo(torno.finReprogramacion),
            rndMecanizado=celdas.rndMecanizado.get(torno.numero),
            usoNormalReservada=celdas.usoNormalReservada.get(torno.numero, False),
            tiempoMecanizado=celdas.tiempoMecanizado.get(torno.numero),
            finMecanizado=self._finitoONulo(torno.finMecanizado),
            desperdicioAcumulado=torno.desperdicioAcumulado,
            proximaDescarga=self._finitoONulo(torno.proximaDescarga),
            finDescarga=self._finitoONulo(torno.finDescarga),
            tiempoRestantePieza=torno.tiempoRestantePiezaActual,
            cargaDesperdicio=torno.cargaDesperdicio,
            piezaActual=torno.piezaActual.id if torno.piezaActual else None,
        )

    @staticmethod
    def _fotografiarPieza(pieza: Pieza) -> EstadoPiezaVector:
        return EstadoPiezaVector(
            id=pieza.id,
            tipo=pieza.tipo,
            estado=pieza.estado,
            inicioEspera=pieza.inicioEspera,
            finEspera=pieza.finEspera,
        )

    def _obtenerTorno(self, numeroTorno: int | None) -> Torno:
        if numeroTorno == 1:
            return self.torno1
        if numeroTorno == 2:
            return self.torno2
        raise ValueError("El evento debe indicar TCN 1 o TCN 2")

    @staticmethod
    def _numeroEnTexto(tipo: int) -> str:
        return {1: "Uno", 2: "Dos", 3: "Tres"}[tipo]

    @staticmethod
    def _finitoONulo(valor: float) -> float | None:
        return None if math.isinf(valor) else valor

