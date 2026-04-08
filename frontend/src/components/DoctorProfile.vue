<template>
  <div class="dashboard">
    <div class="dashboard-header">
      <div>
        <h2>👨‍⚕️ Doctor Profile</h2>
      </div>
      <router-link to="/patient" class="btn btn-hms btn-outline-hms">← Back</router-link>
    </div>

    <div v-if="loading" class="loading-spinner"><div class="spinner"></div></div>

    <template v-else>
      <div class="doctor-info-card">
        <div class="doctor-avatar">{{ doctor.name?.charAt(0) || '?' }}</div>
        <div>
          <h5>{{ doctor.name }}</h5>
          <p>{{ doctor.specialization }} • {{ doctor.department_name || '' }}</p>
          <p>📞 {{ doctor.phone || 'N/A' }} • 🎓 {{ doctor.qualifications || 'N/A' }} • 📅 {{ doctor.experience_years }} yrs experience</p>
        </div>
      </div>

      <!-- Availability -->
      <div class="section-card">
        <div class="card-header-custom">
          <h5>📅 Availability (Next 7 Days)</h5>
          <router-link :to="`/patient/book/${doctor.id}`" class="btn btn-hms btn-sm-hms btn-primary-hms">📅 Book Appointment</router-link>
        </div>
        <div class="card-body-custom">
          <div v-if="availability.length" class="availability-grid">
            <div v-for="avail in availability" :key="avail.id" class="avail-slot available">
              <div class="slot-date">{{ formatDate(avail.date) }}</div>
              <div class="slot-time">{{ avail.start_time }} - {{ avail.end_time }}</div>
            </div>
          </div>
          <div v-else class="empty-state">
            <div class="empty-icon">📭</div>
            <p>No availability set for the coming week</p>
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
  name: 'DoctorProfile',
  setup() {
    const route = useRoute()
    const doctorId = route.params.id
    const doctor = ref({})
    const availability = ref([])
    const loading = ref(true)

    function formatDate(dateStr) {
      return new Date(dateStr).toLocaleDateString('en-IN', { weekday: 'short', month: 'short', day: 'numeric' })
    }

    async function loadProfile() {
      try {
        const res = await api.get(`/patient/doctors/${doctorId}`)
        doctor.value = res.data.doctor
        availability.value = res.data.availability
      } catch (err) {
        console.error(err)
      } finally {
        loading.value = false
      }
    }

    onMounted(loadProfile)
    return { doctor, availability, loading, formatDate }
  }
}
</script>
