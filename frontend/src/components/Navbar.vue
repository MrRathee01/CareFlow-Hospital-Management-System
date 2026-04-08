<template>
  <nav class="navbar navbar-expand-lg navbar-hms">
    <div class="container-fluid">
      <router-link class="navbar-brand" :to="`/${state.user.role}`">
        <span class="brand-icon">🏥</span> HMS
      </router-link>

      <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navMenu">
        <span class="navbar-toggler-icon"></span>
      </button>

      <div class="collapse navbar-collapse" id="navMenu">
        <ul class="navbar-nav me-auto">
          <!-- Admin Nav -->
          <template v-if="state.user.role === 'admin'">
            <li class="nav-item"><router-link class="nav-link" to="/admin">📊 Dashboard</router-link></li>
            <li class="nav-item"><router-link class="nav-link" to="/admin/doctors/add">➕ Add Doctor</router-link></li>
          </template>

          <!-- Doctor Nav -->
          <template v-if="state.user.role === 'doctor'">
            <li class="nav-item"><router-link class="nav-link" to="/doctor">📊 Dashboard</router-link></li>
            <li class="nav-item"><router-link class="nav-link" to="/doctor/availability">📅 Availability</router-link></li>
          </template>

          <!-- Patient Nav -->
          <template v-if="state.user.role === 'patient'">
            <li class="nav-item"><router-link class="nav-link" to="/patient">📊 Dashboard</router-link></li>
            <li class="nav-item"><router-link class="nav-link" to="/patient/history">📋 History</router-link></li>
            <li class="nav-item"><router-link class="nav-link" to="/patient/profile">👤 Profile</router-link></li>
          </template>
        </ul>

        <div class="d-flex align-items-center gap-2">
          <span class="user-badge">
            <span>👤</span> {{ state.user.username }}
            <span class="badge-role" :class="`badge-${state.user.role}`">{{ state.user.role }}</span>
          </span>
          <button class="btn btn-outline-light btn-sm" @click="handleLogout">Logout</button>
        </div>
      </div>
    </div>
  </nav>
</template>

<script>
import { getState, logout } from '../store.js'
import { useRouter } from 'vue-router'

export default {
  name: 'Navbar',
  setup() {
    const state = getState()
    const router = useRouter()

    function handleLogout() {
      logout()
      router.push('/login')
    }

    return { state, handleLogout }
  }
}
</script>
