<template>
  <b-form @submit.prevent="handleSubmit">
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

    <b-form-group
      label="Network Name"
      label-for="network"
      label-class="fw-semibold small text-body-secondary mb-1"
      class="mb-3 text-start"
    >
      <b-form-input
        id="network"
        v-model="networkName"
        type="text"
        size="lg"
        required
        placeholder="Enter your network's name"
        :disabled="sending"
      />
    </b-form-group>

    <b-form-group
      label="Password"
      label-for="password"
      label-class="fw-semibold small text-body-secondary mb-1"
      class="mb-4 text-start"
    >
      <b-form-input
        id="password"
        v-model="password"
        type="password"
        size="lg"
        required
        placeholder="Enter your password"
        :disabled="sending"
      />
    </b-form-group>

    <div class="d-flex justify-content-center">
      <b-button
        type="submit"
        variant="success"
        class="px-5 fw-semibold"
        :disabled="sending"
      >
        {{ sending ? 'Sending...' : 'Submit' }}
      </b-button>
    </div>
  </b-form>
</template>

<script setup>
import { ref } from 'vue'
import endpoints from '../services/endpoints'

const networkName = ref('')
const password = ref('')
const sending = ref(false)
const statusMessage = ref('')
const statusVariant = ref('success')

async function handleSubmit() {
  sending.value = true
  statusMessage.value = ''
  try {
    const response = await endpoints.sendWifiCredentials({
      ssid: networkName.value,
      password: password.value
    })
    statusVariant.value = 'success'
    statusMessage.value = response.data?.detail || 'Wi-Fi credentials sent to gateway.'
    password.value = '' // Clear password from component memory once sent
  } catch (err) {
    console.error('Failed to send Wi-Fi credentials:', err)
    statusVariant.value = 'danger'
    statusMessage.value = err.response?.data?.detail || 'Failed to reach gateway.'
  } finally {
    sending.value = false
  }
}
</script>
<style lang="css" scoped>
:deep(.alert-dismissible .btn-close) {
  top: 50%;
  transform: translateY(-50%);
  padding: 0.5rem 1rem;
}
</style>
