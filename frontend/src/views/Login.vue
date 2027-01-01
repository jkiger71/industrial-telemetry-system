<template>
  <b-container class="d-flex justify-content-center align-items-center py-4" style="min-height: calc(100vh - 65px);">
    <b-card class="shadow-sm border-0 rounded-4 p-3 p-sm-4 w-100" style="max-width: 420px;">
      <h2 class="fw-bold mb-1 text-body-emphasis">Welcome Back</h2>
      <p class="text-muted small mb-4">Please sign in to your account</p>

      <!-- Error Message Notification -->
      <b-alert
        v-if="authStore.error"
        variant="danger"
        :model-value="true"
        class="py-2 small"
      >
        {{ authStore.error }}
      </b-alert>

      <b-form @submit.prevent="handleLogin">
        <b-form-group
          label="Username"
          label-for="username"
          label-class="fw-semibold small text-secondary mb-1"
          class="mb-3 text-start"
        >
          <b-form-input
            id="username"
            v-model="form.username"
            type="text"
            size="lg"
            required
            placeholder="Enter your username"
            :disabled="authStore.loading"
          />
        </b-form-group>

        <b-form-group
          label="Password"
          label-for="password"
          label-class="fw-semibold small text-secondary mb-1"
          class="mb-4 text-start"
        >
          <b-form-input
            id="password"
            v-model="form.password"
            type="password"
            size="lg"
            required
            placeholder="Enter your password"
            :disabled="authStore.loading"
          />
        </b-form-group>

        <!-- Primary Action -->
        <div class="d-grid">
          <b-button
            size="lg"
            type="submit"
            class="btn-vue-primary fw-semibold"
            :disabled="authStore.loading"
          >
            {{ authStore.loading ? 'Logging in...' : 'Sign In' }}
          </b-button>
        </div>
      </b-form>

      <!-- Subtle Divider -->
      <div class="d-flex align-items-center my-3 text-muted small">
        <hr class="flex-grow-1 my-0" />
        <span class="px-3 text-uppercase" style="font-size: 0.75rem;">or</span>
        <hr class="flex-grow-1 my-0" />
      </div>

      <!-- Secondary Demo Action -->
      <div class="d-grid">
        <b-button
          size="lg"
          variant="outline-secondary"
          type="button"
          class="fw-semibold"
          :disabled="authStore.loading"
          @click="handleDemoLogin"
        >
          Try Demo Mode
        </b-button>
      </div>

      <p class="text-center text-muted small mt-4 mb-0">
        Don't have an account?
        <router-link to="/register" class="vue-link fw-semibold text-decoration-none">
          Register here
        </router-link>
      </p>
    </b-card>
  </b-container>
</template>

<script setup>
import { reactive } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'

const authStore = useAuthStore()
const router = useRouter()

const form = reactive({
  username: '',
  password: ''
})

async function handleLogin() {
  try {
    await authStore.login({
      username: form.username,
      password: form.password
    })
    router.push('/dashboard')
  } catch (err) {
    console.error('Login form error:', err)
  }
}
async function handleDemoLogin() {
  try {
    await authStore.loginDemo()
    router.push('/dashboard')
  } catch (err) {
    console.error('Demo login error:', err)
  }
}
</script>

<style scoped>
/* Brand accent overrides (since your Bootstrap is in @layer, these apply cleanly) */
.btn-vue-primary {
  background-color: #42b883;
  border-color: #42b883;
  color: #ffffff;
}

.btn-vue-primary:hover:not(:disabled),
.btn-vue-primary:active:not(:disabled) {
  background-color: #359f70;
  border-color: #359f70;
}

.btn-vue-primary:disabled {
  background-color: #a2dec2;
  border-color: #a2dec2;
}

.form-control:focus {
  border-color: #42b883;
  box-shadow: 0 0 0 0.25rem rgba(66, 184, 131, 0.2);
}

.vue-link {
  color: #42b883;
}

.vue-link:hover {
  text-decoration: underline !important;
}
</style>
