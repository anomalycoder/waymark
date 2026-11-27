<template>
  <div class="d-flex flex-column min-vh-100">
    <!-- Public Navbar: Only rendered for landing & catalog pages (not on dashboards or login) -->
    <Navbar v-if="showPublicLayout" />
    <main class="flex-grow-1">
      <router-view />
    </main>
    <!-- Public Footer: Only rendered for landing & catalog pages (not on dashboards or login) -->
    <Footer v-if="showPublicLayout" />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import Navbar from './components/Navbar.vue'
import Footer from './components/Footer.vue'

const route = useRoute()

// Hide public navbar and footer on all authenticated dashboards and auth pages
const showPublicLayout = computed(() => {
  const p = route.path
  const isAuth = p === '/login' || p === '/register' || p === '/signup'
  const isDashboard = p === '/admin' || p === '/staff' || p === '/dashboard'
  return !isAuth && !isDashboard
})
</script>

<style>
/* Global consistent rules */
</style>
