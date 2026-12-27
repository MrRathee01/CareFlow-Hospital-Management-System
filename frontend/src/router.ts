import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import { getUser } from './store'

import Home from './components/Home.vue'
import Login from './components/Login.vue'
import Register from './components/Register.vue'
import AdminDashboard from './components/AdminDashboard.vue'
import DoctorDashboard from './components/DoctorDashboard.vue'
import PatientDashboard from './components/PatientDashboard.vue'
import AddDoctor from './components/AddDoctor.vue'
import EditDoctor from './components/EditDoctor.vue'
import EditPatient from './components/EditPatient.vue'
import DoctorAvailability from './components/DoctorAvailability.vue'
import UpdateTreatment from './components/UpdateTreatment.vue'
import PatientHistory from './components/PatientHistory.vue'
import DepartmentView from './components/DepartmentView.vue'
import DoctorProfile from './components/DoctorProfile.vue'
import BookAppointment from './components/BookAppointment.vue'
import EditProfile from './components/EditProfile.vue'

const routes: RouteRecordRaw[] = [
  { path: '/', name: 'Home', component: Home, meta: { guest: true } },
  { path: '/login', name: 'Login', component: Login, meta: { guest: true } },
  { path: '/register', name: 'Register', component: Register, meta: { guest: true } },

  // Admin routes
  { path: '/admin', name: 'AdminDashboard', component: AdminDashboard, meta: { role: 'admin' } },
  { path: '/admin/doctors/add', name: 'AddDoctor', component: AddDoctor, meta: { role: 'admin' } },
  { path: '/admin/doctors/:id/edit', name: 'EditDoctor', component: EditDoctor, meta: { role: 'admin' } },
  { path: '/admin/patients/:id/edit', name: 'EditPatient', component: EditPatient, meta: { role: 'admin' } },

  // Doctor routes
  { path: '/doctor', name: 'DoctorDashboard', component: DoctorDashboard, meta: { role: 'doctor' } },
  { path: '/doctor/availability', name: 'DoctorAvailability', component: DoctorAvailability, meta: { role: 'doctor' } },
  { path: '/doctor/treatment/:appointmentId', name: 'UpdateTreatment', component: UpdateTreatment, meta: { role: 'doctor' } },
  { path: '/doctor/patients/:patientId/history', name: 'DoctorPatientHistory', component: PatientHistory, meta: { role: 'doctor' } },

  // Patient routes
  { path: '/patient', name: 'PatientDashboard', component: PatientDashboard, meta: { role: 'patient' } },
  { path: '/patient/departments/:id', name: 'DepartmentView', component: DepartmentView, meta: { role: 'patient' } },
  { path: '/patient/doctors/:id', name: 'DoctorProfile', component: DoctorProfile, meta: { role: 'patient' } },
  { path: '/patient/book/:doctorId', name: 'BookAppointment', component: BookAppointment, meta: { role: 'patient' } },
  { path: '/patient/history', name: 'PatientHistoryView', component: PatientHistory, meta: { role: 'patient' } },
  { path: '/patient/profile', name: 'EditProfile', component: EditProfile, meta: { role: 'patient' } },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, _from, next) => {
  const user = getUser()

  if (to.meta.guest) {
    if (user) {
      next(`/${user.role}`)
    } else {
      next()
    }
    return
  }

  if (!user) {
    next('/login')
    return
  }

  if (to.meta.role && to.meta.role !== user.role) {
    next(`/${user.role}`)
    return
  }

  next()
})

export default router
