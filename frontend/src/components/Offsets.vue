<template>
  <b-form @submit.prevent="handleSave">
    <b-alert
      v-if="statusMessage"
      :variant="statusVariant"
      :model-value="true"
      dismissible
      class="py-2 small"
      @dismissed="statusMessage = ''"
    >
      {{ statusMessage }}
    </b-alert>

    <b-row class="g-3">
      <b-col cols="12" md="6">
        <b-form-group
          label="Temperature Offset (°C)"
          label-for="temp-offset"
          label-class="fw-semibold small text-body-secondary mb-1"
          class="text-start"
        >
          <b-form-input
            id="temp-offset"
            v-model.number="offsets.temperature"
            type="number"
            step="any"
            size="lg"
            placeholder="0.0"
          />
        </b-form-group>
      </b-col>

      <b-col cols="12" md="6">
        <b-form-group
          label="RPM Offset"
          label-for="rpm-offset"
          label-class="fw-semibold small text-body-secondary mb-1"
          class="text-start"
        >
          <b-form-input
            id="rpm-offset"
            v-model.number="offsets.rpm"
            type="number"
            step="any"
            size="lg"
            placeholder="0"
          />
        </b-form-group>
      </b-col>

      <b-col cols="12" md="6">
        <b-form-group
          label="Humidity Offset (%)"
          label-for="humidity-offset"
          label-class="fw-semibold small text-body-secondary mb-1"
          class="text-start"
        >
          <b-form-input
            id="humidity-offset"
            v-model.number="offsets.humidity"
            type="number"
            step="any"
            size="lg"
            placeholder="0.0"
          />
        </b-form-group>
      </b-col>

      <b-col cols="12" md="6">
        <b-form-group
          label="Ambient Light Offset (%)"
          label-for="light-offset"
          label-class="fw-semibold small text-body-secondary mb-1"
          class="text-start"
        >
          <b-form-input
            id="light-offset"
            v-model.number="offsets.ambientLight"
            type="number"
            step="any"
            size="lg"
            placeholder="0.0"
          />
        </b-form-group>
      </b-col>
    </b-row>

    <div class="d-flex justify-content-center gap-3 mt-4">
      <b-button
        type="button"
        variant="outline-danger"
        class="px-4 fw-semibold"
        @click="resetDefaults"
      >
        Reset to 0
      </b-button>

      <b-button
        type="submit"
        variant="success"
        class="px-5 fw-semibold"
        :disabled="saving"
      >
        {{ saving ? 'Saving...' : 'Save Offsets' }}
      </b-button>
    </div>
  </b-form>
</template>

<script setup>
import { reactive, ref, watch } from 'vue'
import endpoints from '../services/endpoints';

const props = defineProps({
  config: {
    type: Object,
    default: null
  }
})

const emit = defineEmits(['updated'])

const saving = ref(false)
const statusMessage = ref('')
const statusVariant = ref('success')

const offsets = reactive({
  temperature: 0,
  rpm: 0,
  humidity: 0,
  ambientLight: 0
})

watch(
  () => props.config,
  (newConfig) => {
    if (!newConfig) return
    offsets.temperature = newConfig.temp_offset ?? 0
    offsets.rpm = newConfig.rpm_offset ?? 0
    offsets.humidity = newConfig.humidity_offset ?? 0
    offsets.ambientLight = newConfig.light_offset ?? 0
  },
  { immediate: true }
)

function resetDefaults() {
  offsets.temperature = 0
  offsets.rpm = 0
  offsets.humidity = 0
  offsets.ambientLight = 0
}

async function handleSave() {
  saving.value = true
  statusMessage.value = ''
  try {
    const response = await endpoints.patchDeviceConfig({
      temp_offset: offsets.temperature || 0,
      rpm_offset: offsets.rpm || 0,
      humidity_offset: offsets.humidity || 0,
      light_offset: offsets.ambientLight || 0
    })
    emit('updated', response.data)
    statusVariant.value = 'success'
    statusMessage.value = 'Sensor offsets saved to gateway.'
  } catch (err) {
    console.error('Failed to save offsets:', err)
    statusVariant.value = 'danger'
    statusMessage.value = 'Failed to save sensor offsets.'
  } finally {
    saving.value = false
  }
}
</script>
