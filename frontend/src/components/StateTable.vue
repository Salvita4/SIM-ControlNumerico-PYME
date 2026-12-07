<script setup lang="ts">
import { computed, ref } from "vue";
import { IonSelect, IonSelectOption } from "@ionic/vue";
import { formatear } from "../config";
import type { FilaVectorEstado, ResultadoConContexto } from "../types";
import { copiarTabla, exportarExcel, type CeldaTabla, type TablaExportable } from "../utils/tableExport";

const props = defineProps<{ resultado: ResultadoConContexto }>();
const emit = defineEmits<{ abrirEuler: [fila: FilaVectorEstado, torno: 1 | 2] }>();
const decimales = ref(2);
const abierta = ref<number | null>(null);
const aviso = ref("");

const fmt = (valor: number | null | undefined) => formatear(valor, decimales.value);
const lista = (ids: number[]) => (ids.length ? `${ids.length} · ${ids.map((id) => `#${id}`).join(" ")}` : "—");
const nombreEvento = (fila: FilaVectorEstado) =>
  `${fila.evento.replaceAll("_", " ")}${fila.numeroTornoEvento ? ` · TCN ${fila.numeroTornoEvento}` : ""}`;

const encabezados = [
  "Iter.", "Evento", "Reloj", "RND llegada", "T. llegada", "Próx. llegada", "RND tipo", "Tipo",
  "Cola general", "Alim. T1", "Alim. T2",
  ...[1, 2].flatMap((torno) => [
    `T${torno} Estado`, `T${torno} Pieza`, `T${torno} Últ. tipo`, `T${torno} Fin reprog.`,
    `T${torno} RND mecan.`, `T${torno} Reserva`, `T${torno} T. mecan.`, `T${torno} Fin mecan.`,
    `T${torno} Desperdicio`, `T${torno} Próx. descarga`, `T${torno} Fin descarga`, `T${torno} T. restante`,
  ]),
  "Ocio T1", "Ocio T2", "Espera máx.",
];

const ids = (valores: number[]) => valores.map((id) => `#${id}`).join(" ");
const celdasTorno = (torno: FilaVectorEstado["torno1"]): CeldaTabla[] => [
  torno.estado,
  torno.piezaActual === null ? null : `#${torno.piezaActual}`,
  torno.ultimoTipo === null ? null : `P${torno.ultimoTipo}`,
  torno.finReprogramacion,
  torno.rndMecanizado?.join(" ; ") ?? null,
  torno.usoNormalReservada ? "Sí" : "",
  torno.tiempoMecanizado,
  torno.finMecanizado,
  torno.desperdicioAcumulado,
  torno.proximaDescarga,
  torno.finDescarga,
  torno.tiempoRestantePieza,
];

const tabla = computed<TablaExportable>(() => ({
  nombre: "Vector de estado",
  encabezados,
  filas: props.resultado.vectorEstado.map((fila) => [
    fila.iteracion, nombreEvento(fila), fila.reloj,
    fila.llegada.rndLlegada, fila.llegada.tiempoLlegada, fila.llegada.proximaLlegada,
    fila.llegada.rndTipoPieza, fila.llegada.tipoPieza === null ? null : `P${fila.llegada.tipoPieza}`,
    ids(fila.colaGeneral), ids(fila.alimentadorTorno1), ids(fila.alimentadorTorno2),
    ...celdasTorno(fila.torno1), ...celdasTorno(fila.torno2),
    fila.tiempoOciosoTorno1, fila.tiempoOciosoTorno2, fila.tiempoMaximoEspera,
  ]),
}));

function alternarFila(iteracion: number): void {
  if (window.getSelection()?.toString()) return;
  abierta.value = abierta.value === iteracion ? null : iteracion;
}

async function copiar(): Promise<void> {
  await copiarTabla(tabla.value);
  aviso.value = "Tabla copiada";
  window.setTimeout(() => (aviso.value = ""), 1800);
}

async function exportar(): Promise<void> {
  await exportarExcel("vector-de-estado.xlsx", [tabla.value]);
  aviso.value = "Excel generado";
  window.setTimeout(() => (aviso.value = ""), 1800);
}
</script>

<template>
  <div class="state-view">
    <div class="table-toolbar">
      <p>{{ resultado.vectorEstado.length }} filas recibidas · clic en una fila para ver las piezas</p>
      <div class="table-actions">
        <span class="export-status" aria-live="polite">{{ aviso }}</span>
        <button type="button" @click="copiar">Copiar tabla</button>
        <button type="button" @click="exportar">Exportar Excel</button>
        <label>Decimales
          <IonSelect v-model="decimales" interface="popover">
            <IonSelectOption v-for="n in 7" :key="n - 1" :value="n - 1">{{ n - 1 }}</IonSelectOption>
          </IonSelect>
        </label>
      </div>
    </div>
    <div class="state-table-wrap">
      <table class="state-table">
        <thead>
          <tr class="group-row">
            <th colspan="3">Simulación</th><th colspan="5">Llegadas</th><th colspan="3">Colas</th><th colspan="12">TCN 1</th><th colspan="12">TCN 2</th><th colspan="3">Acumuladores</th>
          </tr>
          <tr>
            <th>Iter.</th><th>Evento</th><th>Reloj</th>
            <th>RND llegada</th><th>T. llegada</th><th>Próx. llegada</th><th>RND tipo</th><th>Tipo</th>
            <th>General</th><th>Alim. T1</th><th>Alim. T2</th>
            <template v-for="torno in [1, 2]" :key="torno">
              <th>Estado</th><th>Pieza</th><th>Últ. tipo</th><th>Fin reprog.</th><th>RND mecan.</th><th>Reserva</th><th>T. mecan.</th><th>Fin mecan.</th><th>Desperdicio</th><th>Próx. descarga</th><th>Fin descarga</th><th>T. restante</th>
            </template>
            <th>Ocio T1</th><th>Ocio T2</th><th>Espera máx.</th>
          </tr>
        </thead>
        <tbody>
          <template v-for="(fila, indice) in resultado.vectorEstado" :key="fila.iteracion">
            <tr v-if="indice > 0 && fila.iteracion - resultado.vectorEstado[indice - 1].iteracion > 1" class="gap-row"><td colspan="38">… filas intermedias no almacenadas …</td></tr>
            <tr class="data-row" :class="{ selected: abierta === fila.iteracion }" @click="alternarFila(fila.iteracion)">
              <td>{{ fila.iteracion }}</td><td class="event-cell">{{ nombreEvento(fila) }}</td><td>{{ fmt(fila.reloj) }}</td>
              <td>{{ fmt(fila.llegada.rndLlegada) }}</td><td>{{ fmt(fila.llegada.tiempoLlegada) }}</td><td>{{ fmt(fila.llegada.proximaLlegada) }}</td><td>{{ fmt(fila.llegada.rndTipoPieza) }}</td><td>{{ fila.llegada.tipoPieza ? `P${fila.llegada.tipoPieza}` : "—" }}</td>
              <td>{{ lista(fila.colaGeneral) }}</td><td>{{ lista(fila.alimentadorTorno1) }}</td><td>{{ lista(fila.alimentadorTorno2) }}</td>
              <template v-for="torno in [fila.torno1, fila.torno2]" :key="torno.numero">
                <td><span class="state-chip" :class="torno.estado">{{ torno.estado }}</span></td><td>{{ torno.piezaActual ? `#${torno.piezaActual}` : "—" }}</td><td>{{ torno.ultimoTipo ? `P${torno.ultimoTipo}` : "—" }}</td><td>{{ fmt(torno.finReprogramacion) }}</td><td>{{ torno.rndMecanizado ? torno.rndMecanizado.map((r) => fmt(r)).join(" ; ") : "—" }}</td><td>{{ torno.usoNormalReservada ? "Sí" : "—" }}</td><td>{{ fmt(torno.tiempoMecanizado) }}</td><td>{{ fmt(torno.finMecanizado) }}</td><td>{{ fmt(torno.desperdicioAcumulado) }}</td><td>{{ fmt(torno.proximaDescarga) }}</td><td>{{ fmt(torno.finDescarga) }}</td><td>{{ fmt(torno.tiempoRestantePieza) }}</td>
              </template>
              <td>{{ fmt(fila.tiempoOciosoTorno1) }}</td><td>{{ fmt(fila.tiempoOciosoTorno2) }}</td><td>{{ fmt(fila.tiempoMaximoEspera) }}</td>
            </tr>
            <tr v-if="abierta === fila.iteracion" class="detail-row">
              <td colspan="38">
                <div class="row-detail">
                  <div><strong>Normal Box–Muller pendiente:</strong> {{ fmt(fila.normalBoxMullerPendiente) }}</div>
                  <div class="piece-list">
                    <span v-if="!fila.piezas.length">Sin piezas generadas</span>
                    <span v-for="pieza in fila.piezas" :key="pieza.id">#{{ pieza.id }} · P{{ pieza.tipo }} · {{ pieza.estado }} · espera {{ fmt(pieza.inicioEspera) }} → {{ fmt(pieza.finEspera) }}</span>
                  </div>
                  <div class="detail-actions">
                    <button v-if="fila.torno1.estado === 'mecanizando'" @click.stop="emit('abrirEuler', fila, 1)">Ver Euler TCN 1</button>
                    <button v-if="fila.torno2.estado === 'mecanizando'" @click.stop="emit('abrirEuler', fila, 2)">Ver Euler TCN 2</button>
                  </div>
                </div>
              </td>
            </tr>
          </template>
        </tbody>
      </table>
    </div>
    <p class="table-help">Un guion indica evento desprogramado o dato no generado en esa fila. El redondeo es sólo visual.</p>
  </div>
</template>
