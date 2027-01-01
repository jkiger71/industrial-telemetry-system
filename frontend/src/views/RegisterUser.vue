<template>
  <b-container
    class="d-flex justify-content-center align-items-center py-4"
    style="min-height: calc(100vh - 65px);"
  >
    <b-card class="shadow-sm border-0 rounded-4 p-3 p-sm-4 w-100" style="max-width: 420px;">
      <h2 class="fw-bold mb-1 text-body-emphasis">Create Account</h2>
      <p class="text-body-secondary small mb-4">Join us by filling out the form details below</p>

      <!-- Backend Multi-field / String Error Handling Component -->
      <b-alert
        v-if="authStore.error"
        variant="danger"
        :model-value="true"
        class="py-2 small text-start"
      >
        <ul v-if="typeof authStore.error === 'object'" class="mb-0 ps-3">
          <li v-for="(errors, field) in authStore.error" :key="field">
            <strong>{{ field }}:</strong> {{ Array.isArray(errors) ? errors[0] : errors }}
          </li>
        </ul>
        <span v-else>{{ authStore.error }}</span>
      </b-alert>

      <b-form @submit.prevent="handleRegister">
        <b-form-group
          label="Username"
          label-for="reg-username"
          label-class="fw-semibold small text-body-secondary mb-1"
          class="mb-3 text-start"
        >
          <b-form-input
            id="reg-username"
            v-model="form.username"
            type="text"
            size="lg"
            required
            placeholder="Choose a username"
            :disabled="authStore.loading"
          />
        </b-form-group>

        <b-form-group
          label="Email Address"
          label-for="reg-email"
          label-class="fw-semibold small text-body-secondary mb-1"
          class="mb-3 text-start"
        >
          <b-form-input
            id="reg-email"
            v-model="form.email"
            type="email"
            size="lg"
            required
            placeholder="you@example.com"
            :disabled="authStore.loading"
          />
        </b-form-group>

        <b-form-group
          label="Password"
          label-for="reg-password"
          label-class="fw-semibold small text-body-secondary mb-1"
          class="mb-3 text-start"
        >
          <b-form-input
            id="reg-password"
            v-model="form.password"
            type="password"
            size="lg"
            required
            placeholder="Create password"
            :disabled="authStore.loading"
          />
        </b-form-group>

        <b-form-group
          label="Confirm Password"
          label-for="confirm-password"
          label-class="fw-semibold small text-body-secondary mb-1"
          class="mb-4 text-start"
        >
          <b-form-input
            id="confirm-password"
            v-model="form.confirmPassword"
            type="password"
            size="lg"
            required
            placeholder="Repeat password"
            :state="passwordsDoNotMatch ? false : null"
            :disabled="authStore.loading"
          />
          <b-form-invalid-feedback :state="!passwordsDoNotMatch">
            Passwords do not match
          </b-form-invalid-feedback>
        </b-form-group>

        <div class="d-grid">
          <b-button
            size="lg"
            type="submit"
            class="btn-vue-primary fw-semibold"
            :disabled="authStore.loading || passwordsDoNotMatch"
          >
            {{ authStore.loading ? 'Creating account...' : 'Register' }}
          </b-button>
        </div>
      </b-form>

      <p class="text-center text-body-secondary small mt-4 mb-0">
        Already have an account?
        <router-link to="/login" class="vue-link fw-semibold text-decoration-none">
          Sign in here
        </router-link>
      </p>
    </b-card>
  </b-container>
</template>

<script setup>
import { reactive, computed } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'

const authStore = useAuthStore()
const router = useRouter()

const form = reactive({
  username: '',
  email: '',
  password: '',
  confirmPassword: ''
})

const passwordsDoNotMatch = computed(() => {
  return Boolean(form.password && form.confirmPassword && form.password !== form.confirmPassword)
})

async function handleRegister() {
  if (passwordsDoNotMatch.value) return

  try {
    await authStore.register({
      username: form.username,
      email: form.email,
      password: form.password
    })

    // Redirect to login after successful account generation
    router.push('/login')
  } catch (err) {
    console.error('Registration submission error:', err)
  }
}
</script>

<style scoped>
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
