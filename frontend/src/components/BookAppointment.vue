<template>
  <div class="dashboard">
    <div class="dashboard-header">
      <div>
        <h2>📅 Book Appointment</h2>
        <p class="welcome-text">Schedule an appointment with {{ doctor.name || 'doctor' }}</p>
      </div>
      <router-link to="/patient" class="btn btn-hms btn-outline-hms">← Back</router-link>
    </div>

    <div v-if="loading" class="loading-spinner"><div class="spinner"></div></div>

    <template v-else>
      <div class="doctor-info-card">
        <div class="doctor-avatar">{{ doctor.name?.charAt(0) || '?' }}</div>
        <div>
          <h5>{{ doctor.name }}</h5>
          <p>{{ doctor.specialization }}</p>
        </div>
      </div>

      <div class="section-card">
        <div class="card-body-custom">
          <div v-if="error" class="alert-hms alert-error-hms">⚠️ {{ error }}</div>
          <div v-if="success" class="alert-hms alert-success-hms">✅ {{ success }}</div>

          <div v-if="!availability.length" class="alert-hms alert-info-hms">ℹ️ This doctor has no availability set for the coming week.</div>

          <form v-else @submit.prevent="bookAppointment">
            <div class="form-group">
              <label class="form-label-hms">Select Date *</label>
              <select v-model="form.date" class="form-control form-control-hms" required @change="updateTimeRange">
                <option value="">Choose a date</option>
                <option v-for="avail in availability" :key="avail.date" :value="avail.date">
                  {{ formatDate(avail.date) }} ({{ avail.start_time }} - {{ avail.end_time }})
                </option>
              </select>
            </div>

            <div v-if="form.date" class="form-group">
              <label class="form-label-hms">Select Time *</label>
              <select v-model="form.time" class="form-control form-control-hms" required>
                <option value="">Choose a time</option>
                <option v-for="time in timeSlots" :key="time" :value="time">{{ time }}</option>
              </select>
            </div>

            <div class="form-group">
              <label class="form-label-hms">Notes (optional)</label>
              <textarea v-model="form.notes" class="form-control form-control-hms" rows="2" placeholder="Reason for visit..."></textarea>
            </div>

            <button type="submit" class="btn btn-hms btn-primary-hms mt-2" :disabled="submitting || !form.date || !form.time">
              {{ submitting ? 'Booking...' : '📅 Confirm Booking' }}
            </button>
          </form>
        </div>
      </div>
    </template>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '../api.js'

export default {
  name: 'BookAppointment',
  setup() {
    const route = useRoute()
    const router = useRouter()
    const doctorId = route.params.doctorId
    const doctor = ref({})
    const availability = ref([])
    const timeSlots = ref([])
    const form = ref({ date: '', time: '', notes: '' })
    const loading = ref(true)
    const submitting = ref(false)
    const error = ref('')
    const success = ref('')

    function formatDate(dateStr) {
      return new Date(dateStr).toLocaleDateString('en-IN', { weekday: 'short', month: 'short', day: 'numeric' })
    }

    function generateTimeSlots(start, end) {
      const slots = []
      let [startH, startM] = start.split(':').map(Number)
      const [endH, endM] = end.split(':').map(Number)
      
      while (startH < endH || (startH === endH && startM < endM)) {
        slots.push(`${String(startH).padStart(2, '0')}:${String(startM).padStart(2, '0')}`)
        startM += 30
        if (startM >= 60) {
          startH += 1
          startM = 0
        }
      }
      return slots
    }

    function updateTimeRange() {
      const avail = availability.value.find(a => a.date === form.value.date)
      if (avail) {
        timeSlots.value = generateTimeSlots(avail.start_time, avail.end_time)
      }
      form.value.time = ''
    }

    async function loadDoctor() {
      try {
        const res = await api.get(`/patient/doctors/${doctorId}`)
        doctor.value = res.data.doctor
        availability.value = res.data.availability
      } catch (err) {
        error.value = 'Failed to load doctor information'
      } finally {
        loading.value = false
      }
    }

    async function bookAppointment() {
      error.value = ''
      success.value = ''
      submitting.value = true
      try {
        await api.post('/patient/appointments', {
          doctor_id: parseInt(doctorId),
          date: form.value.date,
          time: form.value.time,
          notes: form.value.notes
        })
        success.value = 'Appointment booked successfully!'
        setTimeout(() => router.push('/patient'), 1500)
      } catch (err) {
        error.value = err.response?.data?.error || 'Failed to book appointment'
      } finally {
        submitting.value = false
      }
    }

    onMounted(loadDoctor)
    return { doctor, availability, timeSlots, form, loading, submitting, error, success, formatDate, updateTimeRange, bookAppointment }
  }
}
</script>
