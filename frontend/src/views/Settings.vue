<template>
    <b-container class="py-4" style="max-width: 960px;">
        <b-card no-body class="shadow-sm rounded-4"> 
            <b-tabs card>
                <b-tab
                    title="Sensor Controls"
                >
                    <SensorControls :config="deviceConfig" @updated="deviceConfig = $event"></SensorControls>
                </b-tab>
                <b-tab
                    title="Offsets"
                >
                    <Offsets :config="deviceConfig" @updated="deviceConfig = $event"></Offsets>
                </b-tab>
                <b-tab
                  title="Wifi Setup"
                >
                    <Wifi></Wifi>
                </b-tab>
                <b-tab
                    title="Version Numbers"
                >
                    <Versions></Versions>
                </b-tab>
            </b-tabs>
      
        </b-card>
    </b-container>
</template>

<script setup>
import { onMounted, ref } from 'vue';
import Wifi from "../components/Wifi.vue"
import SensorControls from '../components/SensorControls.vue';
import Offsets from '../components/Offsets.vue';
import Versions from '../components/Versions.vue';
import endpoints from '../services/endpoints.js';
const isLoading = ref(true);
const deviceConfig = ref({});

onMounted(async () => {
  try {
    const response = await endpoints.getDeviceConfig()
    const data = response.data

    deviceConfig.value = data;

  } catch (err) {
    console.error('Failed to load device config:', err)
  } finally {
    isLoading.value = false;
  }
})
</script>