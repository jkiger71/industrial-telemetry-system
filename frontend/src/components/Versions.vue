<template>
  <div class="p-3 p-md-4">
    <!-- Header -->
    <div class="d-flex flex-wrap justify-content-between align-items-center border-bottom pb-3 mb-4 gap-2">
      <div>
        <h5 class="mb-1 fw-semibold">Version Information</h5>
        <small class="text-body-secondary">
          Current release versions for the web platform and edge node
        </small>
      </div>
      <b-badge variant="success" pill class="px-3 py-2">
        ● System Online
      </b-badge>
    </div>

    <!-- 2-Column Version Cards -->
    <b-row class="g-3">
      <b-col cols="12" md="6">
        <div class="p-4 rounded border bg-body-tertiary h-100">
          <div class="d-flex align-items-center justify-content-between mb-2">
            <span class="text-uppercase text-body-secondary small fw-semibold">
              Software Version
            </span>
            <b-badge variant="primary" pill>Django + Vue</b-badge>
          </div>
          <div class="fs-3 font-monospace fw-bold mb-1">
            v{{ software_version }}
          </div>
          <small class="text-body-secondary">
            Backend API, MQTT Bridge & Web Dashboard
          </small>
        </div>
      </b-col>

      <b-col cols="12" md="6">
        <div class="p-4 rounded border bg-body-tertiary h-100">
          <div class="d-flex align-items-center justify-content-between mb-2">
            <span class="text-uppercase text-body-secondary small fw-semibold">
              Firmware Version
            </span>
            <b-badge variant="secondary" pill>Pico W</b-badge>
          </div>
          <div class="fs-3 font-monospace fw-bold mb-1">
            v{{ firmware_version }}
          </div>
          <small class="text-body-secondary">
            RP2040 Edge Node & Sensor Telemetry
          </small>
        </div>
      </b-col>
    </b-row>
  </div>
</template>

<script setup>
  import { ref, onMounted } from 'vue';
  import endpoints from '../services/endpoints';

  const software_version = ref("0.0.0");
  const firmware_version = ref("0.0.0");

  onMounted(async () => {
    try {
        const res = await endpoints.getSoftwareVersion();
        console.log(res);
        software_version.value = res.data.version;
      // Example: const { data } = await endpoints.getSystemInfo();
      // if (data?.software_version) software_version.value = data.software_version;
      // if (data?.firmware_version) firmware_version.value = data.firmware_version;
    } catch (err) {
      console.error('Failed to load version metadata:', err);
    }
  });
</script>
