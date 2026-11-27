<template>
  <div class="auth-page-container min-vh-100 d-flex">
    <div class="container-fluid p-0">
      <div class="row g-0 min-vh-100">
        <!-- LEFT COLUMN (50% on Desktop): REGISTRATION & RIGHTS RESERVED -->
        <div class="col-12 col-lg-6 d-flex flex-column justify-content-between p-4 p-md-5 bg-white">
          <!-- Top Row: Back to Home Button & Brand Logo -->
          <div class="d-flex justify-content-between align-items-center mb-3">
            <router-link to="/" class="btn btn-sm btn-outline-secondary back-home-btn">
              <i class="bi bi-arrow-left me-1"></i> Back to Home
            </router-link>

            <router-link to="/" class="d-flex align-items-center text-decoration-none">
              <svg
                class="me-2 flex-shrink-0"
                width="24"
                height="24"
                viewBox="0 0 24 24"
                fill="none"
                stroke="var(--color-leaf-btn, #BDEE32)"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
                aria-hidden="true"
              >
                <path d="M12 2L4 9.5 12 22l8-12.5L12 2z" />
                <path d="M12 6.5L16 11l-4 4.5-4-4.5 4-4.5z" fill="var(--color-leaf-btn, #BDEE32)" stroke="none" />
              </svg>
              <span class="auth-brand-text">WAYMARK</span>
            </router-link>
          </div>

          <!-- Middle: Register Form Box -->
          <div class="auth-form-wrapper my-auto py-2">
            <div class="mb-3">
              <h2 class="fw-bold mb-1 auth-heading">Create Trekker Account</h2>
              <p class="text-muted small mb-0">Join thousands of Himalayan explorers and book guided trail expeditions.</p>
            </div>

            <!-- Error Alert -->
            <div v-if="errorMessage" class="alert alert-danger py-2 small d-flex align-items-center mb-3" role="alert">
              <i class="bi bi-exclamation-triangle-fill me-2 fs-6"></i>
              <div>{{ errorMessage }}</div>
            </div>

            <!-- Registration Form -->
            <form @submit.prevent="handleRegister">
              <div class="mb-2">
                <label for="fullName" class="form-label small fw-semibold mb-1">Full Name</label>
                <input
                  v-model="fullName"
                  type="text"
                  id="fullName"
                  class="form-control form-control-sm"
                  placeholder="Aarav Sharma"
                  required
                />
              </div>

              <div class="mb-2">
                <label for="username" class="form-label small fw-semibold mb-1">Username</label>
                <input
                  v-model="username"
                  type="text"
                  id="username"
                  class="form-control form-control-sm"
                  placeholder="aarav_hikes"
                  required
                />
              </div>

              <div class="mb-2">
                <label for="email" class="form-label small fw-semibold mb-1">Email Address</label>
                <input
                  v-model="email"
                  type="email"
                  id="email"
                  class="form-control form-control-sm"
                  placeholder="aarav@example.com"
                  required
                />
              </div>

              <div class="mb-2">
                <label for="phone" class="form-label small fw-semibold mb-1">Phone Number (Optional)</label>
                <input
                  v-model="phone"
                  type="tel"
                  id="phone"
                  class="form-control form-control-sm"
                  placeholder="+91 98765 43210"
                />
              </div>

              <div class="mb-3">
                <label for="password" class="form-label small fw-semibold mb-1">Password</label>
                <div class="input-group input-group-sm">
                  <input
                    v-model="password"
                    :type="showPassword ? 'text' : 'password'"
                    id="password"
                    class="form-control"
                    placeholder="At least 6 characters"
                    required
                    minlength="6"
                  />
                  <button
                    type="button"
                    class="input-group-text bg-light text-muted"
                    @click="showPassword = !showPassword"
                    aria-label="Toggle password visibility"
                  >
                    <i :class="showPassword ? 'bi bi-eye-slash' : 'bi bi-eye'"></i>
                  </button>
                </div>
              </div>

              <button
                type="submit"
                class="btn w-100 py-2 fw-semibold text-dark auth-submit-btn"
                :disabled="loading"
              >
                <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                <span>{{ loading ? 'Creating Account...' : 'Register as Trekker' }}</span>
                <i v-if="!loading" class="bi bi-arrow-right ms-2"></i>
              </button>
            </form>

            <div class="text-center mt-3">
              <span class="text-muted small">Already have an account? </span>
              <router-link to="/login" class="small fw-semibold text-success text-decoration-none">
                Sign In
              </router-link>
            </div>
          </div>

          <!-- Bottom: Rights Reserved Only -->
          <div class="auth-footer-copyright pt-3 border-top">
            <p class="mb-0 text-muted small text-center text-lg-start">
              &copy; 2026 Waymark Expeditions. All rights reserved.
            </p>
          </div>
        </div>

        <!-- RIGHT COLUMN (50% on Desktop): SHORT PNG OF TREKKER (50% WIDTH) -->
        <div class="col-lg-6 d-none d-lg-flex flex-column justify-content-center align-items-center p-5 auth-showcase-column">
          <div class="auth-showcase-card text-center p-4 p-xl-5">
            <div class="trekker-img-wrapper mb-4">
              <img
                src="/images/trekker-50.png"
                alt="Himalayan trekker on mountain ridge"
                class="trekker-png-50"
              />
            </div>

            <span class="badge bg-success bg-opacity-10 text-success text-uppercase px-3 py-1 mb-2 fw-semibold">
              HIMALAYAN EXPEDITIONS
            </span>
            <h3 class="fw-bold text-dark mb-2">Born from mountain silence.</h3>
            <p class="text-muted small mx-auto mb-4" style="max-width: 420px; line-height: 1.6;">
              Join certified native guides, small intimate expedition groups, and sustainable Leave No Trace backcountry exploration.
            </p>

            <div class="d-flex flex-wrap justify-content-center gap-2">
              <span class="badge bg-light text-dark border px-2 py-1 small">
                <i class="bi bi-compass text-success me-1"></i> Certified Guides
              </span>
              <span class="badge bg-light text-dark border px-2 py-1 small">
                <i class="bi bi-flower1 text-success me-1"></i> Leave No Trace
              </span>
              <span class="badge bg-light text-dark border px-2 py-1 small">
                <i class="bi bi-check2-circle text-success me-1"></i> Instant Confirmation
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '../services/auth'

