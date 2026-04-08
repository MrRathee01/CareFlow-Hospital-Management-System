<template>
  <div class="dashboard">
    <div class="dashboard-header">
      <div>
        <h2>📅 Set Availability</h2>
        <p class="welcome-text">Set your available hours for the next 7 days</p>
      </div>
      <router-link to="/doctor" class="btn btn-hms btn-outline-hms">← Back</router-link>
    </div>

    <div v-if="msg" class="alert-hms alert-success-hms">✅ {{ msg }}</div>
    <div v-if="error" class="alert-hms alert-error-hms">⚠️ {{ error }}</div>

    <div class="section-card">
      <div class="card-header-custom"><h5>📅 Weekly Availability</h5></div>
      <div class="card-body-custom">
        <form @submit.prevent="saveAvailability">
          <div class="availability-grid">
            <div v-for="slot in slots" :key="slot.date" class="avail-slot" :class="{ available: slot.enabled }">
              <div class="form-check mb-2">
                <input class="form-check-input" type="checkbox" v-model="slot.enabled" :id="`chk-${slot.date}`" />
                <label class="form-check-label fw-600" :for="`chk-${slot.date}`">{{ slot.dayName }}</label>
              </div>
              <div class="slot-date">{{ slot.dateFormatted }}</div>
              <div v-if="slot.enabled" class="mt-2">
                <div class="form-group mb-1">
                  <label class="form-label-hms" style="font-size:0.75rem">Start</label>
                  <input v-model="slot.start_time" type="time" class="form-control form-control-hms" style="font-size:0.85rem" />
                </div>
                <div class="form-group mb-0">
                  <label class="form-label-hms" style="font-size:0.75rem">End</label>
                  <input v-model="slot.end_time" type="time" class="form-control form-control-hms" style="font-size:0.85rem" />
                </div>
              </div>
            </div>
          </div>
          <button type="submit" class="btn btn-hms btn-primary-hms mt-3" :disabled="saving">
            {{ saving ? 'Saving...' : '💾 Save Availability' }}
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import api from '../api.js'

export default {
  name: 'DoctorAvailability',
  setup() {
    const slots = ref([])
    const msg = ref('')
    const error = ref('')
    const saving = ref(false)

    const dayNames = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']

    function generateSlots() {
      const today = new Date()
      const result = []
      for (let i = 0; i < 7; i++) {
        const d = new Date(today)
        d.setDate(d.getDate() + i)
        const dateStr = d.toISOString().split('T')[0]
        result.push({
          date: dateStr,
          dayName: dayNames[d.getDay()],
          dateFormatted: d.toLocaleDateString('en-IN', { month: 'short', day: 'numeric' }),
          enabled: d.getDay() !== 0, // Default: off on Sunday
          start_time: '09:00',
          end_time: '17:00'
        })
      }
      return result
    }

    async function loadAvailability() {
      slots.value = generateSlots()
      try {
        const res = await api.get('/doctor/availability')
        for (const avail of res.data) {
          const slot = slots.value.find(s => s.date === avail.date)
          if (slot) {
            slot.enabled = true
            slot.start_time = avail.start_time
            slot.end_time = avail.end_time
          }
        }
      } catch (err) {
        console.error(err)
      }
    }

    async function saveAvailability() {
      error.value = ''
      msg.value = ''
      saving.value = true

      const enabledSlots = slots.value
        .filter(s => s.enabled)
        .map(s => ({ date: s.date, start_time: s.start_time, end_time: s.end_time }))

      try {
        await api.post('/doctor/availability', { slots: enabledSlots })
        msg.value = 'Availability saved successfully!'
      } catch (err) {
        error.value = err.response?.data?.error || 'Failed to save'
      } finally {
        saving.value = false
      }
    }

    onMounted(loadAvailability)
    return { slots, msg, error, saving, saveAvailability }
  }
}
</script>
