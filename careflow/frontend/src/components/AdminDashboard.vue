<template>
  <div class="dashboard">
    <div class="dashboard-header">
      <div>
        <h2>👋 Welcome, Admin</h2>
        <p class="welcome-text">Hospital Management Overview</p>
      </div>
      <div class="d-flex gap-2">
        <button class="btn btn-hms btn-warning-hms" @click="triggerDailyReminders">🔔 Trigger Reminders</button>
        <button class="btn btn-hms btn-warning-hms" @click="triggerMonthlyReports">📊 Trigger Reports</button>
        <router-link to="/admin/doctors/add" class="btn btn-hms btn-primary-hms">➕ Add Doctor</router-link>
      </div>
    </div>

    <div v-if="loading" class="loading-spinner"><div class="spinner"></div></div>

    <template v-else>
      <!-- Stats -->
      <div class="stat-cards">
        <div class="stat-card primary">
          <div class="stat-icon">👨‍⚕️</div>
          <div class="stat-value">{{ stats.total_doctors }}</div>
          <div class="stat-label">Doctors</div>
        </div>
        <div class="stat-card success">
          <div class="stat-icon">🧑‍🤝‍🧑</div>
          <div class="stat-value">{{ stats.total_patients }}</div>
          <div class="stat-label">Patients</div>
        </div>
        <div class="stat-card info">
          <div class="stat-icon">📅</div>
          <div class="stat-value">{{ stats.booked_appointments }}</div>
          <div class="stat-label">Booked</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-icon">✅</div>
          <div class="stat-value">{{ stats.completed_appointments }}</div>
          <div class="stat-label">Completed</div>
        </div>
        <div class="stat-card danger">
          <div class="stat-icon">❌</div>
          <div class="stat-value">{{ stats.cancelled_appointments }}</div>
          <div class="stat-label">Cancelled</div>
        </div>
      </div>

      <!-- Registered Doctors -->
      <div class="section-card">
        <div class="card-header-custom">
          <h5>👨‍⚕️ Registered Doctors</h5>
          <div class="search-bar">
            <span class="search-icon">🔍</span>
            <input v-model="doctorSearch" class="form-control form-control-hms" 
                   placeholder="Search doctors..." @input="searchDoctors" />
          </div>
        </div>
        <div class="card-body-custom">
          <div class="table-responsive">
            <table class="table-hms">
              <thead>
                <tr>
                  <th>Name</th><th>Specialization</th><th>Phone</th><th>Experience</th><th>Status</th><th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="doc in doctors" :key="doc.id">
                  <td class="fw-600">{{ doc.name }}</td>
                  <td>{{ doc.specialization }}</td>
                  <td>{{ doc.phone || '-' }}</td>
                  <td>{{ doc.experience_years }} yrs</td>
                  <td>
                    <span class="badge-status" :class="doc.is_blacklisted ? 'badge-cancelled' : 'badge-completed'">
                      {{ doc.is_blacklisted ? 'Blacklisted' : 'Active' }}
                    </span>
                  </td>
                  <td>
                    <div class="btn-group-hms">
                      <router-link :to="`/admin/doctors/${doc.id}/edit`" class="btn btn-hms btn-sm-hms btn-outline-hms">✏️ Edit</router-link>
                      <button v-if="!doc.is_blacklisted" class="btn btn-hms btn-sm-hms btn-danger-hms" title="Blacklist" @click="blacklistDoctor(doc.id)">🚫</button>
                      <button v-else class="btn btn-hms btn-sm-hms btn-success-hms" title="Restore" @click="restoreDoctor(doc.id)">✅</button>
                      <button class="btn btn-hms btn-sm-hms btn-danger-hms" style="background:#dc3545; color:white;" title="Delete" @click="hardDeleteDoctor(doc.id)">🗑️</button>
                    </div>
                  </td>
                </tr>
                <tr v-if="!doctors.length"><td colspan="6"><div class="empty-state"><p>No doctors found</p></div></td></tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- Registered Patients -->
      <div class="section-card">
        <div class="card-header-custom">
          <h5>🧑‍🤝‍🧑 Registered Patients</h5>
          <div class="search-bar">
            <span class="search-icon">🔍</span>
            <input v-model="patientSearch" class="form-control form-control-hms" 
                   placeholder="Search patients..." @input="searchPatients" />
          </div>
        </div>
        <div class="card-body-custom">
          <div class="table-responsive">
            <table class="table-hms">
              <thead>
                <tr>
                  <th>ID</th><th>Name</th><th>Phone</th><th>Gender</th><th>Blood</th><th>Status</th><th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="pat in patients" :key="pat.id">
                  <td>#{{ pat.id }}</td>
                  <td class="fw-600">{{ pat.name }}</td>
                  <td>{{ pat.phone || '-' }}</td>
                  <td>{{ pat.gender || '-' }}</td>
                  <td>{{ pat.blood_group || '-' }}</td>
                  <td>
                    <span class="badge-status" :class="pat.is_blacklisted ? 'badge-cancelled' : 'badge-completed'">
                      {{ pat.is_blacklisted ? 'Blacklisted' : 'Active' }}
                    </span>
                  </td>
                  <td>
                    <div class="btn-group-hms">
                      <router-link :to="`/admin/patients/${pat.id}/edit`" class="btn btn-hms btn-sm-hms btn-outline-hms">✏️ Edit</router-link>
                      <button v-if="!pat.is_blacklisted" class="btn btn-hms btn-sm-hms btn-danger-hms" title="Blacklist" @click="blacklistPatient(pat.id)">🚫</button>
                      <button v-else class="btn btn-hms btn-sm-hms btn-success-hms" title="Restore" @click="restorePatient(pat.id)">✅</button>
                      <button class="btn btn-hms btn-sm-hms btn-danger-hms" style="background:#dc3545; color:white;" title="Delete" @click="hardDeletePatient(pat.id)">🗑️</button>
                    </div>
                  </td>
                </tr>
                <tr v-if="!patients.length"><td colspan="7"><div class="empty-state"><p>No patients found</p></div></td></tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- Upcoming Appointments -->
      <div class="section-card">
        <div class="card-header-custom">
          <h5>📅 Appointments</h5>
          <select v-model="apptFilter" class="form-control form-control-hms" style="max-width:150px" @change="loadAppointments">
            <option value="">All</option>
            <option value="Booked">Booked</option>
            <option value="Completed">Completed</option>
            <option value="Cancelled">Cancelled</option>
          </select>
        </div>
        <div class="card-body-custom">
          <div class="table-responsive">
            <table class="table-hms">
              <thead>
                <tr>
                  <th>#</th><th>Patient</th><th>Doctor</th><th>Date</th><th>Time</th><th>Status</th><th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="appt in appointments" :key="appt.id">
                  <td>#{{ appt.id }}</td>
                  <td class="fw-600">{{ appt.patient_name }}</td>
                  <td>{{ appt.doctor_name }}</td>
                  <td>{{ appt.date }}</td>
                  <td>{{ appt.time }}</td>
                  <td>
                    <span class="badge-status" :class="`badge-${appt.status.toLowerCase()}`">{{ appt.status }}</span>
                  </td>
                  <td>
                    <div class="btn-group-hms">
                      <button v-if="appt.status === 'Booked'" class="btn btn-hms btn-sm-hms btn-success-hms" @click="updateAppointmentStatus(appt.id, 'Completed')">✅</button>
                      <button v-if="appt.status === 'Booked'" class="btn btn-hms btn-sm-hms btn-warning-hms" @click="updateAppointmentStatus(appt.id, 'Cancelled')">❌</button>
                      <button class="btn btn-hms btn-sm-hms btn-danger-hms" style="background:#dc3545; color:white;" @click="deleteAppointment(appt.id)">🗑️</button>
                    </div>
                  </td>
                </tr>
                <tr v-if="!appointments.length"><td colspan="7"><div class="empty-state"><p>No appointments</p></div></td></tr>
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
import api from '../api'

