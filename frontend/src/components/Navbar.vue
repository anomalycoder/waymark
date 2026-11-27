<template>
  <header class="navbar-wrapper" :class="{ 'navbar-home': isHome, 'navbar-solid': !isHome }">
    <nav class="navbar navbar-expand-lg py-3 py-lg-4">
      <div class="container-fluid px-4 px-md-5">
        <!-- Brand / Logo -->
        <router-link to="/" class="navbar-brand d-flex align-items-center text-white text-decoration-none">
          <!-- Waymark Trail Marker Emblem -->
          <svg
            class="me-2 flex-shrink-0"
            width="26"
            height="26"
            viewBox="0 0 24 24"
            fill="none"
            stroke="var(--color-sun-leaf, #BDEE32)"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
            aria-hidden="true"
          >
            <path d="M12 2L4 9.5 12 22l8-12.5L12 2z" />
            <path d="M12 6.5L16 11l-4 4.5-4-4.5 4-4.5z" fill="var(--color-sun-leaf, #BDEE32)" stroke="none" />
          </svg>
          <span class="brand-text">WAYMARK</span>
        </router-link>

        <!-- Mobile Toggler -->
        <button
          class="navbar-toggler border-0 p-1 shadow-none"
          type="button"
          data-bs-toggle="collapse"
          data-bs-target="#waymarkNav"
          aria-controls="waymarkNav"
          aria-expanded="false"
          aria-label="Toggle navigation"
        >
          <span class="navbar-toggler-icon"></span>
        </button>

        <!-- Navigation Links -->
        <div class="collapse navbar-collapse" id="waymarkNav">
          <ul class="navbar-nav mx-auto mb-2 mb-lg-0 align-items-lg-center nav-links-container">
            <li class="nav-item">
              <router-link to="/explore" class="nav-link nav-link-ref">Explore</router-link>
            </li>
            <li class="nav-item" v-if="isHome">
              <a href="#destinations" class="nav-link nav-link-ref">Treks</a>
            </li>
            <li class="nav-item" v-if="isHome">
              <a href="#about" class="nav-link nav-link-ref">About</a>
            </li>
            <li class="nav-item" v-if="isHome">
              <a href="#reviews" class="nav-link nav-link-ref">Reviews</a>
            </li>

            <!-- Role-based dynamic navigation links -->
            <li class="nav-item" v-if="isAuthenticated && isTrekker">
              <router-link to="/dashboard" class="nav-link nav-link-ref">
                <i class="bi bi-compass me-1"></i> My Bookings
              </router-link>
            </li>
            <li class="nav-item" v-if="isAuthenticated && isStaff">
              <router-link to="/staff" class="nav-link nav-link-ref">
                <i class="bi bi-geo me-1"></i> Staff Portal
              </router-link>
            </li>
            <li class="nav-item" v-if="isAuthenticated && isAdmin">
              <router-link to="/admin" class="nav-link nav-link-ref">
                <i class="bi bi-shield-lock me-1"></i> Admin Console
              </router-link>
            </li>
          </ul>

          <!-- Right Action: User Menu or Sign In -->
          <div class="d-flex align-items-center mt-3 mt-lg-0 gap-3">
            <template v-if="isAuthenticated">
              <div class="position-relative public-user-dropdown-wrapper">
                <button
                  type="button"
                  class="nav-avatar-btn"
                  @click="dropdownOpen = !dropdownOpen"
                  :aria-expanded="dropdownOpen"
                  title="Account Menu"
                >
                  {{ userInitials }}
                </button>

                <!-- Profile Dropdown Menu -->
                <div v-if="dropdownOpen" class="nav-avatar-dropdown-menu">
                  <div class="nav-dropdown-header p-2 mb-1 rounded" style="background-color: #F0EFE8;">
                    <div class="fw-semibold text-dark text-truncate small">{{ user?.full_name || user?.username }}</div>
                    <div class="text-muted smaller text-truncate" style="font-size: 0.75rem;">{{ user?.email }}</div>
                    <span class="badge mt-1" :class="roleBadgeClass" style="font-size: 0.65rem;">{{ user?.role?.toUpperCase() }}</span>
                  </div>
                  <div class="d-flex flex-column gap-1 p-1">
                    <router-link
                      :to="dashboardRoute"
                      class="dropdown-item py-1.5 px-2 rounded small text-dark d-flex align-items-center gap-2"
                      @click="dropdownOpen = false"
                    >
                      <i class="bi bi-speedometer2 text-success"></i> Dashboard
                    </router-link>
                    <hr class="my-1 border-secondary-subtle" />
                    <button
                      type="button"
                      class="dropdown-item py-1.5 px-2 rounded small text-danger d-flex align-items-center gap-2 border-0 bg-transparent text-start w-100"
                      @click="handleLogout"
                    >
                      <i class="bi bi-box-arrow-right"></i> Sign Out
                    </button>
                  </div>
                </div>
              </div>
            </template>
            <template v-else>
              <router-link to="/login" class="nav-signin-outline">
                <span>Sign In</span>
                <i class="bi bi-arrow-right ms-2 nav-signin-arrow"></i>
              </router-link>
            </template>
          </div>
        </div>
      </div>
    </nav>
  </header>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuth } from '../services/auth'

const route = useRoute()
const router = useRouter()
const isHome = computed(() => route.path === '/')
const dropdownOpen = ref(false)