const router = useRouter()
const { register } = useAuth()

const fullName = ref('')
const username = ref('')
const email = ref('')
const phone = ref('')
const password = ref('')
const showPassword = ref(false)
const loading = ref(false)
const errorMessage = ref('')

async function handleRegister() {
  loading.value = true
  errorMessage.value = ''
  try {
    const res = await register({
      full_name: fullName.value,
      username: username.value,
      email: email.value,
      phone: phone.value,
      password: password.value
    })
    router.push('/dashboard')
  } catch (err) {
    if (err.code === 'ERR_NETWORK') {
      errorMessage.value = 'Backend server is unreachable. Please verify the Flask server is running.'
    } else {
      errorMessage.value = err.response?.data?.message || err.message || 'Registration failed.'
    }
  } finally {
    loading.value = false
  }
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

.auth-page-container {
  width: 100%;
  background-color: #FFFFFF;
}

.auth-brand-text {
  font-family: var(--font-main);
  font-size: 1.15rem;
  font-weight: 700;
  letter-spacing: 0.12em;
  color: #202522;
}

.back-home-btn {
  font-size: 0.82rem;
  border-radius: 4px;
  color: #55635b;
  border-color: #EAE6DF;
}

.back-home-btn:hover {
  background-color: #F7F6F2;
  color: #202522;
  border-color: #D5CEBF;
}

.auth-heading {
  font-family: var(--font-main);
  font-size: 1.85rem;
  color: #202522;
}

.auth-submit-btn {
  background-color: var(--color-leaf-btn, #BDEE32);
  border: 1.5px solid #82CD26;
  border-radius: 4px;
}

.auth-submit-btn:hover {
  background-color: #abde24;
}

/* Right Column: 50% width on desktop with clean warm stone backdrop */
.auth-showcase-column {
  background-color: #F7F6F2;
  border-left: 1px solid #EAE6DF;
}

.auth-showcase-card {
  background-color: #FFFFFF;
  border-radius: 16px;
  border: 1.5px solid #EAE6DF;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.04);
  max-width: 520px;
  width: 100%;
}

.trekker-img-wrapper {
  display: flex;
  justify-content: center;
  align-items: center;
}

.trekker-png-50 {
  width: 50%;
  max-width: 220px;
  height: auto;
  display: block;
  object-fit: contain;
}
</style>
