<template>
  <div class="auth-page">
    <div class="auth-card">
      <div class="brand-header">
        <div class="icon">🏥</div>
        <h2>Welcome Back</h2>
        <p class="subtitle">Sign in to Hospital Management System</p>
      </div>

      <div v-if="error" class="alert-hms alert-error-hms">⚠️ {{ error }}</div>

      <form @submit.prevent="handleLogin">
        <div class="form-group">
          <label class="form-label-hms">Username</label>
          <input v-model="form.username" type="text" class="form-control form-control-hms" 
                 placeholder="Enter username" required id="login-username" />
        </div>

        <div class="form-group">
          <label class="form-label-hms">Password</label>
          <input v-model="form.password" type="password" class="form-control form-control-hms"
                 placeholder="Enter password" required id="login-password" />
        </div>

        <button type="submit" class="btn btn-hms btn-primary-hms w-100 mt-2" :disabled="loading" id="login-btn">
          <span v-if="loading" class="spinner-border spinner-border-sm"></span>
          {{ loading ? 'Signing in...' : 'Sign In' }}
        </button>
      </form>

      <div class="text-center mt-3">
        <span class="text-muted">Don't have an account? </span>
        <router-link to="/register" class="text-primary-hms fw-600">Register as Patient</router-link>
      </div>

      <div class="mt-3 p-2 bg-primary-light" style="border-radius: 0.5rem; font-size: 0.8rem;">
        <p class="fw-600 mb-1">Demo Credentials:</p>
        <p class="mb-0"><strong>Admin:</strong> admin / admin123</p>
        <p class="mb-0"><strong>Doctor:</strong> dr.smith / doctor123</p>
        <p class="mb-0"><strong>Patient:</strong> john / patient123</p>
      </div>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api.js'
import { setAuth } from '../store.js'

export default {
  name: 'Login',
  setup() {
    const router = useRouter()
    const form = ref({ username: '', password: '' })
    const error = ref('')
    const loading = ref(false)

    async function handleLogin() {
      error.value = ''
      loading.value = true

      try {
        const res = await api.post('/auth/login', form.value)
        setAuth(res.data.user, res.data.token, res.data.profile || null)
        router.push(`/${res.data.user.role}`)
      } catch (err) {
        error.value = err.response?.data?.error || 'Login failed. Please try again.'
      } finally {
        loading.value = false
      }
    }

    return { form, error, loading, handleLogin }
  }
}
</script>
