<template>
  <b-form @submit.prevent="handleSave">
    <b-alert
    :model-value="Boolean(statusMessage)"
    :variant="statusVariant"
    dismissible
    class="py-2 small text-start"
    @close="statusMessage = ''"
    @dismissed="statusMessage = ''"
    >
    {{ statusMessage }}
    </b-alert>


    <!-- Data Source Mode Toggle (Hardware vs. Simulator) -->
    <div class="d-flex flex-wrap justify-content-between align-items-center mb-4 pb-3 border-bottom gap-2">
      <div class="text-start">
        <div class="fw-semibold small text-body-secondary">Telemetry Data Source</div>
        <div class="small text-body-secondary">
          {{ controls.sourceMode === 'SIMULATOR' ? 'Streaming synthetic sensor data' : 'Listening to live sensor data' }}
        </div>
      </div>
      <b-button-group>
        <b-button
          type="button"
          :variant="controls.sourceMode === 'HARDWARE' ? 'primary' : 'outline-secondary'"
          @click="getDeviceStatus()"
        >
          Hardware
        </b-button>
        <b-button
          type="button"
          :variant="controls.sourceMode === 'SIMULATOR' ? 'success' : 'outline-secondary'"
          @click="controls.sourceMode = 'SIMULATOR'"
        >
          Simulator
        </b-button>
      </b-button-group>
    </div>

    <!-- Single-Ended Native Bootstrap Slider for Data Rate -->
    <b-form-group
      :label="`Sampling Rate: ${controls.sampleRate}s`"
      label-for="sample-rate"
      label-class="fw-semibold small text-body-secondary mb-1"
      class="mb-4 text-start"
    >
      <b-form-input
        id="sample-rate"
        v-model.number="controls.sampleRate"
        type="range"
        min="0.5"
        max="10"
        step="0.5"
      />
      <div class="d-flex justify-content-between small text-body-secondary">
        <span>0.5s (Fast)</span>
        <span>5s</span>
        <span>10s (Slow)</span>
      </div>
    </b-form-group>

    <!-- Double-Ended Range Sliders for Safe Operating Thresholds -->
    <b-row class="g-4 mt-1">
      <b-col cols="12" md="6">
        <label class="fw-semibold small text-body-secondary mb-5 d-block text-start">
          Safe Temperature Range:
          <strong class="text-body-emphasis">{{ controls.tempRange[0] }}°C – {{ controls.tempRange[1] }}°C</strong>
        </label>
        <div class="px-2">
          <Slider v-model="controls.tempRange" :min="0" :max="120" :step="1" />
        </div>
      </b-col>

      <b-col cols="12" md="6">
        <label class="fw-semibold small text-body-secondary mb-5 d-block text-start">
          Safe RPM Range:
          <strong class="text-body-emphasis">{{ controls.rpmRange[0] }} – {{ controls.rpmRange[1] }} RPM</strong>
        </label>
        <div class="px-2">
          <Slider v-model="controls.rpmRange" :min="0" :max="5000" :step="50" />
        </div>
      </b-col>

      <b-col cols="12" md="6">
        <label class="fw-semibold small text-body-secondary mb-5 d-block text-start">
          Safe Humidity Range:
          <strong class="text-body-emphasis">{{ controls.humidityRange[0] }}% – {{ controls.humidityRange[1] }}%</strong>
        </label>
        <div class="px-2">
          <Slider v-model="controls.humidityRange" :min="0" :max="100" :step="1" />
        </div>
      </b-col>

      <b-col cols="12" md="6">
        <label class="fw-semibold small text-body-secondary mb-5 d-block text-start">
          Safe Ambient Light Range:
          <strong class="text-body-emphasis">{{ controls.lightRange[0] }}% – {{ controls.lightRange[1] }}%</strong>
        </label>
        <div class="px-2">
          <Slider v-model="controls.lightRange" :min="0" :max="100" :step="1" />
        </div>
      </b-col>
    </b-row>

    <!-- Matching Action Buttons -->
    <div class="d-flex justify-content-center gap-3 mt-5">
      <b-button
        type="button"
        variant="outline-danger"
        class="px-4 fw-semibold"
        @click="resetDefaults"
      >
        Reset Defaults
      </b-button>

      <b-button
        type="submit"
        variant="success"
        class="px-5 fw-semibold"
        :disabled="saving"
      >
        {{ saving ? 'Saving...' : 'Save Controls' }}
      </b-button>
    </div>
  </b-form>
