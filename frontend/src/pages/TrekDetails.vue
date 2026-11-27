<template>
  <div class="container py-5">
    <!-- Breadcrumb Navigation -->
    <nav aria-label="breadcrumb" class="mb-4">
      <ol class="breadcrumb">
        <li class="breadcrumb-item"><router-link to="/">Home</router-link></li>
        <li class="breadcrumb-item"><router-link to="/explore">Explore Treks</router-link></li>
        <li class="breadcrumb-item active" aria-current="page">{{ trek?.title || 'Trek Details' }}</li>
      </ol>
    </nav>

    <!-- Loading State -->
    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-success" role="status"></div>
      <p class="text-muted mt-2 small">Loading expedition details & live slot availability...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="errorMessage" class="alert alert-danger py-4" role="alert">
      <i class="bi bi-exclamation-triangle-fill me-2 fs-5"></i> {{ errorMessage }}
      <div class="mt-3">
        <router-link to="/explore" class="btn btn-sm btn-outline-danger">Back to Treks</router-link>
      </div>
    </div>

    <!-- Real Trek Content -->
    <div v-else-if="trek" class="row g-4">
      <!-- Main Content Column -->
      <div class="col-lg-8">
        <div class="card border-0 shadow-sm overflow-hidden mb-4" style="border-radius: 12px;">
          <!-- Header Banner Image -->
          <div style="height: 320px; overflow: hidden; position: relative; background: #202522;">
            <img
              :src="getImageSrc(trek.image_url, trek.id)"
              :alt="trek.title"
              style="width: 100%; height: 100%; object-fit: cover;"
              @error="handleImageError"
            />
            <span
              class="badge position-absolute top-0 end-0 m-3 px-3 py-2 fs-6 shadow-sm"
              :class="getDifficultyBadgeClass(trek.difficulty)"
            >
              {{ trek.difficulty }} Trail
            </span>
          </div>

          <div class="card-body p-4 p-md-5">
            <h2 class="fw-bold mb-2">{{ trek.title }}</h2>
            <p class="text-muted mb-4">
              <i class="bi bi-geo-alt-fill text-danger me-1"></i> {{ trek.location }}
            </p>

            <div class="row g-3 py-3 mb-4 border-top border-bottom bg-light rounded-3 px-2">
              <div class="col-4 text-center">
                <div class="text-muted small">Duration</div>
                <div class="fw-bold fs-5 text-dark">{{ trek.duration_days }} Days</div>
              </div>
              <div class="col-4 text-center border-start border-end">
                <div class="text-muted small">Max Group Size</div>
                <div class="fw-bold fs-5 text-dark">{{ trek.max_participants }} Trekkers</div>
              </div>
              <div class="col-4 text-center">
                <div class="text-muted small">Base Price</div>
                <div class="fw-bold fs-5 text-success">₹{{ trek.price?.toLocaleString('en-IN') }}</div>
              </div>
            </div>

            <h5 class="fw-bold mb-3"><i class="bi bi-info-circle text-primary me-2"></i>About This Expedition</h5>
            <p class="text-secondary" style="line-height: 1.7; font-size: 1.02rem;">
              {{ trek.description }}
            </p>

            <!-- Available Departure Batches Section -->
            <h5 class="fw-bold mt-5 mb-3">
              <i class="bi bi-calendar3 text-success me-2"></i>Scheduled Departure Batches
            </h5>

            <div v-if="!trek.slots || trek.slots.length === 0" class="alert alert-light border small text-muted">
              No departure slots are currently scheduled for this trek. Please check back soon or contact support.
            </div>

            <div v-else class="list-group">
              <div
                v-for="slot in trek.slots"
                :key="slot.id"
                class="list-group-item list-group-item-action d-flex justify-content-between align-items-center p-3 mb-2 border rounded-3"
                :class="{ 'border-success bg-success-subtle': selectedSlotId === slot.id }"
                @click="selectSlot(slot)"
                style="cursor: pointer;"
              >
                <div>
                  <div class="fw-bold">
                    <i class="bi bi-calendar-check me-2 text-success"></i>
                    {{ formatDate(slot.start_date) }} &mdash; {{ formatDate(slot.end_date) }}
                  </div>
                  <small class="text-muted">
                    Total Capacity: {{ slot.max_capacity }} | Booked: {{ slot.booked_count }}
                  </small>
                </div>

                <div class="text-end">
                  <span
                    class="badge px-3 py-2"
                    :class="slot.status === 'available' ? 'bg-success' : 'bg-secondary'"
                  >
                    {{ slot.status === 'available' ? `${slot.available_seats} Seats Left` : 'Sold Out' }}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Right Column: Interactive Booking Card -->
      <div class="col-lg-4">
        <div class="card border-0 shadow-sm p-4 sticky-top" style="top: 2rem; border-radius: 12px;">
          <h4 class="fw-bold mb-3">Book Your Slot</h4>

          <!-- Success Alert -->
          <div v-if="bookingSuccessMessage" class="alert alert-success py-2 small" role="alert">
            <i class="bi bi-check-circle-fill me-1"></i> {{ bookingSuccessMessage }}
            <div class="mt-2">
              <router-link to="/dashboard" class="btn btn-sm btn-success w-100">
                View in Dashboard
              </router-link>
            </div>
          </div>

          <!-- Error Alert -->
          <div v-if="bookingErrorMessage" class="alert alert-danger py-2 small" role="alert">
            <i class="bi bi-exclamation-triangle-fill me-1"></i> {{ bookingErrorMessage }}
          </div>

          <form @submit.prevent="submitBooking">
            <!-- Selected Batch Info -->
            <div class="mb-3">
              <label class="form-label small fw-semibold text-muted">Departure Date</label>
              <select
                v-model="selectedSlotId"
                class="form-select"
                required
                :disabled="!trek.slots || trek.slots.length === 0"
              >
                <option value="" disabled>Select a departure batch</option>
                <option
                  v-for="s in availableSlots"
                  :key="s.id"
                  :value="s.id"
                >
                  {{ formatDate(s.start_date) }} ({{ s.available_seats }} seats left)
                </option>
              </select>
            </div>

            <!-- Number of Trekkers -->
            <div class="mb-3">
              <label class="form-label small fw-semibold text-muted">Number of Trekkers</label>
              <div class="input-group">
                <button
                  type="button"
                  class="btn btn-outline-secondary"
                  @click="numTrekkers = Math.max(1, numTrekkers - 1)"
                  :disabled="numTrekkers <= 1"
                >
                  -
                </button>
                <input
                  v-model.number="numTrekkers"
                  type="number"
                  class="form-control text-center"
                  min="1"
                  :max="maxAllowedTrekkers"
                  required
                />
                <button
                  type="button"
                  class="btn btn-outline-secondary"
                  @click="numTrekkers = Math.min(maxAllowedTrekkers, numTrekkers + 1)"
                  :disabled="numTrekkers >= maxAllowedTrekkers"
                >
                  +
                </button>
              </div>
              <small class="text-muted d-block mt-1">Maximum allowed for this batch: {{ maxAllowedTrekkers }}</small>
            </div>

            <!-- Special Requests -->
            <div class="mb-3">
              <label class="form-label small fw-semibold text-muted">Special Requests / Dietary Needs</label>
              <textarea
                v-model="specialRequests"
                class="form-control"
                rows="2"
                placeholder="Vegetarian meals, tent sharing preferences, etc."
              ></textarea>
            </div>

            <!-- Price Breakdown -->
            <div class="bg-light p-3 rounded-3 mb-4">
              <div class="d-flex justify-content-between mb-1 small text-muted">
                <span>₹{{ trek.price?.toLocaleString('en-IN') }} &times; {{ numTrekkers }} trekker(s)</span>
                <span>₹{{ calculatedTotal.toLocaleString('en-IN') }}</span>
              </div>
              <div class="d-flex justify-content-between mb-1 small text-muted">
                <span>Environmental & Trail Fee</span>
                <span class="text-success">FREE</span>
              </div>
              <hr class="my-2" />
              <div class="d-flex justify-content-between align-items-center">
                <span class="fw-bold">Total Amount:</span>
                <span class="fs-4 fw-bold text-success">₹{{ calculatedTotal.toLocaleString('en-IN') }}</span>
              </div>
            </div>

            <!-- Action Button -->
            <template v-if="isAuthenticated">
              <button
                type="submit"
                class="btn w-100 py-3 fw-semibold text-dark shadow-sm"
                style="background-color: var(--color-leaf-btn, #BDEE32); border: 1.5px solid #82CD26;"
                :disabled="bookingLoading || !selectedSlotId"
              >
                <span v-if="bookingLoading" class="spinner-border spinner-border-sm me-2"></span>
                <span>{{ bookingLoading ? 'Confirming Booking...' : 'Confirm Expedition Booking' }}</span>
                <i v-if="!bookingLoading" class="bi bi-arrow-right ms-2"></i>
              </button>
            </template>
            <template v-else>
              <router-link
                to="/login"
                class="btn btn-primary w-100 py-3 fw-semibold shadow-sm"
              >
                <i class="bi bi-box-arrow-in-right me-2"></i> Sign In to Book Slot
              </router-link>
            </template>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import api from '../services/api'
