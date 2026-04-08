<template>
  <div class="dashboard">
    <div class="dashboard-header">
      <div>
        <h2>✏️ Edit Doctor</h2>
        <p class="welcome-text">Update doctor profile</p>
      </div>
      <router-link to="/admin" class="btn btn-hms btn-outline-hms">← Back</router-link>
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
            <div class="col-md-6">
              <div class="form-group">
                <label class="form-label-hms">Specialization</label>
                <input v-model="form.specialization" type="text" class="form-control form-control-hms" required />
              </div>
            </div>
            <div class="col-md-6">
              <div class="form-group">
                <label class="form-label-hms">Department</label>
                <select v-model="form.department_id" class="form-control form-control-hms">
                  <option value="">Select</option>
                  <option v-for="dept in departments" :key="dept.id" :value="dept.id">{{ dept.name }}</option>
                </select>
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
                <label class="form-label-hms">Qualifications</label>
                <input v-model="form.qualifications" type="text" class="form-control form-control-hms" />
              </div>
            </div>
            <div class="col-md-4">
              <div class="form-group">
                <label class="form-label-hms">Experience (years)</label>
                <input v-model.number="form.experience_years" type="number" class="form-control form-control-hms" min="0" />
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
import { useRoute } from 'vue-router'
import api from '../api.js'

export default {
  name: 'EditDoctor',
  setup() {
    const route = useRoute()
    const doctorId = route.params.id
    const form = ref({})
    const departments = ref([])
    const loading = ref(true)
    const submitting = ref(false)
    const error = ref('')
    const success = ref('')

    async function loadData() {
      try {
        const [docsRes, deptRes] = await Promise.all([
          api.get('/admin/doctors'),
          api.get('/admin/departments')
        ])
        departments.value = deptRes.data
        const doc = docsRes.data.find(d => d.id == doctorId)
        if (doc) {
          form.value = { ...doc }
        }
      } catch (err) {
        error.value = 'Failed to load doctor data'
      } finally {
        loading.value = false
      }
    }

    async function handleSubmit() {
      error.value = ''
      success.value = ''
      submitting.value = true
      try {
        await api.put(`/admin/doctors/${doctorId}`, form.value)
        success.value = 'Doctor updated successfully!'
      } catch (err) {
        error.value = err.response?.data?.error || 'Update failed'
      } finally {
        submitting.value = false
      }
    }

    onMounted(loadData)
    return { form, departments, loading, submitting, error, success, handleSubmit }
  }
}
</script>
