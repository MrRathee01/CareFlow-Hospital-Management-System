<template>
  <div class="auth-page">
    <div class="auth-card">
      <div class="brand-header">
        <div class="icon">🏥</div>
        <h2>Create Account</h2>
        <p class="subtitle">Register as a patient</p>
      </div>

      <div v-if="error" class="alert-hms alert-error-hms">⚠️ {{ error }}</div>
      <div v-if="success" class="alert-hms alert-success-hms">✅ {{ success }}</div>

      <form @submit.prevent="handleRegister">
        <div class="form-group">
          <label class="form-label-hms">Full Name *</label>
          <input v-model="form.name" type="text" class="form-control form-control-hms" required />
        </div>

        <div class="form-group">
          <label class="form-label-hms">Username *</label>
          <input v-model="form.username" type="text" class="form-control form-control-hms" required />
        </div>

        <div class="form-group">
          <label class="form-label-hms">Email *</label>
          <input v-model="form.email" type="email" class="form-control form-control-hms" required />
        </div>

        <div class="form-group">
          <label class="form-label-hms">Password *</label>
          <input v-model="form.password" type="password" class="form-control form-control-hms" required minlength="6" />
        </div>

        <div class="row">
          <div class="col-6">
            <div class="form-group">
              <label class="form-label-hms">Phone</label>
              <input v-model="form.phone" type="text" class="form-control form-control-hms" />
            </div>
          </div>
          <div class="col-6">
            <div class="form-group">
              <label class="form-label-hms">Gender</label>
              <select v-model="form.gender" class="form-control form-control-hms">
                <option value="">Select</option>
                <option value="Male">Male</option>
                <option value="Female">Female</option>
                <option value="Other">Other</option>
              </select>
            </div>
          </div>
        </div>

        <button type="submit" class="btn btn-hms btn-primary-hms w-100 mt-2" :disabled="loading">
          {{ loading ? 'Creating account...' : 'Register' }}
        </button>
      </form>

      <div class="text-center mt-3">
        <span class="text-muted">Already have an account? </span>
        <router-link to="/login" class="text-primary-hms fw-600">Sign In</router-link>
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
  name: 'Register',
  setup() {
    const router = useRouter()
    const form = ref({ name: '', username: '', email: '', password: '', phone: '', gender: '' })
    const error = ref('')
    const success = ref('')
    const loading = ref(false)

    async function handleRegister() {
      error.value = ''
      success.value = ''
      loading.value = true

      try {
        const res = await api.post('/auth/register', form.value)
        setAuth(res.data.user, res.data.token)
        success.value = 'Registration successful!'
        setTimeout(() => router.push('/patient'), 500)
      } catch (err) {
        error.value = err.response?.data?.error || 'Registration failed.'
      } finally {
        loading.value = false
      }
    }

    return { form, error, success, loading, handleRegister }
  }
}
</script>
