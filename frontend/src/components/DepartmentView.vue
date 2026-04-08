<template>
  <div class="dashboard">
    <div class="dashboard-header">
      <div>
        <h2>🏥 {{ department.name || 'Department' }}</h2>
        <p class="welcome-text">{{ department.description }}</p>
      </div>
      <router-link to="/patient" class="btn btn-hms btn-outline-hms">← Back</router-link>
    </div>

    <div v-if="loading" class="loading-spinner"><div class="spinner"></div></div>

    <template v-else>
      <div class="section-card">
        <div class="card-header-custom"><h5>👨‍⚕️ Doctors in {{ department.name }}</h5></div>
        <div class="card-body-custom">
          <div class="table-responsive">
            <table class="table-hms">
              <thead>
                <tr><th>Doctor</th><th>Specialization</th><th>Experience</th><th>Qualifications</th><th>Action</th></tr>
              </thead>
              <tbody>
                <tr v-for="doc in doctors" :key="doc.id">
                  <td class="fw-600">{{ doc.name }}</td>
                  <td>{{ doc.specialization }}</td>
                  <td>{{ doc.experience_years }} yrs</td>
                  <td>{{ doc.qualifications || '-' }}</td>
                  <td>
                    <div class="btn-group-hms">
                      <router-link :to="`/patient/doctors/${doc.id}`" class="btn btn-hms btn-sm-hms btn-outline-hms">👤 Profile</router-link>
                      <router-link :to="`/patient/book/${doc.id}`" class="btn btn-hms btn-sm-hms btn-primary-hms">📅 Book</router-link>
                    </div>
                  </td>
                </tr>
                <tr v-if="!doctors.length"><td colspan="5"><div class="empty-state"><p>No doctors in this department</p></div></td></tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import api from '../api.js'

export default {
  name: 'DepartmentView',
  setup() {
    const route = useRoute()
    const deptId = route.params.id
    const department = ref({})
    const doctors = ref([])
    const loading = ref(true)

    async function loadDepartment() {
      try {
        const res = await api.get('/patient/departments')
        const dept = res.data.find(d => d.id == deptId)
        if (dept) {
          department.value = dept
          doctors.value = dept.doctors || []
        }
      } catch (err) {
        console.error(err)
      } finally {
        loading.value = false
      }
    }

    onMounted(loadDepartment)
    return { department, doctors, loading }
  }
}
</script>