export default {
  name: 'AdminDashboard',
  setup() {
    const loading = ref(true)
    const stats = ref({})
    const doctors = ref([])
    const patients = ref([])
    const appointments = ref([])
    const doctorSearch = ref('')
    const patientSearch = ref('')
    const apptFilter = ref('')

    async function loadAll() {
      loading.value = true
      try {
        const [statsRes, docsRes, patsRes, apptsRes] = await Promise.all([
          api.get('/admin/dashboard'),
          api.get('/admin/doctors'),
          api.get('/admin/patients'),
          api.get('/admin/appointments')
        ])
        stats.value = statsRes.data
        doctors.value = docsRes.data.items ?? docsRes.data
        patients.value = patsRes.data.items ?? patsRes.data
        appointments.value = apptsRes.data.items ?? apptsRes.data
      } catch (err) {
        console.error(err)
      } finally {
        loading.value = false
      }
    }

    async function searchDoctors() {
      const res = await api.get('/admin/doctors', { params: { search: doctorSearch.value } })
      doctors.value = res.data.items ?? res.data
    }

    async function searchPatients() {
      const res = await api.get('/admin/patients', { params: { search: patientSearch.value } })
      patients.value = res.data.items ?? res.data
    }

    async function loadAppointments() {
      const res = await api.get('/admin/appointments', { params: { status: apptFilter.value } })
      appointments.value = res.data.items ?? res.data
    }

    async function blacklistDoctor(id) {
      if (confirm('Blacklist this doctor?')) {
        await api.delete(`/admin/doctors/${id}`)
        await loadAll()
      }
    }

    async function restoreDoctor(id) {
      await api.put(`/admin/doctors/${id}/restore`)
      await loadAll()
    }

    async function blacklistPatient(id) {
      if (confirm('Blacklist this patient?')) {
        await api.delete(`/admin/patients/${id}`)
        await loadAll()
      }
    }

    async function restorePatient(id) {
      await api.put(`/admin/patients/${id}/restore`)
      await loadAll()
    }

    async function hardDeleteDoctor(id) {
      if (confirm('Permanently delete this doctor? This action cannot be undone.')) {
        await api.delete(`/admin/doctors/${id}/hard`)
        await loadAll()
      }
    }

    async function hardDeletePatient(id) {
      if (confirm('Permanently delete this patient? This action cannot be undone.')) {
        await api.delete(`/admin/patients/${id}/hard`)
        await loadAll()
      }
    }

    async function updateAppointmentStatus(id, status) {
      if (confirm(`Mark appointment as ${status}?`)) {
        await api.put(`/admin/appointments/${id}/status`, { status })
        await loadAppointments()
      }
    }

    async function deleteAppointment(id) {
      if (confirm('Permanently delete this appointment?')) {
        await api.delete(`/admin/appointments/${id}`)
        await loadAppointments()
        await loadAll() // stats update
      }
    }

    async function triggerDailyReminders() {
      try {
        const res = await api.post('/admin/trigger/reminders')
        alert(res.data.message)
      } catch (err) {
        alert('Failed to trigger daily reminders.')
      }
    }

    async function triggerMonthlyReports() {
      try {
        const res = await api.post('/admin/trigger/reports')
        alert(res.data.message)
      } catch (err) {
        alert('Failed to trigger monthly reports.')
      }
    }

    onMounted(loadAll)

    return {
      loading, stats, doctors, patients, appointments,
      doctorSearch, patientSearch, apptFilter,
      searchDoctors, searchPatients, loadAppointments,
      blacklistDoctor, restoreDoctor, blacklistPatient, restorePatient,
      hardDeleteDoctor, hardDeletePatient, updateAppointmentStatus, deleteAppointment,
      triggerDailyReminders, triggerMonthlyReports
    }
  }
}
</script>
