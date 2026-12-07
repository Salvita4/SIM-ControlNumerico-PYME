<script setup lang="ts">
import { computed, ref } from "vue";
import {
  IonApp,
  IonButton,
  IonContent,
  IonHeader,
  IonPage,
  IonProgressBar,
  IonSegment,
  IonSegmentButton,
  IonTitle,
  IonToolbar,
} from "@ionic/vue";
import ConfigForm from "./components/ConfigForm.vue";
import EulerView from "./components/EulerView.vue";
import type { ParametrosEulerVista } from "./components/EulerView.vue";
import ResultsView from "./components/ResultsView.vue";
import StateTable from "./components/StateTable.vue";
import { construirSolicitud, validarFormulario, VALORES_INICIALES } from "./config";
import { ejecutarSimulacion } from "./services/simulation";
import type { FilaVectorEstado, ParametrosFormulario, ResultadoConContexto } from "./types";

type Tab = "configuracion" | "resultados" | "vector" | "euler";
type Estado = "idle" | "running" | "done" | "cancelled" | "error";

const form = ref<ParametrosFormulario>({ ...VALORES_INICIALES });
const tab = ref<Tab>("configuracion");
const estado = ref<Estado>("idle");
const resultado = ref<ResultadoConContexto | null>(null);
const mensajeError = ref("");
const controlador = ref<AbortController | null>(null);
const euler = ref<ParametrosEulerVista>({ torno: 1, tipo: 1, desperdicioInicial: 0, paso: 1, capacidad: 20 });
const errores = computed(() => validarFormulario(form.value));
const formularioValido = computed(() => Object.keys(errores.value).length === 0);

const mensaje = computed(() => {
  if (estado.value === "running") return "Ejecutando la simulación en FastAPI…";
  if (estado.value === "done" && resultado.value) return `Simulación finalizada · ${resultado.value.vectorEstado.length} filas recibidas`;
  if (estado.value === "cancelled") return "Solicitud cancelada";
  if (estado.value === "error") return `No se pudo ejecutar: ${mensajeError.value}`;
  const cantidad = Object.keys(errores.value).length;
  return cantidad ? `Configuración inválida: ${cantidad} campo${cantidad === 1 ? "" : "s"} por corregir` : "Parámetros listos para simular";
});

async function ejecutar(): Promise<void> {
  if (!formularioValido.value) return;
  const solicitud = construirSolicitud(form.value);
  controlador.value = new AbortController();
  estado.value = "running";
  mensajeError.value = "";
  const inicio = performance.now();
  try {
    const respuesta = await ejecutarSimulacion(solicitud, controlador.value.signal);
    resultado.value = { ...respuesta, solicitud, duracionMs: performance.now() - inicio };
    estado.value = "done";
    tab.value = "resultados";
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") estado.value = "cancelled";
    else {
      mensajeError.value = error instanceof Error ? error.message : "Error desconocido";
      estado.value = "error";
    }
  } finally {
    controlador.value = null;
  }
}

function cancelar(): void {
  controlador.value?.abort();
}

function abrirEuler(fila: FilaVectorEstado, numeroTorno: 1 | 2): void {
  const torno = numeroTorno === 1 ? fila.torno1 : fila.torno2;
  const pieza = fila.piezas.find((item) => item.id === torno.piezaActual);
  euler.value = {
    torno: numeroTorno,
    tipo: pieza?.tipo ?? 1,
    desperdicioInicial: torno.desperdicioAcumulado,
    paso: resultado.value?.solicitud.euler.paso ?? form.value.paso,
    capacidad: resultado.value?.solicitud.tornos.capacidadDesperdicio ?? form.value.capacidadDesperdicio,
    origen: `Iteración ${fila.iteracion} · TCN ${numeroTorno}`,
  };
  tab.value = "euler";
}
</script>

<template>
  <IonApp>
    <IonPage>
      <IonHeader class="app-header">
        <IonToolbar>
          <div class="title-block">
            <small>Simulación · UTN-FRC · Ejercicio 136 - Barbera, Juan Salvador 86657</small>
            <IonTitle>Tornos de control numérico - PYME</IonTitle>
          </div>
        </IonToolbar>
        <IonToolbar class="tabs-toolbar">
          <IonSegment v-model="tab" scrollable>
            <IonSegmentButton value="configuracion">Configuración</IonSegmentButton>
            <IonSegmentButton value="resultados">Resultados</IonSegmentButton>
            <IonSegmentButton value="vector">Vector de estado</IonSegmentButton>
            <IonSegmentButton value="euler">Euler</IonSegmentButton>
          </IonSegment>
        </IonToolbar>
        <div class="status-bar" :class="{ danger: estado === 'error' || (!formularioValido && estado === 'idle') }">
          <span>{{ mensaje }}</span>
          <IonProgressBar v-if="estado === 'running'" type="indeterminate" />
          <IonButton v-if="estado === 'running'" size="small" fill="outline" @click="cancelar">Cancelar</IonButton>
          <IonButton v-else size="small" :disabled="!formularioValido" @click="ejecutar">Ejecutar simulación</IonButton>
        </div>
      </IonHeader>

      <IonContent :fullscreen="true">
        <main class="page-shell">
          <ConfigForm v-if="tab === 'configuracion'" v-model="form" :errores="errores" :disabled="estado === 'running'" />
          <ResultsView v-else-if="tab === 'resultados' && resultado" :resultado="resultado" />
          <StateTable v-else-if="tab === 'vector' && resultado" :resultado="resultado" @abrir-euler="abrirEuler" />
          <EulerView v-else-if="tab === 'euler'" :key="`${euler.origen}-${euler.torno}-${euler.tipo}`" :inicial="euler" />
          <section v-else class="empty-state">
            <h2>Todavía no hay resultados</h2>
            <p>Configurá los parámetros y ejecutá una simulación contra el backend.</p>
            <IonButton @click="tab = 'configuracion'">Ir a configuración</IonButton>
          </section>
        </main>
      </IonContent>
    </IonPage>
  </IonApp>
</template>
