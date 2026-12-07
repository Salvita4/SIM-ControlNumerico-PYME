import type { ParametrosFormulario, SolicitudSimulacion } from "./types";

export const VALORES_INICIALES: ParametrosFormulario = {
  iteraciones: 1000,
  semilla: 42,
  primeraFila: 0,
  cantidadFilas: 100,
  mediaExponencial: 200,
  probPiezaUno: 23,
  probPiezaDos: 37,
  probPiezaTres: 40,
  mediaPiezaUno: 150,
  desviacionPiezaUno: 2,
  mediaPiezaDos: 80,
  desviacionPiezaDos: 3,
  mediaPiezaTres: 82,
  desviacionPiezaTres: 1,
  paso: 1,
  tiempoReprogramacion: 2,
  tiempoDescarga: 45,
  capacidadAlimentador: 3,
  capacidadDesperdicio: 20,
};

export function validarFormulario(form: ParametrosFormulario): Record<string, string> {
  const errores: Record<string, string> = {};
  const positivo = (campo: keyof ParametrosFormulario) => {
    if (!Number.isFinite(form[campo]) || form[campo] <= 0) errores[campo] = "Debe ser > 0";
  };
  const noNegativo = (campo: keyof ParametrosFormulario) => {
    if (!Number.isFinite(form[campo]) || form[campo] < 0) errores[campo] = "Debe ser ≥ 0";
  };

  for (const campo of ["iteraciones", "cantidadFilas", "capacidadAlimentador"] as const) {
    positivo(campo);
    if (!Number.isInteger(form[campo])) errores[campo] = "Debe ser entero";
  }
  noNegativo("primeraFila");
  if (!Number.isInteger(form.primeraFila)) errores.primeraFila = "Debe ser entero";
  else if (form.primeraFila >= form.iteraciones) errores.primeraFila = "Debe ser menor que las iteraciones";
  if (!Number.isInteger(form.semilla)) errores.semilla = "Debe ser entero";
  for (const campo of [
    "mediaExponencial",
    "mediaPiezaUno",
    "mediaPiezaDos",
    "mediaPiezaTres",
    "paso",
    "tiempoDescarga",
    "capacidadDesperdicio",
  ] as const) positivo(campo);
  for (const campo of [
    "desviacionPiezaUno",
    "desviacionPiezaDos",
    "desviacionPiezaTres",
    "tiempoReprogramacion",
  ] as const) noNegativo(campo);

  const probabilidades = [form.probPiezaUno, form.probPiezaDos, form.probPiezaTres];
  if (probabilidades.some((p) => !Number.isFinite(p) || p < 0 || p > 100)) {
    errores.probabilidades = "Cada probabilidad debe estar entre 0 y 100";
  } else if (Math.abs(probabilidades.reduce((a, b) => a + b, 0) - 100) > 1e-9) {
    errores.probabilidades = "Las probabilidades deben sumar 100 %";
  }
  return errores;
}

export function construirSolicitud(form: ParametrosFormulario): SolicitudSimulacion {
  return {
    simulacion: {
      iteraciones: form.iteraciones,
      semilla: form.semilla,
      primeraFila: form.primeraFila,
      cantidadFilas: form.cantidadFilas,
    },
    piezas: {
      mediaExponencial: form.mediaExponencial,
      probPiezaUno: form.probPiezaUno / 100,
      probPiezaDos: form.probPiezaDos / 100,
      probPiezaTres: form.probPiezaTres / 100,
    },
    maquinas: {
      mediaPiezaUno: form.mediaPiezaUno,
      desviacionPiezaUno: form.desviacionPiezaUno,
      mediaPiezaDos: form.mediaPiezaDos,
      desviacionPiezaDos: form.desviacionPiezaDos,
      mediaPiezaTres: form.mediaPiezaTres,
      desviacionPiezaTres: form.desviacionPiezaTres,
    },
    euler: { paso: form.paso },
    tornos: {
      tiempoReprogramacion: form.tiempoReprogramacion,
      tiempoDescarga: form.tiempoDescarga,
      capacidadAlimentador: form.capacidadAlimentador,
      capacidadDesperdicio: form.capacidadDesperdicio,
    },
  };
}

export const formatear = (valor: number | null | undefined, decimales = 2): string =>
  valor === null || valor === undefined || !Number.isFinite(valor)
    ? "—"
    : valor.toLocaleString("es-AR", {
        minimumFractionDigits: decimales,
        maximumFractionDigits: decimales,
      });
