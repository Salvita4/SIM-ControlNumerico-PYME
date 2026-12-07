<script setup lang="ts">
import { computed } from "vue";
import { IonCard, IonCardContent, IonCardHeader, IonCardTitle } from "@ionic/vue";
import { formatear } from "../config";
import type { ResultadoConContexto } from "../types";

const props = defineProps<{ resultado: ResultadoConContexto }>();
const ultima = computed(() => props.resultado.vectorEstado.at(-1));
const reloj = computed(() => ultima.value?.reloj ?? 0);
const ocio1 = computed(() => ultima.value?.tiempoOciosoTorno1 ?? 0);
const ocio2 = computed(() => ultima.value?.tiempoOciosoTorno2 ?? 0);
const utilizacion = (ocio: number) => (reloj.value > 0 ? 100 - (ocio / reloj.value) * 100 : 0);
const minutos = (segundos: number) => segundos / 60;
const eventosGuardados = computed(() => {
  const conteo: Record<string, number> = {};
  for (const fila of props.resultado.vectorEstado) conteo[fila.evento] = (conteo[fila.evento] ?? 0) + 1;
  return conteo;
});
</script>

<template>
  <div v-if="ultima" class="results-layout">
    <section class="metric-grid">
      <article class="metric-card">
        <span>Tiempo ocioso TCN 1</span>
        <strong>{{ formatear(minutos(ocio1), 2) }}</strong><small>minutos</small>
        <small class="seconds-total">{{ formatear(ocio1, 2) }} segundos · {{ formatear(100 - utilizacion(ocio1), 2) }} %</small>
      </article>
      <article class="metric-card">
        <span>Tiempo ocioso TCN 2</span>
        <strong>{{ formatear(minutos(ocio2), 2) }}</strong><small>minutos</small>
        <small class="seconds-total">{{ formatear(ocio2, 2) }} segundos · {{ formatear(100 - utilizacion(ocio2), 2) }} %</small>
      </article>
      <article class="metric-card">
        <span>Tiempo máximo de espera</span>
        <strong>{{ formatear(minutos(ultima.tiempoMaximoEspera), 2) }}</strong><small>minutos</small>
        <small class="seconds-total">{{ formatear(ultima.tiempoMaximoEspera, 2) }} segundos</small>
      </article>
      <article class="metric-card accent">
        <span>Piezas procesadas</span>
        <strong>{{ resultado.piezasProcesadas }}</strong><small>piezas finalizadas</small>
      </article>
    </section>

    <section class="summary-grid">
      <IonCard class="panel-card">
        <IonCardHeader><IonCardTitle>Utilización de tornos</IonCardTitle></IonCardHeader>
        <IonCardContent>
          <div v-for="(valor, indice) in [utilizacion(ocio1), utilizacion(ocio2)]" :key="indice" class="bar-item">
            <div><span>TCN {{ indice + 1 }}</span><strong>{{ formatear(valor, 2) }} %</strong></div>
            <div class="bar-track"><span :style="{ width: `${Math.max(0, valor)}%` }" /></div>
          </div>
        </IonCardContent>
      </IonCard>

      <IonCard class="panel-card">
        <IonCardHeader><IonCardTitle>Ejecución</IonCardTitle></IonCardHeader>
        <IonCardContent class="summary-list">
          <div>
            <span>Tiempo simulado</span>
            <strong class="time-result">{{ formatear(minutos(reloj), 2) }} min <small>{{ formatear(reloj, 2) }} segundos</small></strong>
          </div>
          <div><span>Tiempo real del request</span><strong>{{ formatear(resultado.duracionMs, 0) }} ms</strong></div>
          <div><span>Semilla</span><strong>{{ resultado.solicitud.simulacion.semilla }}</strong></div>
          <div><span>Filas recibidas</span><strong>{{ resultado.vectorEstado.length }}</strong></div>
        </IonCardContent>
      </IonCard>

      <IonCard class="panel-card full-card">
        <IonCardHeader><IonCardTitle>Eventos presentes en las filas guardadas</IonCardTitle></IonCardHeader>
        <IonCardContent class="event-pills">
          <span v-for="(cantidad, evento) in eventosGuardados" :key="evento"><b>{{ cantidad }}</b> {{ evento.replaceAll('_', ' ') }}</span>
        </IonCardContent>
      </IonCard>
    </section>
  </div>
</template>
