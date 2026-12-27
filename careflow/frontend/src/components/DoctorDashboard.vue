<template>
  <div class="dashboard">
    <div class="dashboard-header">
      <div>
        <h2>👋 Welcome, {{ doctor.name || 'Doctor' }}</h2>
        <p class="welcome-text">{{ doctor.specialization }} • {{ doctor.qualifications }}</p>
      </div>
      <router-link to="/doctor/availability" class="btn btn-hms btn-primary-hms">📅 Set Availability</router-link>
    </div>

    <div v-if="loading" class="loading-spinner"><div class="spinner"></div></div>

    <template v-else>
      <div v-if="msg" class="alert-hms alert-success-hms">✅ {{ msg }}</div>

      <!-- Upcoming Appointments -->
      <div class="section-card">
        <div class="card-header-custom">
          <h5>📅 Upcoming Appointments</h5>
        </div>
        <div class="card-body-custom">
          <div class="table-responsive">
            <table class="table-hms">
              <thead>
                <tr>
                  <th>#</th><th>Patient</th><th>Date</th><th>Time</th><th>Status</th><th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="appt in upcoming" :key="appt.id">
                  <td>#{{ appt.id }}</td>
                  <td class="fw-600">{{ appt.patient_name }}</td>
                  <td>{{ appt.date }}</td>
                  <td>{{ appt.time }}</td>
                  <td><span class="badge-status badge-booked">Booked</span></td>
                  <td>
                    <div class="btn-group-hms">
                      <button class="btn btn-hms btn-sm-hms btn-success-hms" @click="markStatus(appt.id, 'Completed')">✅ Complete</button>
                      <button class="btn btn-hms btn-sm-hms btn-danger-hms" @click="markStatus(appt.id, 'Cancelled')">❌ Cancel</button>
                      <router-link :to="`/doctor/treatment/${appt.id}`" class="btn btn-hms btn-sm-hms btn-primary-hms">💊 Treat</router-link>
                    </div>
                  </td>
                </tr>
                <tr v-if="!upcoming.length">
                  <td colspan="6"><div class="empty-state"><div class="empty-icon">📭</div><p>No upcoming appointments</p></div></td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- Assigned Patients -->
      <div class="section-card">
        <div class="card-header-custom">
          <h5>🧑‍🤝‍🧑 Assigned Patients</h5>
        </div>
        <div class="card-body-custom">
          <div class="table-responsive">
            <table class="table-hms">
              <thead>
                <tr>
                  <th>Name</th><th>Phone</th><th>Gender</th><th>Blood</th><th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="pat in assignedPatients" :key="pat.id">
                  <td class="fw-600">{{ pat.name }}</td>
                  <td>{{ pat.phone || '-' }}</td>
                  <td>{{ pat.gender || '-' }}</td>
                  <td>{{ pat.blood_group || '-' }}</td>
                  <td>
                    <router-link :to="`/doctor/patients/${pat.id}/history`" class="btn btn-hms btn-sm-hms btn-outline-hms">📋 View History</router-link>
                  </td>
                </tr>
                <tr v-if="!assignedPatients.length">
                  <td colspan="5"><div class="empty-state"><p>No assigned patients</p></div></td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- Past Appointments -->
      <div class="section-card">
        <div class="card-header-custom">
          <h5>📋 Past Appointments</h5>
        </div>
        <div class="card-body-custom">
          <div class="table-responsive">
            <table class="table-hms">
              <thead>
                <tr>
                  <th>#</th><th>Patient</th><th>Date</th><th>Time</th><th>Status</th><th>Diagnosis</th><th>Prescription</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="appt in pastAppointments" :key="appt.id">
                  <td>#{{ appt.id }}</td>
                  <td class="fw-600">{{ appt.patient_name }}</td>
                  <td>{{ appt.date }}</td>
                  <td>{{ appt.time }}</td>
                  <td><span class="badge-status" :class="`badge-${appt.status.toLowerCase()}`">{{ appt.status }}</span></td>
                  <td>{{ appt.treatment?.diagnosis || '-' }}</td>
                  <td>{{ appt.treatment?.prescription || '-' }}</td>
                </tr>
                <tr v-if="!pastAppointments.length">
                  <td colspan="7"><div class="empty-state"><p>No past appointments</p></div></td>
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
import api from '../api'

export default {
  name: 'DoctorDashboard',
  setup() {
    const loading = ref(true)
    const msg = ref('')
    const doctor = ref({})
    const upcoming = ref([])
    const assignedPatients = ref([])
    const pastAppointments = ref([])

    async function loadDashboard() {
      loading.value = true
      try {
        const res = await api.get('/doctor/dashboard')
        doctor.value = res.data.doctor
        upcoming.value = res.data.upcoming_appointments
        assignedPatients.value = res.data.assigned_patients

        const pastRes = await api.get('/doctor/appointments', { params: { status: '' } })
        const pastList = pastRes.data.items ?? pastRes.data
        pastAppointments.value = pastList.filter(a => a.status !== 'Booked')
      } catch (err) {
        console.error(err)
      } finally {
        loading.value = false
      }
    }

    async function markStatus(appointmentId, status) {
      const action = status === 'Completed' ? 'complete' : 'cancel'
      if (!confirm(`Are you sure you want to ${action} this appointment?`)) return

      try {
        await api.put(`/doctor/appointments/${appointmentId}/status`, { status })
        msg.value = `Appointment marked as ${status}`
        await loadDashboard()
        setTimeout(() => msg.value = '', 3000)
      } catch (err) {
        alert(err.response?.data?.error || 'Failed to update status')
      }
    }

    onMounted(loadDashboard)
    return { loading, msg, doctor, upcoming, assignedPatients, pastAppointments, markStatus }
  }
}
</script>
