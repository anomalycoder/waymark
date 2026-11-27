<template>
  <div class="dashboard-wrapper min-vh-100 d-flex flex-column">
    <!-- TOP HEADER / NAVBAR (Fixed height 60px, strictly one horizontal row, never wrapping) -->
    <header class="dashboard-top-navbar sticky-top">
      <div class="container-fluid px-3 px-md-4 px-xl-5">
        <div class="d-flex align-items-center justify-content-between header-row">
          <!-- Left: Brand Logo & Role Badge -->
          <div
            class="d-flex align-items-center brand-section flex-shrink-0"
            @click="handleNavClick(navItems[0]?.id || 'dashboard')"
            role="button"
            tabindex="0"
            title="Dashboard Overview"
          >
            <svg
              class="brand-icon me-2 flex-shrink-0"
              width="24"
              height="24"
              viewBox="0 0 24 24"
              fill="none"
              stroke="#123B2D"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
              aria-hidden="true"
            >
              <path d="M12 2L4 9.5 12 22l8-12.5L12 2z" />
              <path d="M12 6.5L16 11l-4 4.5-4-4.5 4-4.5z" fill="#123B2D" stroke="none" />
            </svg>
            <span class="brand-title">WAYMARK</span>
            <span class="role-badge ms-2 d-none d-sm-inline-block">{{ roleBadgeText }}</span>
          </div>

          <!-- Center: Navigation Tabs (Strictly ONE horizontal line, never wrapping on desktop) -->
          <nav class="d-none d-lg-flex align-items-center justify-content-center flex-nowrap nav-center-section" aria-label="Dashboard horizontal navigation">
            <div class="d-flex align-items-center gap-1 flex-nowrap">
              <button
                v-for="item in navItems"
                :key="item.id"
                type="button"
                class="header-nav-tab"
                :class="{ 'active': activeTab === item.id }"
                @click="handleNavClick(item.id)"
              >
                <i :class="['bi', item.icon, 'tab-icon']"></i>
                <span class="tab-label">{{ item.label }}</span>
                <span v-if="item.badge !== undefined" class="tab-badge">
                  {{ item.badge }}
                </span>
              </button>
            </div>
          </nav>

          <!-- Right: Sign Out Action & Mobile Toggle -->
          <div class="d-flex align-items-center gap-2 flex-shrink-0">
            <button
              type="button"
              class="btn btn-sm d-flex align-items-center gap-1.5 sign-out-header-btn"
              @click="handleLogout"
              title="Sign Out of Waymark"
            >
              <i class="bi bi-box-arrow-right"></i>
              <span class="d-none d-sm-inline">Sign Out</span>
            </button>

            <!-- Mobile Hamburger Toggle (< 992px) -->
            <button
              class="btn btn-sm border-0 d-lg-none p-1 text-dark"
              type="button"
              @click="mobileMenuOpen = !mobileMenuOpen"
              aria-label="Toggle navigation tabs"
            >
              <i class="bi" :class="mobileMenuOpen ? 'bi-x-lg' : 'bi-list'" style="font-size: 1.4rem;"></i>
            </button>
          </div>
        </div>

        <!-- Mobile Collapse Menu (< 992px) -->
        <div v-if="mobileMenuOpen" class="d-lg-none border-top py-2 mobile-menu-wrapper">
          <div class="d-flex flex-column gap-1">
            <button
              v-for="item in navItems"
              :key="item.id"
              type="button"
              class="mobile-nav-item d-flex align-items-center justify-content-between border-0 bg-transparent w-100 text-start py-2 px-3"
              :class="{ 'active': activeTab === item.id }"
              @click="handleNavClick(item.id)"
            >
              <div class="d-flex align-items-center gap-2">
                <i :class="['bi', item.icon]"></i>
                <span>{{ item.label }}</span>
              </div>
              <span v-if="item.badge !== undefined" class="badge bg-secondary-subtle text-dark">
                {{ item.badge }}
              </span>
            </button>
            <div class="border-top my-1 pt-1">
              <button
                type="button"
                class="mobile-nav-item d-flex align-items-center gap-2 border-0 bg-transparent w-100 text-start py-2 px-3 text-danger"
                @click="handleLogout"
              >
                <i class="bi bi-box-arrow-right"></i>
                <span>Sign Out</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </header>

    <!-- MAIN FULL-WIDTH CONTENT AREA (Warm-White Background: #F5F4EF) -->
    <main class="dashboard-main flex-grow-1">
      <div class="container-fluid px-3 px-md-4 px-xl-5 py-4">
        <!-- Page Title & Header Actions Row -->
        <div class="d-flex flex-column flex-sm-row justify-content-between align-items-sm-center pb-3 mb-4 page-heading-row gap-3">
          <div>
            <h1 class="dashboard-title mb-1">{{ pageTitle }}</h1>
            <p class="dashboard-subtitle mb-0">{{ pageDescription }}</p>
          </div>
          <div class="dashboard-header-actions d-flex align-items-center gap-2">
            <slot name="header-actions"></slot>
          </div>
        </div>

        <!-- Alerts Slot -->
        <slot name="alerts"></slot>

        <!-- Main Body Content Slot -->
        <slot></slot>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '../services/auth'

const props = defineProps({
  navItems: {
    type: Array,
    required: true
  },
  activeTab: {
    type: String,
    default: 'dashboard'
  },
  pageTitle: {
    type: String,
    required: true
  },
  pageDescription: {
    type: String,
    default: ''
  },
  roleSubtitle: {
    type: String,
    default: 'Dashboard'
  }
})

const emit = defineEmits(['update:activeTab'])

const router = useRouter()
const { user, logout } = useAuth()
const mobileMenuOpen = ref(false)

const roleBadgeText = computed(() => {
  if (props.roleSubtitle) {
    const s = props.roleSubtitle.toLowerCase()
    if (s.includes('admin')) return 'Admin'
    if (s.includes('guide') || s.includes('staff')) return 'Staff'
    if (s.includes('trekker')) return 'Trekker'
    return props.roleSubtitle
  }
  return user.value?.role ? user.value.role.charAt(0).toUpperCase() + user.value.role.slice(1) : 'Portal'
})

function handleNavClick(tabId) {
  emit('update:activeTab', tabId)
  mobileMenuOpen.value = false
}

async function handleLogout() {
  await logout()
  router.push('/login')
}
</script>

<style scoped>
/* Strictly No Animations */
*,
*::before,
*::after {
  animation: none !important;
  transition: none !important;
}

/* Master wrapper - Warm-White Background (#F5F4EF) */
.dashboard-wrapper {
  background-color: #F5F4EF;
  color: #24352D;
  min-height: 100vh;
}

/* TOP NAVBAR: Card Background (#FFFEFA) with Border (#E7E5DC) */
.dashboard-top-navbar {
  background-color: #FFFEFA;
  border-bottom: 1px solid #E7E5DC;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.02);
  position: sticky;
  top: 0;
  z-index: 1030;
}

.header-row {
  height: 60px;
}

/* Brand Section */
.brand-section {
  user-select: none;
  cursor: pointer;
}

.brand-title {
  font-size: 1.15rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: #123B2D;
}

.role-badge {
  font-size: 0.7rem;
  font-weight: 600;
  letter-spacing: 0.04em;
  color: #747A72;
  background-color: #F0EFE8;
  border: 1px solid #E7E5DC;
  padding: 0.15rem 0.5rem;
  border-radius: 4px;
}

/* Center Navigation Tabs: Strictly ONE horizontal line, never wrapping */
.nav-center-section {
  flex-grow: 1;
  white-space: nowrap !important;
  flex-wrap: nowrap !important;
}

.header-nav-tab {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  height: 60px;
  padding: 0 0.85rem;
  font-size: 0.875rem; /* 14px */
  font-weight: 500;
  color: #747A72;
  background: transparent;
  border: none;
  border-bottom: 2.5px solid transparent;
  margin-bottom: -1px; /* Align flush with navbar bottom border */
  cursor: pointer;
  white-space: nowrap !important;
}

.header-nav-tab:hover {
  color: #123B2D;
  border-bottom-color: #C2C8C3;
  background-color: #F9F8F5;
}

/* Active tab: Forest Green text & solid bottom border indicator */
.header-nav-tab.active {
  color: #123B2D;
  font-weight: 600;
  border-bottom-color: #123B2D;
  background-color: transparent;
}

.tab-icon {
  font-size: 0.95rem;
  opacity: 0.85;
}

.header-nav-tab.active .tab-icon {
  opacity: 1;
  color: #123B2D;
}

.tab-label {
  letter-spacing: -0.01em;
}

.tab-badge {
  background-color: #F0EFE8;
  color: #24352D;
  border: 1px solid #E7E5DC;
  font-size: 0.68rem;
  font-weight: 600;
  border-radius: 9999px;
  padding: 0.1rem 0.45rem;
  margin-left: 0.2rem;
}

.header-nav-tab.active .tab-badge {
  background-color: #123B2D;
  color: #FFFFFF;
  border-color: #123B2D;
}

/* Direct Sign Out Button in Header */
.sign-out-header-btn {
  font-size: 0.825rem;
  padding: 0.35rem 0.8rem;
  color: #24352D;
  background-color: #FFFFFF;
  border: 1px solid #E7E5DC;
  border-radius: 6px;
  font-weight: 500;
  cursor: pointer;
}

.sign-out-header-btn:hover {
  background-color: #FEE2E2;
  color: #DC2626;
  border-color: #FCA5A5;
}

/* Mobile Dropdown Menu */
.mobile-menu-wrapper {
  background-color: #FFFEFA;
  border-top: 1px solid #E7E5DC;
}

.mobile-nav-item {
  font-size: 0.88rem;
  color: #747A72;
  font-weight: 500;
  border-radius: 6px;
}

.mobile-nav-item:hover {
  background-color: #F0EFE8;
  color: #123B2D;
}

.mobile-nav-item.active {
  background-color: #F0EFE8;
  color: #123B2D;
  font-weight: 600;
}

/* Main Content Area: Warm-White Canvas */
.dashboard-main {
  background-color: #F5F4EF;
  min-height: calc(100vh - 60px);
}

.page-heading-row {
  border-bottom: 1px solid #E7E5DC;
}

.dashboard-title {
  font-size: 1.65rem; /* ~26px */
  font-weight: 700;
  color: #123B2D;
  letter-spacing: -0.01em;
}

.dashboard-subtitle {
  font-size: 0.9rem;
  color: #747A72;
}

/* Dashboard Forms & Inputs */
:deep(.form-control),
:deep(.form-select) {
  background-color: #FFFEFA;
  border-color: #E7E5DC;
  color: #24352D;
}

:deep(.form-control:focus),
:deep(.form-select:focus) {
  background-color: #FFFFFF;
  border-color: #123B2D;
  box-shadow: 0 0 0 0.2rem rgba(18, 59, 45, 0.12);
  color: #24352D;
}
</style>