<script setup lang="ts">
import { IonInput } from "@ionic/vue";

defineProps<{
  label: string;
  modelValue: number;
  unit?: string;
  error?: string;
  min?: number;
  step?: number;
}>();

const emit = defineEmits<{ "update:modelValue": [value: number] }>();

function cambiar(evento: CustomEvent): void {
  const valor = Number(evento.detail.value);
  emit("update:modelValue", valor);
}
</script>

<template>
  <label class="number-field">
    <span class="field-label">
      {{ label }}
      <small v-if="unit">{{ unit }}</small>
    </span>
    <IonInput
      class="number-input"
      type="number"
      inputmode="decimal"
      :value="modelValue"
      :min="min"
      :step="String(step ?? 'any')"
      fill="outline"
      @ionInput="cambiar"
    />
    <span v-if="error" class="field-error">{{ error }}</span>
  </label>
</template>
