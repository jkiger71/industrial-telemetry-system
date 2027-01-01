import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import LoginView from '@/views/Login.vue'
import Dashboard from '../views/Dashboard.vue'
import RegisterUser from '../views/RegisterUser.vue'
import Settings from '../views/Settings.vue'
import History from '../views/History.vue'
import TestReview from '../views/TestReview.vue'


const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/login',
      alias: '/',
      name: 'login',
      component: LoginView,
      meta: { guestOnly: true } 
    },
    {
      path: '/dashboard',
      name: 'dashboard',
      component: Dashboard,
      meta: { requiresAuth: true } 
    },
    {
      path: '/history',
      name: 'history',
      component: History,
      meta: { requiresAuth: true } 
    },
    {
      path: '/test_review/:id',
      name: 'test_review',
      component: TestReview,
      props: true,
      meta: { requiresAuth: true } 
    },
    {
      path: '/settings',
      name: 'Settings',
      component: Settings,
      meta: { requiresAuth: true } 
    },
    {
      path: '/register',
      name: 'register',
      component: RegisterUser,
      meta: { requiresAuth: false } 
    },
  ],
})

// Global Path Guard Hook
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()

  // Guard 1: User tries to access a protected page but is logged out
  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next({ path: '/login' })
  } 
  // Guard 2: User is already logged in but tries to navigate back to /login
  else if (to.meta.guestOnly && authStore.isAuthenticated) {
    next({ path: '/dashboard' })
  } 
  // Allow normal navigation if checks pass
  else {
    next()
  }
})

export default router
