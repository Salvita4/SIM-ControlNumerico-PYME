import type { RespuestaSimulacion, SolicitudSimulacion } from "../types";

const API_URL = (import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000/api/v1").replace(/\/$/, "");

export async function ejecutarSimulacion(
  solicitud: SolicitudSimulacion,
  signal?: AbortSignal,
): Promise<RespuestaSimulacion> {
  const respuesta = await fetch(`${API_URL}/simulaciones`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(solicitud),
    signal,
  });

  if (!respuesta.ok) {
    const cuerpo = await respuesta.json().catch(() => null);
    const detalle = Array.isArray(cuerpo?.detail)
      ? cuerpo.detail.map((error: { msg?: string }) => error.msg).filter(Boolean).join(" · ")
      : cuerpo?.detail;
    throw new Error(detalle || `El backend respondió ${respuesta.status}`);
  }
  return respuesta.json() as Promise<RespuestaSimulacion>;
}
