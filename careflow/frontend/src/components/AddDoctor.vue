<template>
  <div class="dashboard">
    <div class="dashboard-header">
      <div>
        <h2>➕ Add New Doctor</h2>
        <p class="welcome-text">Create a new doctor profile</p>
      </div>
      <router-link to="/admin" class="btn btn-hms btn-outline-hms">← Back</router-link>
    </div>

    <div class="section-card">
      <div class="card-body-custom">
        <div v-if="error" class="alert-hms alert-error-hms">⚠️ {{ error }}</div>
        <div v-if="success" class="alert-hms alert-success-hms">✅ {{ success }}</div>

        <form @submit.prevent="handleSubmit">
          <div class="row">
            <div class="col-md-6">
              <div class="form-group">
                <label class="form-label-hms">Full Name *</label>
                <input v-model="form.name" type="text" class="form-control form-control-hms" required />
              </div>
            </div>
            <div class="col-md-6">
              <div class="form-group">
                <label class="form-label-hms">Username *</label>
                <input v-model="form.username" type="text" class="form-control form-control-hms" required />
              </div>
            </div>
          </div>

          <div class="row">
            <div class="col-md-6">
              <div class="form-group">
                <label class="form-label-hms">Email *</label>
                <input v-model="form.email" type="email" class="form-control form-control-hms" required />
              </div>
            </div>
            <div class="col-md-6">
              <div class="form-group">
                <label class="form-label-hms">Password *</label>
                <input v-model="form.password" type="password" class="form-control form-control-hms" required />
              </div>
            </div>
          </div>

          <div class="row">
            <div class="col-md-6">
              <div class="form-group">
                <label class="form-label-hms">Specialization *</label>
                <input v-model="form.specialization" type="text" class="form-control form-control-hms" required />
              </div>
            </div>
            <div class="col-md-6">
              <div class="form-group">
                <label class="form-label-hms">Department</label>
                <select v-model="form.department_id" class="form-control form-control-hms">
                  <option value="">Select Department</option>
                  <option v-for="dept in departments" :key="dept.id" :value="dept.id">{{ dept.name }}</option>
                  <option value="new">+ Add New Specialization / Dept...</option>
                </select>
                <div v-if="form.department_id === 'new'" class="mt-2">
                  <input v-model="newDepartmentName" type="text" class="form-control form-control-hms" placeholder="Enter new specialization/dept name" required />
                </div>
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

          <button type="submit" class="btn btn-hms btn-primary-hms mt-2" :disabled="loading">
            {{ loading ? 'Adding...' : '➕ Add Doctor' }}
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import api from '../api'

export default {
  name: 'AddDoctor',
  setup() {
    const form = ref({
      name: '', username: '', email: '', password: '',
      specialization: '', department_id: '', phone: '',
      qualifications: '', experience_years: 0
    })
    const newDepartmentName = ref('')
    const departments = ref([])
    const error = ref('')
    const success = ref('')
    const loading = ref(false)

    async function loadDepartments() {
      const res = await api.get('/admin/departments')
      departments.value = res.data
    }

    async function handleSubmit() {
      error.value = ''
      success.value = ''
      loading.value = true
      try {
        let finalDeptId = form.value.department_id
        if (finalDeptId === 'new') {
          const deptRes = await api.post('/admin/departments', { name: newDepartmentName.value })
          finalDeptId = deptRes.data.department.id
          await loadDepartments() // Refresh the list
        }

        const dataToSubmit = { ...form.value, department_id: finalDeptId }
        await api.post('/admin/doctors', dataToSubmit)
        
        success.value = 'Doctor added successfully!'
        form.value = { name: '', username: '', email: '', password: '', specialization: '', department_id: '', phone: '', qualifications: '', experience_years: 0 }
        newDepartmentName.value = ''
      } catch (err) {
        error.value = err.response?.data?.error || 'Failed to add doctor'
      } finally {
        loading.value = false
      }
    }

    onMounted(loadDepartments)
    return { form, newDepartmentName, departments, error, success, loading, handleSubmit }
  }
}
</script>
