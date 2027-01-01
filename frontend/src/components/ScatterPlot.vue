<template>
  <div class="chart-container">
    <v-chart
      ref="chartRef"
      class="chart"
      :option="chartOption"
      autoresize
      @datazoom="handleUserZoom"
    />
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { ScatterChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  GridComponent,
  DataZoomComponent
} from 'echarts/components'
import VChart from 'vue-echarts'
import { useColorMode } from 'bootstrap-vue-next'

use([
  CanvasRenderer,
  ScatterChart,
  TitleComponent,
  TooltipComponent,
  GridComponent,
  DataZoomComponent
])

const props = defineProps({
  chartData: {
    type: Array,
    required: true,
    default: () => []
  },
  titleText: {
    type: String,
    default: 'Live Streaming Scatter Plot'
  },
  xLabel: {
    type: String,
    default: 'Oil Temp (°C)'
  },
  yLabel: {
    type: String,
    default: 'Viscosity (cSt)'
  }
})

const mode = useColorMode()
const chartRef = ref(null)
const isUserZoomed = ref(false)
const zoomWindow = ref({ xStart: 0, xEnd: 100, yStart: 0, yEnd: 100 })

const getThemeColors = (currentMode) => {
  const isDark = currentMode === 'dark'
  return {
    text: isDark ? '#dee2e6' : '#212529',
    subtext: isDark ? '#adb5bd' : '#6c757d',
    splitLine: isDark ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.08)'
  }
}

const initialColors = getThemeColors(mode.value)

const chartOption = ref({
  backgroundColor: 'transparent',
  title: {
    text: props.titleText,
    left: 'center',
    textStyle: { color: initialColors.text }
  },
  tooltip: {
    trigger: 'item',
    formatter: (params) =>
      `${props.xLabel}: <b>${params.value[0].toFixed(2)}</b><br/>${props.yLabel}: <b>${params.value[1].toFixed(2)}</b>`
  },
  grid: { bottom: 80, right: 80, left: 60 },
  xAxis: {
    type: 'value',
    name: props.xLabel,
    nameLocation: 'middle',
    nameGap: 25,
    nameTextStyle: { color: initialColors.subtext },
    axisLabel: { color: initialColors.subtext },
    splitLine: { show: true, lineStyle: { color: initialColors.splitLine } }
  },
  yAxis: {
    type: 'value',
    name: props.yLabel,
    nameTextStyle: { color: initialColors.subtext },
    axisLabel: { color: initialColors.subtext },
    splitLine: { show: true, lineStyle: { color: initialColors.splitLine } }
  },
  dataZoom: [
    { type: 'slider', show: true, xAxisIndex: 0, start: 0, end: 100, bottom: 15 },
    { type: 'slider', show: true, yAxisIndex: 0, start: 0, end: 100, right: 15 },
    { type: 'inside', xAxisIndex: 0, start: 0, end: 100 },
    { type: 'inside', yAxisIndex: 0, start: 0, end: 100 }
  ],
  series: [
    {
      name: 'Streaming Data',
      type: 'scatter',
      symbolSize: 10,
      itemStyle: { color: '#42b883' }, // Vue Green
      data: props.chartData
    }
  ]
})

// Update chart theme colors live when user clicks Light/Dark toggle
watch(mode, (newMode) => {
  if (!chartRef.value) return
  const c = getThemeColors(newMode)
  chartRef.value.setOption({
    title: { textStyle: { color: c.text } },
    xAxis: {
      nameTextStyle: { color: c.subtext },
      axisLabel: { color: c.subtext },
      splitLine: { lineStyle: { color: c.splitLine } }
    },
    yAxis: {
      nameTextStyle: { color: c.subtext },
      axisLabel: { color: c.subtext },
      splitLine: { lineStyle: { color: c.splitLine } }
    }
  })
})

const handleUserZoom = (event) => {
  let xStart = 0, xEnd = 100, yStart = 0, yEnd = 100

  if (event.batch) {
    xStart = event.batch[0]?.start ?? zoomWindow.value.xStart
    xEnd = event.batch[0]?.end ?? zoomWindow.value.xEnd
    yStart = event.batch[1]?.start ?? zoomWindow.value.yStart
    yEnd = event.batch[1]?.end ?? zoomWindow.value.yEnd
  } else {
    xStart = event.start ?? zoomWindow.value.xStart
    xEnd = event.end ?? zoomWindow.value.xEnd
    if (event.dataZoomId && event.dataZoomId.includes('1')) {
      yStart = event.start
      yEnd = event.end
    }
  }

  zoomWindow.value = { xStart, xEnd, yStart, yEnd }
  isUserZoomed.value = xStart > 0 || xEnd < 100 || yStart > 0 || yEnd < 100
}

watch(
  () => props.chartData,
  (newData) => {
    if (!chartRef.value) return

    const updatedOptions = {
      series: [{ data: newData }]
    }

    if (isUserZoomed.value) {
      updatedOptions.dataZoom = [
        { xAxisIndex: 0, start: zoomWindow.value.xStart, end: zoomWindow.value.xEnd },
        { yAxisIndex: 0, start: zoomWindow.value.yStart, end: zoomWindow.value.yEnd }
      ]
    }

    chartRef.value.setOption(updatedOptions)
  },
  { deep: true }
)
</script>

<style scoped>
.chart-container {
  width: 100%;
  display: flex;
  justify-content: center;
}
.chart {
  width: 100%;
  height: 500px;
}
</style>
