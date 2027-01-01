<template>
  <b-navbar
    toggleable="md"
    variant="primary"
    data-bs-theme="dark"
    sticky="top"
    class="shadow-sm px-3 px-lg-4 flex-md-nowrap"
  >
    <!-- App Brand Logo -->
    <b-navbar-brand to="/dashboard" class="fw-bold d-flex align-items-center me-4">
      <font-awesome-icon :icon="['fas', 'chart-line']" class="me-2" style="color: #42b883;" />
      Telemetry Dashboard
    </b-navbar-brand>

    <!-- Responsive Mobile Hamburger Button -->
    <b-navbar-toggle target="nav-collapse" />

    <b-collapse id="nav-collapse" is-nav class="w-100">
      <!-- Left Navigation Links -->
      <b-navbar-nav class="me-auto">
        <!-- 1. LINKS VISIBLE ONLY WHEN LOGGED IN -->
        <template v-if="authStore.isAuthenticated">
          <b-nav-item to="/history" active-class="active fw-semibold">
            <font-awesome-icon :icon="['fa', 'clock-rotate-left']" class="me-1" /> History
          </b-nav-item>
          <b-nav-item to="/settings" active-class="active fw-semibold">
            <font-awesome-icon :icon="['fa', 'gear']" class="me-1" /> Settings
          </b-nav-item>
        </template>

        <!-- 2. LINKS VISIBLE ONLY WHEN LOGGED OUT -->
        <template v-else>
          <b-nav-item to="/login" active-class="active fw-semibold">
            <font-awesome-icon :icon="['fas', 'right-to-bracket']" class="me-1" /> Sign In
          </b-nav-item>
          <b-nav-item to="/register" active-class="active fw-semibold">
            <font-awesome-icon :icon="['fas', 'user-plus']" class="me-1" /> Register
          </b-nav-item>
        </template>
      </b-navbar-nav>

      <!-- Right Controls: Theme Toggle + User Profile/Logout -->
      <b-navbar-nav class="ms-auto align-items-md-center gap-2 mt-2 mt-md-0">
        <!-- Theme Toggle Button -->
        <b-button
          size="sm"
          variant="outline-light"
          type="button"
          class="d-flex align-items-center"
          :title="mode === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode'"
          @click="toggleTheme"
        >
          <font-awesome-icon :icon="['fas', mode === 'dark' ? 'sun' : 'moon']" />
          <span class="ms-1">{{ mode === 'dark' ? 'Light' : 'Dark' }}</span>
        </b-button>

        <!-- 3. USER PROFILE & ACTION SEGMENT (Logged In Only) -->
        <template v-if="authStore.isAuthenticated">
          <b-badge
            v-if="authStore.user"
            pill
            variant="light"
            text-variant="dark"
            class="py-2 px-3 fw-normal d-flex align-items-center"
          >
            <font-awesome-icon :icon="['fas', 'user']" class="me-1 text-secondary" />
            {{ authStore.user.email || authStore.user.username }}
          </b-badge>

          <b-button
            size="sm"
            variant="danger"
            class="fw-semibold d-flex align-items-center gap-1"
            :disabled="isLoggingOut"
            @click="handleLogout"
          >
            <font-awesome-icon :icon="['fas', 'right-from-bracket']" />
            <span>{{ isLoggingOut ? 'Leaving...' : 'Log Out' }}</span>
          </b-button>
        </template>
      </b-navbar-nav>
    </b-collapse>
  </b-navbar>
</template>


<script setup>
import { ref } from 'vue'
import { useColorMode } from 'bootstrap-vue-next'
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'

const authStore = useAuthStore()
const router = useRouter()
const isLoggingOut = ref(false)

// Automatically manages data-bs-theme="dark" | "light" on <html> and saves to localStorage
const mode = useColorMode({
  initialValue: 'dark',
  persist: true
})

function toggleTheme() {
  mode.value = mode.value === 'dark' ? 'light' : 'dark'
}

async function handleLogout() {
  isLoggingOut.value = true
  try {
    await authStore.logout()
    router.push('/login')
  } catch (err) {
    console.error('Logout failed:', err)
  } finally {
    isLoggingOut.value = false
  }
}
</script>


<style scoped>
.navbar {
  background-color: blue;
  border-bottom: 1px solid #e2e8f0;
  padding: 0.75rem 1.5rem;
  font-family: system-ui, sans-serif;
  position: sticky;
  top: 0;
  z-index: 1000;
}
.nav-container {
  width: 100%; 
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.nav-logo {
  font-size: 1.25rem;
  font-weight: 700;
  color: white;
  text-decoration: none;
  display: flex;
  align-items: center;
}
.icon-brand {
  color: white; 
  margin-right: 0.5rem;
}
.nav-content {
  display: flex;
  align-items: center;
  gap: 2rem;
}
.nav-links {
  list-style: none;
  display: flex;
  margin: 0;
  padding: 0;
  gap: 1.5rem;
}
.nav-links a {
  color: white;
  text-decoration: none;
  font-weight: 500;
  font-size: 0.95rem;
  padding: 0.5rem 0.25rem;
  transition: color 0.2s ease;
  display: flex;
  align-items: center;
}
.icon-link {
  margin-right: 0.4rem;
  font-size: 0.9rem;
}
.nav-links a:hover {
  color: gray;
}
.nav-links a.active {
  color: gray;
  border-bottom: 2px solid #42b883;
}
.nav-user-actions {
  display: flex;
  align-items: center;
  gap: 1rem;
  border-left: 1px solid #e2e8f0;
  padding-left: 1.5rem;
}
.user-email {
  font-size: 0.85rem;
  color: #64748b;
  background-color: #f1f5f9;
  padding: 0.25rem 0.75rem;
  border-radius: 9999px;
  display: flex;
  align-items: center;
}
.icon-user {
  margin-right: 0.35rem;
  font-size: 0.8rem;
  color: #94a3b8;
}
.btn-logout {
  background-color: #ef4444;
  color: white;
  border: none;
  padding: 0.4rem 0.85rem;
  font-size: 0.85rem;
  font-weight: 600;
  border-radius: 6px;
  cursor: pointer;
  transition: background-color 0.2s ease;
  display: flex;
  align-items: center;
  gap: 0.35rem;
}
.btn-logout:hover {
  background-color: #dc2626;
}
.btn-logout:disabled {
  background-color: #fca5a5;
  cursor: not-allowed;
}
.btn-theme-toggle {
  background-color: rgba(255, 255, 255, 0.15);
  color: #ffffff;
  border: 1px solid rgba(255, 255, 255, 0.3);
  padding: 0.35rem 0.75rem;
  font-size: 0.85rem;
  font-weight: 600;
  border-radius: 6px;
  cursor: pointer;
  display: flex;
  align-items: center;
  transition: background-color 0.2s ease;
}

.btn-theme-toggle:hover {
  background-color: rgba(255, 255, 255, 0.25);
}
</style>
