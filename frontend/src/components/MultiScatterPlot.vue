<template>
  <div class="chart-container">
    <v-chart
      ref="chartRef"
      class="chart"
      :option="chartOption"
      autoresize
    />
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent,
  DataZoomComponent
} from 'echarts/components'
import VChart from 'vue-echarts'
import { useColorMode } from 'bootstrap-vue-next'

use([
  CanvasRenderer,
  LineChart,
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent,
  DataZoomComponent
])

const props = defineProps({
  // Array of snapshots: [{ timestamp, elapsed_seconds, temperature_c, motor_rpm, humidity_pct, ambient_light_pct }]
  snapshots: {
    type: Array,
    required: true,
    default: () => []
  },
  titleText: {
    type: String,
    default: 'Multi-Sensor Telemetry Timeline'
  },
  useElapsedSeconds: {
    type: Boolean,
    default: false
  }
})

const mode = useColorMode()
const chartRef = ref(null)

const chartOption = computed(() => {
  const isDark = mode.value === 'dark'
  const textColor = isDark ? '#dee2e6' : '#212529'
  const subtextColor = isDark ? '#adb5bd' : '#6c757d'
  const splitLineColor = isDark ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.08)'

  const getX = (s) => (props.useElapsedSeconds ? s.elapsed_seconds : s.timestamp)

  return {
    backgroundColor: 'transparent',
    animation: false, // Keeps live WebSocket updates crisp without jitter
    title: {
      text: props.titleText,
      left: 'center',
      textStyle: { color: textColor }
    },
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      top: 32,
      textStyle: { color: textColor }
    },
    grid: { top: 75, bottom: 75, left: 60, right: 65 },
    xAxis: {
      type: props.useElapsedSeconds ? 'value' : 'time',
      name: props.useElapsedSeconds ? 'Elapsed (s)' : '',
      nameLocation: 'middle',
      nameGap: 25,
      nameTextStyle: { color: subtextColor },
      axisLabel: { color: subtextColor },
      splitLine: { show: false }
    },
    yAxis: [
      {
        type: 'value',
        name: '°C / %',
        nameTextStyle: { color: subtextColor },
        axisLabel: { color: subtextColor },
        splitLine: { lineStyle: { color: splitLineColor } }
      },
      {
        type: 'value',
        name: 'RPM',
        nameTextStyle: { color: subtextColor },
        axisLabel: { color: subtextColor },
        splitLine: { show: false }
      }
    ],
    dataZoom: [
      { type: 'slider', bottom: 15 },
      { type: 'inside' }
    ],
    series: [
      {
        name: 'Temperature (°C)',
        type: 'line',
        yAxisIndex: 0,
        smooth: true,
        showSymbol: false,
        itemStyle: { color: '#ef4444' }, // Red
        data: props.snapshots.map((s) => [getX(s), s.temperature_c])
      },
      {
        name: 'Humidity (%)',
        type: 'line',
        yAxisIndex: 0,
        smooth: true,
        showSymbol: false,
        itemStyle: { color: '#3b82f6' }, // Blue
        data: props.snapshots.map((s) => [getX(s), s.humidity_pct])
      },
      {
        name: 'Ambient Light (%)',
        type: 'line',
        yAxisIndex: 0,
        smooth: true,
        showSymbol: false,
        itemStyle: { color: '#eab308' }, // Yellow
        data: props.snapshots.map((s) => [getX(s), s.ambient_light_pct])
      },
      {
        name: 'Motor Speed (RPM)',
        type: 'line',
        yAxisIndex: 1,
        smooth: true,
        showSymbol: false,
        itemStyle: { color: '#42b883' }, // Vue Green
        data: props.snapshots.map((s) => [getX(s), s.motor_rpm])
      }
    ]
  }
})
</script>

<style scoped>
.chart-container {
  width: 100%;
}
.chart {
  width: 100%;
  height: 480px;
}
</style>
