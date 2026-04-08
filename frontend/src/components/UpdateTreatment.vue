<template>
  <div class="dashboard">
    <div class="dashboard-header">
      <div>
        <h2>💊 Update Treatment</h2>
        <p class="welcome-text">Enter diagnosis and prescription for appointment #{{ appointmentId }}</p>
      </div>
      <router-link to="/doctor" class="btn btn-hms btn-outline-hms">← Back</router-link>
    </div>

    <div v-if="loading" class="loading-spinner"><div class="spinner"></div></div>

    <template v-else>
      <div v-if="appointment" class="doctor-info-card">
        <div class="doctor-avatar">{{ appointment.patient_name?.charAt(0) || '?' }}</div>
        <div>
          <h5>{{ appointment.patient_name }}</h5>
          <p>Date: {{ appointment.date }} at {{ appointment.time }} • Status: {{ appointment.status }}</p>
        </div>
      </div>

      <div class="section-card">
        <div class="card-body-custom">
          <div v-if="error" class="alert-hms alert-error-hms">⚠️ {{ error }}</div>
          <div v-if="success" class="alert-hms alert-success-hms">✅ {{ success }}</div>

          <form @submit.prevent="handleSubmit">
            <div class="form-group">
              <label class="form-label-hms">Diagnosis *</label>
              <textarea v-model="form.diagnosis" class="form-control form-control-hms" rows="3" required></textarea>
            </div>
            <div class="form-group">
              <label class="form-label-hms">Prescription *</label>
              <textarea v-model="form.prescription" class="form-control form-control-hms" rows="3" required></textarea>
            </div>
            <div class="form-group">
              <label class="form-label-hms">Notes</label>
              <textarea v-model="form.notes" class="form-control form-control-hms" rows="2"></textarea>
            </div>
            <div class="form-group">
              <label class="form-label-hms">Next Visit Date</label>
              <input v-model="form.next_visit" type="date" class="form-control form-control-hms" />
            </div>
            <button type="submit" class="btn btn-hms btn-primary-hms mt-2" :disabled="submitting">
              {{ submitting ? 'Saving...' : (isUpdate ? '💾 Update Treatment' : '💊 Add Treatment') }}
            </button>
          </form>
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
  name: 'UpdateTreatment',
  setup() {
    const route = useRoute()
    const appointmentId = route.params.appointmentId
    const appointment = ref(null)
    const form = ref({ diagnosis: '', prescription: '', notes: '', next_visit: '' })
    const loading = ref(true)
    const submitting = ref(false)
    const error = ref('')
    const success = ref('')
    const isUpdate = ref(false)
    const treatmentId = ref(null)

    async function loadAppointment() {
      try {
        const res = await api.get(`/appointments/${appointmentId}`)
        appointment.value = res.data
        if (res.data.treatment) {
          isUpdate.value = true
          treatmentId.value = res.data.treatment.id
          form.value = {
            diagnosis: res.data.treatment.diagnosis || '',
            prescription: res.data.treatment.prescription || '',
            notes: res.data.treatment.notes || '',
            next_visit: res.data.treatment.next_visit || ''
          }
        }
      } catch (err) {
        error.value = 'Failed to load appointment'
      } finally {
        loading.value = false
      }
    }

    async function handleSubmit() {
      error.value = ''
      success.value = ''
      submitting.value = true
      try {
        if (isUpdate.value) {
          await api.put(`/doctor/treatments/${treatmentId.value}`, form.value)
          success.value = 'Treatment updated!'
        } else {
          await api.post('/doctor/treatments', { appointment_id: parseInt(appointmentId), ...form.value })
          success.value = 'Treatment added and appointment marked as completed!'
          isUpdate.value = true
        }
      } catch (err) {
        error.value = err.response?.data?.error || 'Failed to save treatment'
      } finally {
        submitting.value = false
      }
    }

    onMounted(loadAppointment)
    return { appointmentId, appointment, form, loading, submitting, error, success, isUpdate, handleSubmit }
  }
}
</script>
