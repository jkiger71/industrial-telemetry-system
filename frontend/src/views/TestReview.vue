<template>
  <b-container class="py-4" style="max-width: 1100px;">
    <!-- Top Back & Download Bar -->
    <div class="d-flex flex-wrap justify-content-between align-items-center mb-4 gap-2">
      <b-button
        variant="outline-secondary"
        size="sm"
        class="fw-semibold"
        @click="router.push('/history')"
      >
        ← Back to History
      </b-button>

      <b-button
        v-if="run"
        variant="success"
        size="sm"
        class="px-3 fw-semibold d-flex align-items-center gap-2"
        :disabled="downloading"
        @click="downloadRunCsv"
      >
        <font-awesome-icon :icon="['fas', 'download']" />
        <span>{{ downloading ? 'Exporting...' : 'Download Run CSV' }}</span>
      </b-button>
    </div>

    <div v-if="loading" class="text-center py-5 text-body-secondary">
      Loading test run telemetry...
    </div>

    <b-alert v-else-if="errorMessage" variant="danger" :model-value="true">
      {{ errorMessage }}
    </b-alert>

    <template v-else-if="run">
      <!-- Run Metadata Header -->
      <b-card class="mb-4 shadow-sm rounded-4 text-start">
        <div class="d-flex align-items-center gap-2 mb-1">
          <h3 class="fw-bold mb-0 text-body-emphasis">{{ run.name }}</h3>
          <b-badge :variant="scenarioBadgeVariant(run.scenario)">
            {{ run.scenario }}
          </b-badge>
          <b-badge pill :variant="run.is_active ? 'success' : 'secondary'">
            {{ run.is_active ? 'Active' : 'Completed' }}
          </b-badge>
        </div>
        <div class="small text-body-secondary">
          Started: <strong>{{ formatDateTime(run.started_at) }}</strong>
          <span v-if="run.ended_at"> • Ended: <strong>{{ formatDateTime(run.ended_at) }}</strong></span>
          • Sample Rate: <strong>{{ run.sample_rate }}s</strong>
        </div>
      </b-card>

      <!-- Reused ScatterChart Component with Axis Selector -->
      <b-card class="shadow-sm rounded-4">

        <div v-if="scatterPoints.length === 0" class="text-center py-5 text-body-secondary">
          No telemetry readings were recorded for this test run.
        </div>
        <MultiScatterPlot
          v-else
          :snapshots = "run.snapshots"
          :use-elapsed-seconds="true"
        />
      </b-card>
    </template>
  </b-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import MultiScatterPlot from '../components/MultiScatterPlot.vue'
import endpoints from '../services/endpoints'

const route = useRoute()
const router = useRouter()

const loading = ref(true)
const downloading = ref(false)
const errorMessage = ref('')
const run = ref(null)
const selectedPair = ref('temp_humidity')

const axisPairOptions = [
  { value: 'temp_humidity', text: 'Temperature vs. Humidity' },
  { value: 'rpm_temp', text: 'Motor RPM vs. Temperature' },
  { value: 'light_temp', text: 'Ambient Light vs. Temperature' }
]

const activeAxisMeta = computed(() => {
  if (selectedPair.value === 'rpm_temp') {
    return { title: 'Motor RPM vs. Temperature', xLabel: 'Motor Speed (RPM)', yLabel: 'Temperature (°C)' }
  }
  if (selectedPair.value === 'light_temp') {
    return { title: 'Ambient Light vs. Temperature', xLabel: 'Ambient Light (%)', yLabel: 'Temperature (°C)' }
  }
  return { title: 'Temperature vs. Humidity', xLabel: 'Temperature (°C)', yLabel: 'Humidity (%)' }
})

const scatterPoints = computed(() => {
  const snaps = run.value?.snapshots || []
  return snaps.map((s) => {
    if (selectedPair.value === 'rpm_temp') return [s.motor_rpm ?? 0, s.temperature_c ?? 0]
    if (selectedPair.value === 'light_temp') return [s.ambient_light_pct ?? 0, s.temperature_c ?? 0]
    if (selectedPair.value === 'time_temp') return [s.elapsed_seconds ?? 0, s.temperature_c ?? 0]
    return [s.temperature_c ?? 0, s.humidity_pct ?? 0]
  })
})


function formatDateTime(iso) {
  return iso ? new Date(iso).toLocaleString() : '—'
}

function scenarioBadgeVariant(scenario) {
  if (scenario === 'thermal_runaway') return 'danger'
  if (scenario === 'high_frequency') return 'warning'
  if (scenario === 'sensor_drift') return 'info'
  return 'secondary'
}

async function downloadRunCsv() {
  if (!run.value) return
  downloading.value = true
  try {
    const response = await endpoints.exportTestsCsv([run.value.id])
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `${run.value.name || `run_${run.value.id}`}.csv`)
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
  } catch (err) {
    console.error('Failed to export run CSV:', err)
  } finally {
    downloading.value = false
  }
}

onMounted(async () => {
  try {
    const response = await endpoints.getTestDetail(route.params.id)
    run.value = response.data
  } catch (err) {
    console.error('Failed to load test run detail:', err)
    errorMessage.value = 'Could not load this test run. It may have been deleted.'
  } finally {
    loading.value = false
  }
})
</script>