</template>

<script setup>
import { reactive, ref, watch } from 'vue'
import Slider from '@vueform/slider'
import '@vueform/slider/themes/default.css'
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

const controls = reactive({
  sourceMode: 'SIMULATOR',
  sampleRate: 1.5,
  tempRange: [15, 80],
  rpmRange: [500, 3500],
  humidityRange: [20, 70],
  lightRange: [10, 90]
})

const checkingHardware = ref(false);
const transport_type = ref('');

watch(
  () => props.config,
  (newConfig) => {
    if (!newConfig) return
    controls.sourceMode = newConfig.source_mode ?? 'SIMULATOR'
    controls.sampleRate = newConfig.sample_rate ?? 1.5
    controls.tempRange = [newConfig.temp_min ?? 15, newConfig.temp_max ?? 80]
    controls.rpmRange = [newConfig.rpm_min ?? 500, newConfig.rpm_max ?? 3500]
    controls.humidityRange = [newConfig.humidity_min ?? 20, newConfig.humidity_max ?? 70]
    controls.lightRange = [newConfig.light_min ?? 10, newConfig.light_max ?? 90]
  },
  { immediate: true }
)

function resetDefaults() {
  controls.sourceMode = 'SIMULATOR'
  controls.sampleRate = 1.5
  controls.tempRange = [15, 80]
  controls.rpmRange = [500, 3500]
  controls.humidityRange = [20, 70]
  controls.lightRange = [10, 90]
}

async function handleSave() {
  saving.value = true
  statusMessage.value = ''
  try {
    const response = await endpoints.patchDeviceConfig({
      source_mode: controls.sourceMode,
      sample_rate: controls.sampleRate,
      temp_min: controls.tempRange[0],
      temp_max: controls.tempRange[1],
      rpm_min: controls.rpmRange[0],
      rpm_max: controls.rpmRange[1],
      humidity_min: controls.humidityRange[0],
      humidity_max: controls.humidityRange[1],
      light_min: controls.lightRange[0],
      light_max: controls.lightRange[1]
    })
    emit('updated', response.data)
    statusVariant.value = 'success'
    statusMessage.value = 'Sensor controls and thresholds saved.'
  } catch (err) {
    console.error('Failed to save sensor controls:', err)
    statusVariant.value = 'danger'
    statusMessage.value = err.response?.data?.detail || 'Failed to save sensor controls.'
  } finally {
    saving.value = false
  }
}
async function getDeviceStatus() {
  checkingHardware.value = true
  statusMessage.value = ''
  try {
    const res = await endpoints.getDeviceStatus()
    if (res.data.connected) {
      controls.sourceMode = 'HARDWARE'
      transport_type.value = res.data.transport // "USB" or "WIFI"
      statusVariant.value = 'success'
      statusMessage.value = `Telemetry detected over ${res.data.transport}. Click "Save Controls" to apply.`
    } else {
      transport_type.value = ''
      statusVariant.value = 'warning'
      statusMessage.value = 'No live Telemetry detected on USB or Wi-Fi. Staying in Simulator mode.'
    }
  } catch (err) {
    console.error('Failed to get device status:', err)
    statusVariant.value = 'danger'
    statusMessage.value = 'Unable to check hardware status.'
  } finally {
    checkingHardware.value = false
  }
}
function connectHardware(){

}
</script>

<style scoped>
:deep(.slider-base) {
  background-color: var(--bs-secondary-bg);
}
:deep(.slider-connect) {
  background-color: #198754;
}
:deep(.slider-tooltip) {
  background-color: #198754;
  border-color: #198754;
}
:deep(.alert-dismissible .btn-close) {
  top: 50%;
  transform: translateY(-50%);
  padding: 0.5rem 1rem;
}
</style>
