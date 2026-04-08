<template>
  <div class="dashboard">
    <div class="dashboard-header">
      <div>
        <h2>👤 Edit Profile</h2>
        <p class="welcome-text">Update your personal information</p>
      </div>
      <router-link to="/patient" class="btn btn-hms btn-outline-hms">← Back</router-link>
    </div>

    <div v-if="loading" class="loading-spinner"><div class="spinner"></div></div>

    <div v-else class="section-card">
      <div class="card-body-custom">
        <div v-if="error" class="alert-hms alert-error-hms">⚠️ {{ error }}</div>
        <div v-if="success" class="alert-hms alert-success-hms">✅ {{ success }}</div>

        <form @submit.prevent="handleSubmit">
          <div class="row">
            <div class="col-md-6">
              <div class="form-group">
                <label class="form-label-hms">Full Name</label>
                <input v-model="form.name" type="text" class="form-control form-control-hms" required />
              </div>
            </div>
            <div class="col-md-6">
              <div class="form-group">
                <label class="form-label-hms">Email</label>
                <input v-model="form.email" type="email" class="form-control form-control-hms" required />
              </div>
            </div>
          </div>
          <div class="row">
            <div class="col-md-4">
              <div class="form-group">
                <label class="form-label-hms">Phone</label>
                <input v-model="form.phone" type="text" class="form-control form-control-hms" />
              </div>
            </div>
            <div class="col-md-4">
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
            <div class="col-md-4">
              <div class="form-group">
                <label class="form-label-hms">Blood Group</label>
                <select v-model="form.blood_group" class="form-control form-control-hms">
                  <option value="">Select</option>
                  <option v-for="bg in ['A+','A-','B+','B-','O+','O-','AB+','AB-']" :key="bg" :value="bg">{{ bg }}</option>
                </select>
              </div>
            </div>
          </div>
          <div class="row">
            <div class="col-md-6">
              <div class="form-group">
                <label class="form-label-hms">Date of Birth</label>
                <input v-model="form.date_of_birth" type="date" class="form-control form-control-hms" />
              </div>
            </div>
            <div class="col-md-6">
              <div class="form-group">
                <label class="form-label-hms">Address</label>
                <input v-model="form.address" type="text" class="form-control form-control-hms" />
              </div>
            </div>
          </div>
          <button type="submit" class="btn btn-hms btn-primary-hms mt-2" :disabled="submitting">
            {{ submitting ? 'Saving...' : '💾 Save Changes' }}
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import api from '../api.js'

export default {
  name: 'EditProfile',
  setup() {
    const form = ref({})
    const loading = ref(true)
    const submitting = ref(false)
    const error = ref('')
    const success = ref('')

    async function loadProfile() {
      try {
        const res = await api.get('/patient/profile')
        form.value = { ...res.data }
      } catch (err) {
        error.value = 'Failed to load profile'
      } finally {
        loading.value = false
      }
    }

    async function handleSubmit() {
      error.value = ''
      success.value = ''
      submitting.value = true
      try {
        await api.put('/patient/profile', form.value)
        success.value = 'Profile updated successfully!'
      } catch (err) {
        error.value = err.response?.data?.error || 'Update failed'
      } finally {
        submitting.value = false
      }
    }

    onMounted(loadProfile)
    return { form, loading, submitting, error, success, handleSubmit }
  }
}
</script>
