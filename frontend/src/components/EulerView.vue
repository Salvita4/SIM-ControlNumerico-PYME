<script setup lang="ts">
import { computed, reactive, ref } from "vue";
import { IonCard, IonCardContent, IonCardHeader, IonCardTitle, IonSelect, IonSelectOption } from "@ionic/vue";
import NumberField from "./NumberField.vue";
import { formatear } from "../config";
import { copiarTabla, exportarExcel, type TablaExportable } from "../utils/tableExport";

export interface ParametrosEulerVista {
  torno: 1 | 2;
  tipo: number;
  desperdicioInicial: number;
  paso: number;
  capacidad: number;
  origen?: string;
}

const props = defineProps<{ inicial: ParametrosEulerVista }>();
const p = reactive({ ...props.inicial });
const tasa = computed(() => (p.torno === 1 ? 0.4 * p.tipo : 5 / p.tipo));
const filas = computed(() => {
  const salida: Array<{ i: number; t: number; d: number; h: number; t1: number; d1: number }> = [];
  let t = 0;
  let d = p.desperdicioInicial;
  let i = 0;
  while (d < p.capacidad - 1e-12 && i < 5000 && p.paso > 0) {
    const h = p.paso;
    salida.push({ i, t, d, h, t1: t + h, d1: d + h * tasa.value });
    t += h;
    d += h * tasa.value;
    i += 1;
  }
  return salida;
});
const tiempoEuler = computed(() => filas.value.at(-1)?.t1 ?? 0);
const aviso = ref("");
const tabla = computed<TablaExportable>(() => ({
  nombre: "Euler",
  encabezados: ["i", "t(i)", "D(i)", "dD/dt", "h efectivo", "t(i+1)", "D(i+1)", "t(i+1) × 120 s"],
  filas: filas.value.map((fila) => [fila.i, fila.t, fila.d, tasa.value, fila.h, fila.t1, fila.d1, fila.t1 * 120]),
}));

async function copiar(): Promise<void> {
  await copiarTabla(tabla.value);
  aviso.value = "Tabla copiada";
  window.setTimeout(() => (aviso.value = ""), 1800);
}

async function exportar(): Promise<void> {
  await exportarExcel("tabla-euler.xlsx", [tabla.value]);
  aviso.value = "Excel generado";
  window.setTimeout(() => (aviso.value = ""), 1800);
}
</script>

<template>
  <div class="euler-layout">
    <IonCard class="panel-card">
      <IonCardHeader>
        <IonCardTitle>Parámetros de integración</IonCardTitle>
        <span class="origin-badge">{{ p.origen || "Demostración independiente" }}</span>
      </IonCardHeader>
      <IonCardContent class="fields euler-fields">
        <label class="number-field"><span class="field-label">Torno</span><IonSelect v-model="p.torno" fill="outline"><IonSelectOption :value="1">TCN 1</IonSelectOption><IonSelectOption :value="2">TCN 2</IonSelectOption></IonSelect></label>
        <label class="number-field"><span class="field-label">Tipo de pieza</span><IonSelect v-model="p.tipo" fill="outline"><IonSelectOption v-for="tipo in [1, 2, 3]" :key="tipo" :value="tipo">P{{ tipo }}</IonSelectOption></IonSelect></label>
        <NumberField label="Desperdicio inicial" :model-value="p.desperdicioInicial" :min="0" @update:model-value="p.desperdicioInicial = $event" />
        <NumberField label="Paso h" unit="u. de 120 s" :model-value="p.paso" :min="0" @update:model-value="p.paso = $event" />
        <NumberField label="Capacidad C" :model-value="p.capacidad" :min="0" @update:model-value="p.capacidad = $event" />
      </IonCardContent>
    </IonCard>

    <section class="metric-grid three">
      <article class="metric-card"><span>Derivada dD/dt</span><strong>{{ formatear(tasa, 4) }}</strong><small>por unidad</small></article>
      <article class="metric-card"><span>Tiempo Euler</span><strong>{{ formatear(tiempoEuler, 4) }}</strong><small>unidades</small></article>
      <article class="metric-card accent"><span>Equivalente real</span><strong>{{ formatear(tiempoEuler * 120, 2) }}</strong><small>segundos</small></article>
    </section>

    <IonCard class="panel-card">
      <IonCardHeader class="table-card-header">
        <IonCardTitle>Tabla de Euler · D(i+1) = D(i) + h × tasa</IonCardTitle>
        <div class="table-actions">
          <span class="export-status" aria-live="polite">{{ aviso }}</span>
          <button type="button" @click="copiar">Copiar tabla</button>
          <button type="button" @click="exportar">Exportar Excel</button>
        </div>
      </IonCardHeader>
      <IonCardContent>
        <div class="euler-table-wrap">
          <table class="euler-table">
            <thead><tr><th>i</th><th>t(i)</th><th>D(i)</th><th>dD/dt</th><th>h efectivo</th><th>t(i+1)</th><th>D(i+1)</th><th>t(i+1) × 120 s</th></tr></thead>
            <tbody><tr v-for="fila in filas" :key="fila.i" :class="{ threshold: fila.d1 >= p.capacidad }"><td>{{ fila.i }}</td><td>{{ formatear(fila.t, 4) }}</td><td>{{ formatear(fila.d, 4) }}</td><td>{{ formatear(tasa, 4) }}</td><td>{{ formatear(fila.h, 4) }}</td><td>{{ formatear(fila.t1, 4) }}</td><td>{{ formatear(fila.d1, 4) }}</td><td>{{ formatear(fila.t1 * 120, 2) }}</td></tr></tbody>
          </table>
        </div>
        <p class="section-note">La fila resaltada es el primer paso fijo que alcanza o supera C. Una unidad de t equivale a 120 segundos.</p>
      </IonCardContent>
    </IonCard>
  </div>
</template>