const { user, isAuthenticated, isAdmin, isStaff, isTrekker, logout } = useAuth()

const userInitials = computed(() => {
  if (user.value?.full_name) {
    const parts = user.value.full_name.trim().split(' ')
    if (parts.length >= 2) {
      return (parts[0][0] + parts[1][0]).toUpperCase()
    }
    return user.value.full_name.slice(0, 2).toUpperCase()
  }
  if (user.value?.username) {
    return user.value.username.slice(0, 2).toUpperCase()
  }
  return 'TM'
})

const dashboardRoute = computed(() => {
  if (isAdmin.value) return '/admin'
  if (isStaff.value) return '/staff'
  return '/dashboard'
})

const roleBadgeClass = computed(() => {
  if (isAdmin.value) return 'bg-danger text-white'
  if (isStaff.value) return 'bg-info text-dark'
  return 'bg-success text-white'
})

function closePublicDropdownOnClickOutside(e) {
  if (!e.target.closest('.public-user-dropdown-wrapper')) {
    dropdownOpen.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', closePublicDropdownOnClickOutside)
})

onUnmounted(() => {
  document.removeEventListener('click', closePublicDropdownOnClickOutside)
})

async function handleLogout() {
  dropdownOpen.value = false
  await logout()
  router.push('/login')
}
</script>

<style scoped>
.navbar-wrapper {
  width: 100%;
  transition: background-color 0.3s ease;
}

/* On Home: Transparent navbar over the hero */
.navbar-home {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  background: transparent;
}

/* On Other Pages: Dark background for readability */
.navbar-solid {
  background-color: var(--color-ink);
  border-bottom: 1px solid var(--color-stone);
}

.brand-text {
  font-size: 1.34rem;
  font-weight: 700;
  letter-spacing: 0.14em;
  color: var(--color-paper);
}

/* Gap between links and title-case font styling */
.nav-links-container {
  display: flex;
  gap: 3.25rem;
}

.nav-link-ref {
  font-family: var(--font-main);
  font-size: 0.92rem;
  font-weight: 500;
  letter-spacing: 0.02em;
  text-transform: none;
  color: rgba(247, 246, 242, 0.75) !important;
  padding: 0.4rem 0 !important;
  transition: color 0.2s ease;
}

.nav-link-ref:hover,
.nav-link-ref.router-link-active {
  color: var(--color-sun-leaf) !important;
}

/* Sign In with Round Alpine Grass Border, Stone White Text, and Arrow */
.nav-signin-outline {
  font-family: var(--font-main);
  font-size: 0.88rem;
  font-weight: 500;
  letter-spacing: 0.02em;
  text-transform: none;
  color: var(--color-stone) !important;
  background-color: transparent !important;
  border: 1.5px solid var(--color-leaf-btn) !important;
  border-radius: 9999px;
  padding: 0.48rem 1.45rem;
  text-decoration: none;
  transition: all 0.25s ease;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.nav-signin-arrow {
  color: var(--color-leaf-btn);
  font-size: 0.95rem;
  transition: transform 0.2s ease, color 0.2s ease;
}

.nav-signin-outline:hover {
  background-color: var(--color-leaf-btn) !important;
  color: #121e06 !important;
  border-color: var(--color-leaf-btn) !important;
  transform: translateY(-1px);
  box-shadow: 0 4px 14px rgba(189, 238, 50, 0.35);
}

.nav-signin-outline:hover .nav-signin-arrow {
  color: #121e06 !important;
  transform: translateX(2px);
}

.nav-signout-btn {
  font-size: 0.8rem;
  color: rgba(255, 255, 255, 0.7);
  border: 1px solid rgba(255, 255, 255, 0.25);
  border-radius: 20px;
  padding: 0.25rem 0.85rem;
  transition: all 0.2s ease;
}

.nav-signout-btn:hover {
  color: #fff;
  border-color: #ff6b6b;
  background-color: rgba(255, 107, 107, 0.15);
}

/* Public Nav Round Avatar Button & Dropdown */
.nav-avatar-btn {
  width: 38px;
  height: 38px;
  border-radius: 50%;
  background-color: var(--color-leaf-btn);
  color: #121e06;
  border: 2px solid rgba(255, 255, 255, 0.4);
  font-weight: 700;
  font-size: 0.84rem;
  letter-spacing: 0.02em;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  padding: 0;
}

.nav-avatar-btn:hover {
  border-color: var(--color-leaf-btn);
  box-shadow: 0 0 10px rgba(189, 238, 50, 0.4);
}

.nav-avatar-dropdown-menu {
  position: absolute;
  top: calc(100% + 10px);
  right: 0;
  width: 220px;
  background-color: #FFFFFF;
  border: 1px solid #E5E7EB;
  border-radius: 8px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
  z-index: 1050;
  padding: 0.4rem;
}

@media (max-width: 991.98px) {
  .nav-links-container {
    flex-direction: column;
    gap: 1.25rem;
    align-items: flex-start;
  }

  .navbar-collapse {
    background-color: rgba(32, 37, 34, 0.98);
    backdrop-filter: blur(12px);
    border: 1px solid var(--color-stone);
    border-radius: 8px;
    padding: 1.5rem;
    margin-top: 0.75rem;
  }
}
</style>