import { useAuth } from '../services/auth'

const route = useRoute()
const { isAuthenticated } = useAuth()

const trek = ref(null)
const loading = ref(true)
const errorMessage = ref('')

const selectedSlotId = ref('')
const numTrekkers = ref(1)
const specialRequests = ref('')
const bookingLoading = ref(false)
const bookingSuccessMessage = ref('')
const bookingErrorMessage = ref('')

const catalogImages = [
  '/images/pass.jpg',
  '/images/ridge.jpg',
  '/images/valley.jpg',
  '/images/himalaya.jpg',
  '/images/lakes.jpg',
  '/images/ghats.jpg'
]

function getImageSrc(url, id) {
  if (url && (url.startsWith('/images/') || url.startsWith('http'))) {
    return url
  }
  const index = (id ? id - 1 : 0) % catalogImages.length
  return catalogImages[index]
}

function handleImageError(e) {
  e.target.src = '/images/himalaya.jpg'
}

function getDifficultyBadgeClass(diff) {
  if (diff === 'Easy') return 'bg-success text-white'
  if (diff === 'Moderate') return 'bg-warning text-dark'
  return 'bg-danger text-white'
}

function formatDate(dateStr) {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  return d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

const availableSlots = computed(() => {
  if (!trek.value?.slots) return []
  return trek.value.slots.filter(s => s.status === 'available' && s.available_seats > 0)
})

const currentSelectedSlot = computed(() => {
  return availableSlots.value.find(s => s.id === selectedSlotId.value)
})

const maxAllowedTrekkers = computed(() => {
  return currentSelectedSlot.value?.available_seats || 10
})

const calculatedTotal = computed(() => {
  const price = trek.value?.price || 0
  return price * numTrekkers.value
})

function selectSlot(slot) {
  if (slot.status === 'available' && slot.available_seats > 0) {
    selectedSlotId.value = slot.id
    if (numTrekkers.value > slot.available_seats) {
      numTrekkers.value = 1
    }
  }
}

async function fetchTrekDetails() {
  loading.value = true
  errorMessage.value = ''
  try {
    const res = await api.get(`/treks/${route.params.id}`)
    if (res.data?.success) {
      trek.value = res.data.data
      if (availableSlots.value.length > 0) {
        selectedSlotId.value = availableSlots.value[0].id
      }
    }
  } catch (err) {
    errorMessage.value = err.response?.data?.message || 'Trek details not found.'
  } finally {
    loading.value = false
  }
}

async function submitBooking() {
  if (!selectedSlotId.value) {
    bookingErrorMessage.value = 'Please select a departure batch.'
    return
  }
  bookingLoading.value = true
  bookingSuccessMessage.value = ''
  bookingErrorMessage.value = ''
  try {
    const res = await api.post('/bookings', {
      slot_id: selectedSlotId.value,
      num_trekkers: numTrekkers.value,
      special_requests: specialRequests.value
    })
    if (res.data?.success) {
      bookingSuccessMessage.value = `Expedition successfully booked! Booking ID #${res.data.data.id}`
      await fetchTrekDetails()
    }
  } catch (err) {
    bookingErrorMessage.value = err.response?.data?.message || err.message || 'Failed to complete booking.'
  } finally {
    bookingLoading.value = false
  }
}

onMounted(() => {
  fetchTrekDetails()
})
</script>
