<template>
  <b-container class="py-4" style="max-width: 1100px;">
    <!-- Header -->
    <div class="d-flex flex-wrap justify-content-between align-items-center border-bottom pb-3 mb-4 gap-2">
      <h2 class="fw-bold mb-0 text-body-emphasis">📟 Pico W Telemetry Gateway</h2>

      <div class="d-flex align-items-center gap-3">
        <!-- Toggle Switch for Live Scatter Chart -->
        <b-form-checkbox
          v-model="showChart"
          switch
          size="lg"
          class="mb-0 fw-semibold small"
        >
          Live Chart
        </b-form-checkbox>

        <b-badge
          pill
          :variant="connectionBadgeVariant"
          class="px-3 py-2 fs-6 fw-semibold"
        >
          ● Link: {{ connectionStatus }}
        </b-badge>
      </div>
    </div>

    <!-- Operational State Banner -->
    <b-alert
      :model-value="true"
      :variant="phaseAlertVariant"
      class="d-flex flex-wrap justify-content-between align-items-center mb-4 border-start border-4"
    >
      <div>
        Operational Phase: <strong>{{ telemetry.phase_string }}</strong>
      </div>
      <span v-if="telemetry.anomaly_flag" class="alert-flash fw-bold">
        ⚠️ THRESHOLD ANOMALY DETECTED
      </span>
    </b-alert>
        <!-- Scenario Run Control Bar -->
    <b-card class="mb-4 shadow-sm rounded-4">
      <div class="d-flex flex-wrap justify-content-between align-items-center gap-3">
        <!-- Left: Active Run Status or Scenario Picker -->
        <div class="d-flex flex-wrap align-items-center gap-2 flex-grow-1">
          <template v-if="activeRun">
            <b-badge pill variant="success" class="px-3 py-2">
              ● Recording Run #{{ activeRun.id }}
            </b-badge>
            <span class="fw-semibold text-body-emphasis">
              {{ activeRun.name }}
            </span>
          </template>

          <template v-else>
            <b-form-select
              v-model="selectedScenario"
              :options="scenarioOptions"
              size="sm"
              style="max-width: 240px;"
            />
            <b-form-input
              v-model="customRunName"
              size="sm"
              placeholder="Optional run name..."
              style="max-width: 220px;"
            />
          </template>
        </div>

        <!-- Right: Start / Stop Action Button -->
        <div>
          <b-button
            v-if="activeRun"
            variant="danger"
            size="sm"
            class="px-4 fw-semibold"
            :disabled="runLoading"
            @click="handleStopRun"
          >
            {{ runLoading ? 'Stopping...' : '⏹ Stop Run' }}
          </b-button>

          <b-button
            v-else
            variant="success"
            size="sm"
            class="px-4 fw-semibold"
            :disabled="runLoading"
            @click="handleStartRun"
          >
            {{ runLoading ? 'Starting...' : '▶ Start Scenario Run' }}
          </b-button>
        </div>
      </div>
    </b-card>

    <!-- 4-Sensor Live Telemetry Gauges Grid -->
    <b-row class="g-3">
      <!-- Temperature Gauge -->
      <b-col cols="12" sm="6" lg="3">
        <b-card
          class="h-100 shadow-sm rounded-4"
          :border-variant="telemetry.anomaly_flag ? 'danger' : undefined"
        >
          <div class="text-uppercase small fw-semibold text-body-secondary mb-2">
            🌡️ Temperature
          </div>
          <div
            class="h2 fw-bold mb-0"
            :class="telemetry.anomaly_flag ? 'text-danger' : 'text-body-emphasis'"
          >
            {{ telemetry.temperature_c.toFixed(2) }}
            <span class="fs-6 fw-normal text-body-secondary">°C</span>
          </div>
        </b-card>
      </b-col>

      <!-- RPM Gauge -->
      <b-col cols="12" sm="6" lg="3">
        <b-card class="h-100 shadow-sm rounded-4">
          <div class="text-uppercase small fw-semibold text-body-secondary mb-2">
            ⚙️ Motor Speed
          </div>
          <div class="h2 fw-bold text-body-emphasis mb-0">
            {{ telemetry.motor_rpm.toFixed(1) }}
            <span class="fs-6 fw-normal text-body-secondary">RPM</span>
          </div>
        </b-card>
      </b-col>

      <!-- Humidity Gauge -->
      <b-col cols="12" sm="6" lg="3">
        <b-card class="h-100 shadow-sm rounded-4">
          <div class="text-uppercase small fw-semibold text-body-secondary mb-2">
            💧 Humidity
          </div>
          <div class="h2 fw-bold text-body-emphasis mb-0">
            {{ telemetry.humidity_pct.toFixed(1) }}
            <span class="fs-6 fw-normal text-body-secondary">%</span>
          </div>
        </b-card>
      </b-col>

      <!-- Ambient Light Gauge -->
      <b-col cols="12" sm="6" lg="3">
        <b-card class="h-100 shadow-sm rounded-4">
          <div class="text-uppercase small fw-semibold text-body-secondary mb-2">
            ☀️ Ambient Light
          </div>
          <div class="h2 fw-bold text-body-emphasis mb-0">
            {{ telemetry.ambient_light_pct.toFixed(1) }}
            <span class="fs-6 fw-normal text-body-secondary">%</span>
          </div>
        </b-card>
      </b-col>
    </b-row>

    <b-card v-if="showChart" class="mt-4 shadow-sm rounded-4">
      <MultiScatterPlot
        :snapshots = "historyBuffer"
      />
    </b-card>
  </b-container>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onBeforeUnmount } from 'vue'
