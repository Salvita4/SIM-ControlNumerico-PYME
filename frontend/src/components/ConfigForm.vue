<script setup lang="ts">
import { IonButton, IonCard, IonCardContent, IonCardHeader, IonCardTitle } from "@ionic/vue";
import NumberField from "./NumberField.vue";
import { VALORES_INICIALES } from "../config";
import type { ParametrosFormulario } from "../types";

const props = defineProps<{
  modelValue: ParametrosFormulario;
  errores: Record<string, string>;
  disabled: boolean;
}>();
const emit = defineEmits<{ "update:modelValue": [value: ParametrosFormulario] }>();

function set(campo: keyof ParametrosFormulario, valor: number): void {
  emit("update:modelValue", { ...props.modelValue, [campo]: valor });
}
</script>

<template>
  <div class="config-grid">
    <IonCard class="panel-card">
      <IonCardHeader><IonCardTitle>Parámetros de ejecución</IonCardTitle></IonCardHeader>
      <IonCardContent class="fields two-cols">
        <NumberField label="Iteraciones (N)" unit="eventos" :model-value="modelValue.iteraciones" :error="errores.iteraciones" :min="1" :step="1" @update:model-value="set('iteraciones', $event)" />
        <NumberField label="Semilla aleatoria" :model-value="modelValue.semilla" :error="errores.semilla" :step="1" @update:model-value="set('semilla', $event)" />
        <NumberField label="Primera fila (J)" unit="fila" :model-value="modelValue.primeraFila" :error="errores.primeraFila" :min="0" :step="1" @update:model-value="set('primeraFila', $event)" />
        <NumberField label="Cantidad de filas (I)" unit="filas" :model-value="modelValue.cantidadFilas" :error="errores.cantidadFilas" :min="1" :step="1" @update:model-value="set('cantidadFilas', $event)" />
        <p class="section-note full-span">El backend procesa todas las iteraciones y devuelve J…J+I−1 más la última fila.</p>
      </IonCardContent>
    </IonCard>

    <IonCard class="panel-card">
      <IonCardHeader><IonCardTitle>Llegada de piezas</IonCardTitle></IonCardHeader>
      <IonCardContent class="fields three-cols">
        <div class="full-span"><NumberField label="Media exponencial" unit="s" :model-value="modelValue.mediaExponencial" :error="errores.mediaExponencial" :min="0" @update:model-value="set('mediaExponencial', $event)" /></div>
        <NumberField label="Probabilidad P1" unit="%" :model-value="modelValue.probPiezaUno" :error="errores.probabilidades" :min="0" @update:model-value="set('probPiezaUno', $event)" />
        <NumberField label="Probabilidad P2" unit="%" :model-value="modelValue.probPiezaDos" :error="errores.probabilidades" :min="0" @update:model-value="set('probPiezaDos', $event)" />
        <NumberField label="Probabilidad P3" unit="%" :model-value="modelValue.probPiezaTres" :error="errores.probabilidades" :min="0" @update:model-value="set('probPiezaTres', $event)" />
        <p class="probability-total full-span">Suma: {{ modelValue.probPiezaUno + modelValue.probPiezaDos + modelValue.probPiezaTres }} %</p>
      </IonCardContent>
    </IonCard>

    <IonCard class="panel-card full-card">
      <IonCardHeader><IonCardTitle>Tiempos de mecanizado · Normal Box–Muller</IonCardTitle></IonCardHeader>
      <IonCardContent class="piece-params">
        <section v-for="tipo in [1, 2, 3]" :key="tipo" class="piece-box">
          <h3>Pieza P{{ tipo }}</h3>
          <div class="fields two-cols">
            <NumberField :label="`Media P${tipo}`" unit="s" :model-value="modelValue[`mediaPieza${tipo === 1 ? 'Uno' : tipo === 2 ? 'Dos' : 'Tres'}` as keyof ParametrosFormulario]" :error="errores[`mediaPieza${tipo === 1 ? 'Uno' : tipo === 2 ? 'Dos' : 'Tres'}`]" :min="0" @update:model-value="set(`mediaPieza${tipo === 1 ? 'Uno' : tipo === 2 ? 'Dos' : 'Tres'}` as keyof ParametrosFormulario, $event)" />
            <NumberField :label="`Desviación P${tipo}`" unit="s" :model-value="modelValue[`desviacionPieza${tipo === 1 ? 'Uno' : tipo === 2 ? 'Dos' : 'Tres'}` as keyof ParametrosFormulario]" :error="errores[`desviacionPieza${tipo === 1 ? 'Uno' : tipo === 2 ? 'Dos' : 'Tres'}`]" :min="0" @update:model-value="set(`desviacionPieza${tipo === 1 ? 'Uno' : tipo === 2 ? 'Dos' : 'Tres'}` as keyof ParametrosFormulario, $event)" />
          </div>
        </section>
      </IonCardContent>
    </IonCard>

    <IonCard class="panel-card">
      <IonCardHeader><IonCardTitle>Integración numérica · Euler</IonCardTitle></IonCardHeader>
      <IonCardContent>
        <NumberField label="Paso de integración h" unit="unidades de 120 s" :model-value="modelValue.paso" :error="errores.paso" :min="0" @update:model-value="set('paso', $event)" />
        <div class="conversion-box">Paso equivalente: <strong>{{ (modelValue.paso * 120).toLocaleString('es-AR') }} s</strong></div>
      </IonCardContent>
    </IonCard>

    <IonCard class="panel-card">
      <IonCardHeader><IonCardTitle>Configuración de tornos</IonCardTitle></IonCardHeader>
      <IonCardContent class="fields two-cols">
        <NumberField label="Tiempo de reprogramación" unit="s" :model-value="modelValue.tiempoReprogramacion" :error="errores.tiempoReprogramacion" :min="0" @update:model-value="set('tiempoReprogramacion', $event)" />
        <NumberField label="Tiempo de descarga" unit="s" :model-value="modelValue.tiempoDescarga" :error="errores.tiempoDescarga" :min="0" @update:model-value="set('tiempoDescarga', $event)" />
        <NumberField label="Capacidad del alimentador" unit="piezas" :model-value="modelValue.capacidadAlimentador" :error="errores.capacidadAlimentador" :min="1" :step="1" @update:model-value="set('capacidadAlimentador', $event)" />
        <NumberField label="Capacidad de desperdicio" unit="C" :model-value="modelValue.capacidadDesperdicio" :error="errores.capacidadDesperdicio" :min="0" @update:model-value="set('capacidadDesperdicio', $event)" />
      </IonCardContent>
    </IonCard>

    <div class="full-card reset-row">
      <IonButton fill="outline" color="primary" :disabled="disabled" @click="emit('update:modelValue', { ...VALORES_INICIALES })">Restablecer valores del ejercicio</IonButton>
    </div>
  </div>
</template>
