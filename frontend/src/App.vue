<template>
  <div id="app">
    <Navbar v-if="state.user" />
    <router-view />
  </div>
</template>

<script>
import Navbar from './components/Navbar.vue'
import { getState } from './store.js'

export default {
  name: 'App',
  components: { Navbar },
  setup() {
    const state = getState()
    return { state }
  }
}
</script>
