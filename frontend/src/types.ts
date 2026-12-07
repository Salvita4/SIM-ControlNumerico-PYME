export type EstadoTorno = "libre" | "reprogramando" | "mecanizando" | "descargando";
export type EstadoPieza =
  | "esperando"
  | "en_alimentador"
  | "en_reprogramacion"
  | "en_mecanizado"
  | "pausada"
  | "finalizada";

export interface ParametrosFormulario {
  iteraciones: number;
  semilla: number;
  primeraFila: number;
  cantidadFilas: number;
  mediaExponencial: number;
  probPiezaUno: number;
  probPiezaDos: number;
  probPiezaTres: number;
  mediaPiezaUno: number;
  desviacionPiezaUno: number;
  mediaPiezaDos: number;
  desviacionPiezaDos: number;
  mediaPiezaTres: number;
  desviacionPiezaTres: number;
  paso: number;
  tiempoReprogramacion: number;
  tiempoDescarga: number;
  capacidadAlimentador: number;
  capacidadDesperdicio: number;
}

export interface SolicitudSimulacion {
  simulacion: {
    iteraciones: number;
    semilla: number;
    primeraFila: number;
    cantidadFilas: number;
  };
  piezas: {
    mediaExponencial: number;
    probPiezaUno: number;
    probPiezaDos: number;
    probPiezaTres: number;
  };
  maquinas: {
    mediaPiezaUno: number;
    desviacionPiezaUno: number;
    mediaPiezaDos: number;
    desviacionPiezaDos: number;
    mediaPiezaTres: number;
    desviacionPiezaTres: number;
  };
  euler: { paso: number };
  tornos: {
    tiempoReprogramacion: number;
    tiempoDescarga: number;
    capacidadAlimentador: number;
    capacidadDesperdicio: number;
  };
}

export interface CeldasLlegada {
  rndLlegada: number | null;
  tiempoLlegada: number | null;
  proximaLlegada: number | null;
  rndTipoPieza: number | null;
  tipoPieza: number | null;
}

export interface EstadoPiezaVector {
  id: number;
  tipo: number;
  estado: EstadoPieza;
  inicioEspera: number;
  finEspera: number | null;
}

export interface EstadoTornoVector {
  numero: number;
  estado: EstadoTorno;
  ultimoTipo: number | null;
  finReprogramacion: number | null;
  rndMecanizado: [number, number] | null;
  usoNormalReservada: boolean;
  tiempoMecanizado: number | null;
  finMecanizado: number | null;
  desperdicioAcumulado: number;
  proximaDescarga: number | null;
  finDescarga: number | null;
  tiempoRestantePieza: number;
  cargaDesperdicio: number;
  piezaActual: number | null;
}

export interface FilaVectorEstado {
  iteracion: number;
  evento: string;
  numeroTornoEvento: number | null;
  reloj: number;
  llegada: CeldasLlegada;
  colaGeneral: number[];
  alimentadorTorno1: number[];
  alimentadorTorno2: number[];
  torno1: EstadoTornoVector;
  torno2: EstadoTornoVector;
  tiempoOciosoTorno1: number;
  tiempoOciosoTorno2: number;
  piezas: EstadoPiezaVector[];
  tiempoMaximoEspera: number;
  normalBoxMullerPendiente: number | null;
}

export interface RespuestaSimulacion {
  vectorEstado: FilaVectorEstado[];
  piezasProcesadas: number;
}

export interface ResultadoConContexto extends RespuestaSimulacion {
  solicitud: SolicitudSimulacion;
  duracionMs: number;
}
