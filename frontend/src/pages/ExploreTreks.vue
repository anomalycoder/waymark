<template>
  <div class="container py-5">
    <div class="d-flex flex-column flex-md-row justify-content-between align-items-md-center mb-4 gap-3">
      <div>
        <h2 class="fw-bold mb-1">
          <i class="bi bi-compass text-success me-2"></i>Explore Himalayan Expeditions
        </h2>
        <p class="text-muted mb-0">Browse certified high-altitude trails, alpine lake crossings, and winter summits.</p>
      </div>

      <!-- Live Search Box -->
      <div class="d-flex align-items-center" style="max-width: 320px; width: 100%;">
        <div class="input-group">
          <span class="input-group-text bg-white border-end-0"><i class="bi bi-search text-muted"></i></span>
          <input
            v-model="searchQuery"
            @input="debounceFetch"
            type="text"
            class="form-control border-start-0"
            placeholder="Search by name or state..."
          />
        </div>
      </div>
    </div>

    <!-- Difficulty Filter Badges -->
    <div class="d-flex flex-wrap gap-2 mb-4 align-items-center">
      <span class="small fw-semibold text-muted me-2"><i class="bi bi-funnel me-1"></i>Difficulty:</span>
      <button
        v-for="d in ['All', 'Easy', 'Moderate', 'Challenging']"
        :key="d"
        class="btn btn-sm"
        :class="selectedDifficulty === d ? 'btn-success' : 'btn-outline-secondary'"
        @click="selectDifficulty(d)"
      >
        {{ d }}
      </button>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-success" role="status">
        <span class="visually-hidden">Loading trails...</span>
      </div>
      <p class="text-muted mt-2 small">Loading mountain expeditions from Waymark catalog...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="errorMessage" class="alert alert-danger py-3" role="alert">
      <i class="bi bi-exclamation-triangle-fill me-2"></i> {{ errorMessage }}
      <button @click="fetchTreks" class="btn btn-sm btn-outline-danger ms-3">Retry</button>
    </div>

    <!-- Empty State -->
    <div v-else-if="treks.length === 0" class="text-center py-5 card border-0 shadow-sm p-5">
      <i class="bi bi-tree fs-1 text-muted mb-2"></i>
      <h5 class="fw-bold">No expeditions match your search</h5>
      <p class="text-muted small">Try adjusting your difficulty filter or search keyword.</p>
      <button @click="resetFilters" class="btn btn-sm btn-outline-success mx-auto">
        Clear All Filters
      </button>
    </div>

    <!-- Real Treks Grid -->
    <div v-else class="row g-4">
      <div class="col-md-6 col-lg-4" v-for="trek in treks" :key="trek.id">
        <div class="card h-100 shadow-sm border" style="border-radius: 10px; overflow: hidden; border-color: var(--color-leaf-border, #82CD26) !important;">
          <!-- Trek Image Thumbnail -->
          <div style="height: 200px; overflow: hidden; position: relative; background-color: #202522;">
            <img
              :src="getImageSrc(trek.image_url, trek.id)"
              :alt="trek.title"
              style="width: 100%; height: 100%; object-fit: cover;"
              @error="handleImageError"
            />
            <span
              class="badge position-absolute top-0 end-0 m-3 px-2 py-1 shadow-sm"
              :class="getDifficultyBadgeClass(trek.difficulty)"
            >
              {{ trek.difficulty }}
            </span>
          </div>

          <div class="card-body d-flex flex-column p-4">
            <h5 class="card-title fw-bold mb-1">{{ trek.title }}</h5>
            <div class="text-muted small mb-2">
              <i class="bi bi-geo-alt-fill text-danger me-1"></i> {{ trek.location }}
            </div>
            <p class="card-text text-secondary small flex-grow-1" style="line-height: 1.5;">
              {{ trek.description }}
            </p>

            <div class="d-flex justify-content-between align-items-center py-2 mb-3 border-top border-bottom small text-muted">
              <span><i class="bi bi-clock me-1"></i> {{ trek.duration_days }} Days</span>
              <span><i class="bi bi-people me-1"></i> Max {{ trek.max_participants }}</span>
              <span>
                <i class="bi bi-calendar-event me-1"></i>
                {{ trek.slots ? trek.slots.length : 0 }} Batches
              </span>
            </div>

            <div class="d-flex justify-content-between align-items-center pt-1">
              <div>
                <span class="text-muted small">Starting from</span>
                <div class="fs-5 fw-bold text-success">₹{{ trek.price.toLocaleString('en-IN') }}</div>
              </div>
              <router-link
                :to="`/treks/${trek.id}`"
                class="btn btn-sm fw-semibold text-dark px-3 py-2 shadow-sm"
                style="background-color: var(--color-leaf-btn, #BDEE32); border: 1.5px solid #82CD26;"
              >
                View Batches <i class="bi bi-arrow-right ms-1"></i>
              </router-link>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../services/api'

const treks = ref([])
const loading = ref(true)
const errorMessage = ref('')
const searchQuery = ref('')
const selectedDifficulty = ref('All')

let debounceTimer = null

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

function selectDifficulty(d) {
  selectedDifficulty.value = d
  fetchTreks()
}

function debounceFetch() {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(() => {
    fetchTreks()
  }, 300)
}

function resetFilters() {
  searchQuery.value = ''
  selectedDifficulty.value = 'All'
  fetchTreks()
}

async function fetchTreks() {
  loading.value = true
  errorMessage.value = ''
  try {
    const params = {}
    if (searchQuery.value.trim()) {
      params.search = searchQuery.value.trim()
    }
    if (selectedDifficulty.value !== 'All') {
      params.difficulty = selectedDifficulty.value
    }
    const res = await api.get('/treks', { params })
    if (res.data?.success) {
      treks.value = res.data.data
    }
  } catch (err) {
    errorMessage.value = err.response?.data?.message || err.message || 'Failed to load treks.'
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchTreks()
})
</script>
