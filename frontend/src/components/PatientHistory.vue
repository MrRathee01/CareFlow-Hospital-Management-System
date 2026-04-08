<template>
  <div class="dashboard">
    <div class="dashboard-header">
      <div>
        <h2>📋 Patient History</h2>
        <p class="welcome-text" v-if="patientInfo">{{ patientInfo.name }} — Treatment records</p>
      </div>
      <button @click="$router.back()" class="btn btn-hms btn-outline-hms">← Back</button>
    </div>

    <div v-if="loading" class="loading-spinner"><div class="spinner"></div></div>

    <template v-else>
      <!-- Patient Info (doctor view) -->
      <div v-if="patientInfo" class="doctor-info-card">
        <div class="doctor-avatar">{{ patientInfo.name?.charAt(0) || '?' }}</div>
        <div>
          <h5>{{ patientInfo.name }}</h5>
          <p>📞 {{ patientInfo.phone || 'N/A' }} • 🩸 {{ patientInfo.blood_group || 'N/A' }} • {{ patientInfo.gender || '' }}</p>
        </div>
      </div>

      <div class="section-card">
        <div class="card-header-custom"><h5>📋 Treatment History</h5></div>
        <div class="card-body-custom">
          <div class="table-responsive">
            <table class="table-hms">
              <thead>
                <tr>
                  <th>#</th><th>Date</th><th>Doctor</th><th>Specialization</th><th>Diagnosis</th><th>Prescription</th><th>Notes</th><th>Next Visit</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(appt, index) in appointments" :key="appt.id">
                  <td>{{ index + 1 }}</td>
                  <td>{{ appt.date }}</td>
                  <td class="fw-600">{{ appt.doctor_name }}</td>
                  <td>{{ appt.doctor_specialization || '-' }}</td>
                  <td>{{ appt.treatment?.diagnosis || '-' }}</td>
                  <td>{{ appt.treatment?.prescription || '-' }}</td>
                  <td>{{ appt.treatment?.notes || '-' }}</td>
                  <td>{{ appt.treatment?.next_visit || '-' }}</td>
                </tr>
                <tr v-if="!appointments.length">
                  <td colspan="8">
                    <div class="empty-state">
                      <div class="empty-icon">📭</div>
                      <p>No treatment history found</p>
                    </div>
                  </td>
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
import { useRoute } from 'vue-router'
import api from '../api.js'
import { getUser } from '../store.js'

export default {
  name: 'PatientHistory',
  setup() {
    const route = useRoute()
    const user = getUser()
    const appointments = ref([])
    const patientInfo = ref(null)
    const loading = ref(true)

    async function loadHistory() {
      try {
        if (user.role === 'doctor' && route.params.patientId) {
          // Doctor viewing patient history
          const res = await api.get(`/doctor/patients/${route.params.patientId}/history`)
          appointments.value = res.data.appointments
          patientInfo.value = res.data.patient
        } else {
          // Patient viewing own history
          const res = await api.get('/patient/history')
          appointments.value = res.data
        }
      } catch (err) {
        console.error(err)
      } finally {
        loading.value = false
      }
    }

    onMounted(loadHistory)
    return { appointments, patientInfo, loading }
  }
}
</script>