import MultiScatterPlot from '../components/MultiScatterPlot.vue'
import endpoints from '../services/endpoints'

const activeRun = ref(null)
const runLoading = ref(false)
const selectedScenario = ref('normal')
const customRunName = ref('')
const scenarioOptions = ref([{ value: 'normal', text: 'Normal Operation (Baseline)' }])

const showChart = ref(true)
const historyBuffer = ref([])
const MAX_POINTS = 200

let reconnectTimer = null
let isUnmounted = false
let socket = null;

const connectionStatus = ref('DISCONNECTED')
const telemetry = reactive({
  temperature_c: 0.0,
  motor_rpm: 0.0,
  humidity_pct: 0.0,
  ambient_light_pct: 0.0,
  phase_string: 'OFFLINE',
  anomaly_flag: false
})

async function loadRunControls() {
  try {
    const [scenariosRes, runsRes] = await Promise.allSettled([
      endpoints.getScenarios(),
      endpoints.getTests()
    ])

    if (scenariosRes.status === 'fulfilled' && scenariosRes.value.data.length > 0) {
      scenarioOptions.value = scenariosRes.value.data
    }

    if (runsRes.status === 'fulfilled') {
      activeRun.value = runsRes.value.data.find((r) => r.is_active) || null
    }
  } catch (err) {
    console.error('Failed to load run controls:', err)
  }
}

async function handleStartRun() {
  runLoading.value = true
  try {
    // Ensure simulator mode is active so scenario math runs immediately
    await endpoints.patchDeviceConfig({ source_mode: 'SIMULATOR' })

    const payload = { scenario: selectedScenario.value }
    if (customRunName.value.trim()) {
      payload.name = customRunName.value.trim()
    }

    const res = await endpoints.startTestRun(payload)
    activeRun.value = res.data
    customRunName.value = ''
  } catch (err) {
    console.error('Failed to start scenario run:', err)
  } finally {
    runLoading.value = false
  }
}

async function handleStopRun() {
  if (!activeRun.value) return
  runLoading.value = true
  try {
    await endpoints.stopTestRun(activeRun.value.id)
    activeRun.value = null
  } catch (err) {
    console.error('Failed to stop scenario run:', err)
  } finally {
    runLoading.value = false
  }
}

const connectionBadgeVariant = computed(() => {
  if (connectionStatus.value === 'CONNECTED') return 'success'
  if (connectionStatus.value === 'CONNECTING...') return 'warning'
  return 'danger'
})

const phaseAlertVariant = computed(() => {
  if (telemetry.anomaly_flag || telemetry.phase_string === 'CRITICAL_OVERHEAT') return 'danger'
  if (telemetry.phase_string === 'HIGH_LOAD') return 'warning'
  if (telemetry.phase_string === 'TESTING' || telemetry.phase_string === 'NOMINAL_LOAD') return 'primary'
  return 'secondary'
})

function connectWebSocket() {
  if (isUnmounted) return

  // Close any lingering socket before opening a fresh one
  if (socket) {
    socket.onclose = null
    socket.close()
  }

  connectionStatus.value = 'CONNECTING...'
  socket = new WebSocket('ws://localhost:8000/ws/telemetry/')

  socket.onopen = () => {
    if (isUnmounted) {
      socket.close()
      return
    }
    connectionStatus.value = 'CONNECTED'
  }

  socket.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data)
      telemetry.temperature_c = data.temperature_c ?? 0.0
      telemetry.motor_rpm = data.motor_rpm ?? 0.0
      telemetry.humidity_pct = data.humidity_pct ?? 0.0
      telemetry.ambient_light_pct = data.ambient_light_pct ?? 0.0
      telemetry.phase_string = data.phase_string ?? 'ONLINE'
      telemetry.anomaly_flag = data.anomaly_flag === 1 || data.anomaly_flag === true

      historyBuffer.value.push({
        timestamp: new Date().toISOString(),
        temperature_c: telemetry.temperature_c,
        motor_rpm: telemetry.motor_rpm,
        humidity_pct: telemetry.humidity_pct,
        ambient_light_pct: telemetry.ambient_light_pct
      })
      if (historyBuffer.value.length > MAX_POINTS) {
        historyBuffer.value.shift()
      }
    } catch (err) {
      console.error('[WS] Error processing telemetry event packet:', err)
    }
  }

  socket.onerror = () => {
    socket?.close()
  }

  socket.onclose = () => {
    connectionStatus.value = 'DISCONNECTED'
    if (!isUnmounted) {
      clearTimeout(reconnectTimer)
      reconnectTimer = setTimeout(connectWebSocket, 2000)
    }
  }
}

onMounted(() => {
  isUnmounted = false
  loadRunControls()
  connectWebSocket()
})

onBeforeUnmount(() => {
  isUnmounted = true
  clearTimeout(reconnectTimer)
  if (socket) {
    socket.onclose = null
    socket.close()
    socket = null
  }
})

</script>

<style scoped>
.alert-flash {
  animation: flash 1s infinite;
}

@keyframes flash {
  0%, 100% { opacity: 1; }
  50% { opacity: 0; }
}
</style>
