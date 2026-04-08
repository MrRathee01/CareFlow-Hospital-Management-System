<template>
  <div class="dashboard">
    <div class="dashboard-header">
      <div>
        <h2>👋 Welcome, {{ patient.name || 'Patient' }}</h2>
        <p class="welcome-text">Manage your appointments and health records</p>
      </div>
      <div class="d-flex gap-2">
        <a @click.prevent="exportCSV" href="#" class="btn btn-hms btn-outline-hms">📥 Export CSV</a>
        <router-link to="/patient/profile" class="btn btn-hms btn-primary-hms">👤 Edit Profile</router-link>
      </div>
    </div>

    <div v-if="loading" class="loading-spinner"><div class="spinner"></div></div>

    <template v-else>
      <div v-if="msg" class="alert-hms alert-success-hms">✅ {{ msg }}</div>

      <!-- Departments -->
      <div class="section-card">
        <div class="card-header-custom">
          <h5>🏥 Departments</h5>
          <div class="search-bar">
            <span class="search-icon">🔍</span>
            <input v-model="searchQuery" class="form-control form-control-hms" placeholder="Search doctors..." @input="searchDoctors" />
          </div>
        </div>
        <div class="card-body-custom">
          <div v-if="!searchResults" class="dept-cards">
            <div v-for="dept in departments" :key="dept.id" class="dept-card" @click="$router.push(`/patient/departments/${dept.id}`)">
              <h6>{{ dept.name }}</h6>
              <p>{{ dept.description }}</p>
              <span class="doctor-count">👨‍⚕️ {{ dept.doctors_count }} doctors</span>
            </div>
          </div>
          <!-- Search Results -->
          <div v-else>
            <p class="text-muted mb-2">Search results for "{{ searchQuery }}"</p>
            <div class="table-responsive">
              <table class="table-hms">
                <thead><tr><th>Doctor</th><th>Specialization</th><th>Dept</th><th>Action</th></tr></thead>
                <tbody>
                  <tr v-for="doc in searchResults" :key="doc.id">
                    <td class="fw-600">{{ doc.name }}</td>
                    <td>{{ doc.specialization }}</td>
                    <td>{{ doc.department_name || '-' }}</td>
                    <td>
                      <router-link :to="`/patient/doctors/${doc.id}`" class="btn btn-hms btn-sm-hms btn-outline-hms">View Profile</router-link>
                    </td>
                  </tr>
                  <tr v-if="!searchResults.length"><td colspan="4"><div class="empty-state"><p>No doctors found</p></div></td></tr>
                </tbody>
              </table>
            </div>
            <button class="btn btn-hms btn-sm-hms btn-outline-hms mt-2" @click="searchResults = null; searchQuery = ''">Clear Search</button>
          </div>
        </div>
      </div>

      <!-- Upcoming Appointments -->
      <div class="section-card">
        <div class="card-header-custom"><h5>📅 Upcoming Appointments</h5></div>
        <div class="card-body-custom">
          <div class="table-responsive">
            <table class="table-hms">
              <thead><tr><th>#</th><th>Doctor</th><th>Specialization</th><th>Date</th><th>Time</th><th>Status</th><th>Actions</th></tr></thead>
              <tbody>
                <tr v-for="appt in upcomingAppointments" :key="appt.id">
                  <td>#{{ appt.id }}</td>
                  <td class="fw-600">{{ appt.doctor_name }}</td>
                  <td>{{ appt.doctor_specialization }}</td>
                  <td>{{ appt.date }}</td>
                  <td>{{ appt.time }}</td>
                  <td><span class="badge-status badge-booked">{{ appt.status }}</span></td>
                  <td>
                    <button class="btn btn-hms btn-sm-hms btn-danger-hms" @click="cancelAppointment(appt.id)">❌ Cancel</button>
                  </td>
                </tr>
                <tr v-if="!upcomingAppointments.length">
                  <td colspan="7"><div class="empty-state"><div class="empty-icon">📭</div><p>No upcoming appointments</p></div></td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- Past Appointments -->
      <div class="section-card">
        <div class="card-header-custom"><h5>📋 Past Appointments</h5></div>
        <div class="card-body-custom">
          <div class="table-responsive">
            <table class="table-hms">
              <thead>
                <tr><th>#</th><th>Doctor</th><th>Date</th><th>Status</th><th>Diagnosis</th><th>Prescription</th></tr>
              </thead>
              <tbody>
                <tr v-for="appt in pastAppointments" :key="appt.id">
                  <td>#{{ appt.id }}</td>
                  <td class="fw-600">{{ appt.doctor_name }}</td>
                  <td>{{ appt.date }}</td>
                  <td><span class="badge-status" :class="`badge-${appt.status.toLowerCase()}`">{{ appt.status }}</span></td>
                  <td>{{ appt.treatment?.diagnosis || '-' }}</td>
                  <td>{{ appt.treatment?.prescription || '-' }}</td>
                </tr>
                <tr v-if="!pastAppointments.length">
                  <td colspan="6"><div class="empty-state"><p>No past appointments</p></div></td>
                </tr>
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
import api from '../api.js'
import { getToken } from '../store.js'

export default {
  name: 'PatientDashboard',
  setup() {
    const loading = ref(true)
    const msg = ref('')
    const patient = ref({})
    const departments = ref([])
    const upcomingAppointments = ref([])
    const pastAppointments = ref([])
    const searchQuery = ref('')
    const searchResults = ref(null)

    async function loadDashboard() {
      loading.value = true
      try {
        const res = await api.get('/patient/dashboard')
        patient.value = res.data.patient
        departments.value = res.data.departments
        upcomingAppointments.value = res.data.upcoming_appointments
        pastAppointments.value = res.data.past_appointments
      } catch (err) {
        console.error(err)
      } finally {
        loading.value = false
      }
    }

    async function searchDoctors() {
      if (!searchQuery.value.trim()) {
        searchResults.value = null
        return
      }
      try {
        const res = await api.get('/patient/doctors', { params: { search: searchQuery.value } })
        searchResults.value = res.data
      } catch (err) {
        console.error(err)
      }
    }

    async function cancelAppointment(id) {
      if (!confirm('Cancel this appointment?')) return
      try {
        await api.delete(`/patient/appointments/${id}`)
        msg.value = 'Appointment cancelled'
        await loadDashboard()
        setTimeout(() => msg.value = '', 3000)
      } catch (err) {
        alert(err.response?.data?.error || 'Failed to cancel')
      }
    }

    function exportCSV() {
      const token = getToken()
      window.open(`http://localhost:5000/api/export/csv?token=${token}`, '_blank')
      // Alternative: use fetch with auth header
      api.get('/export/csv', { responseType: 'blob' }).then(res => {
        const url = window.URL.createObjectURL(new Blob([res.data]))
        const link = document.createElement('a')
        link.href = url
        link.setAttribute('download', 'treatment_history.csv')
        document.body.appendChild(link)
        link.click()
        link.remove()
        msg.value = 'CSV downloaded!'
        setTimeout(() => msg.value = '', 3000)
      }).catch(err => {
        alert('CSV export failed. ' + (err.response?.data?.error || ''))
      })
    }

    onMounted(loadDashboard)
    return { loading, msg, patient, departments, upcomingAppointments, pastAppointments, searchQuery, searchResults, searchDoctors, cancelAppointment, exportCSV }
  }
}
</script>
