<template>
  <DashboardLayout
    :nav-items="trekkerNavItems"
    :active-tab="currentTab"
    @update:active-tab="currentTab = $event"
    :page-title="currentTitle"
    :page-description="currentDescription"
    role-subtitle="Trekker Hub"
  >
    <!-- Header Actions Slot -->
    <template #header-actions>
      <button class="btn btn-sm btn-outline-secondary" @click="fetchData" :disabled="loadingStats">
        <i class="bi bi-arrow-clockwise me-1"></i> Refresh
      </button>
      <button class="btn btn-sm btn-primary-custom" @click="currentTab = 'explore'">
        <i class="bi bi-compass me-1"></i> Explore Treks
      </button>
    </template>

    <!-- Alerts Slot -->
    <template #alerts>
      <div v-if="actionMessage" class="alert alert-success alert-dismissible fade show small mb-4 py-2" role="alert">
        <i class="bi bi-check-circle-fill me-1"></i> {{ actionMessage }}
        <button type="button" class="btn-close" @click="actionMessage = ''" aria-label="Close"></button>
      </div>
      <div v-if="errorMessage" class="alert alert-danger alert-dismissible fade show small mb-4 py-2" role="alert">
        <i class="bi bi-exclamation-triangle-fill me-1"></i> {{ errorMessage }}
        <button type="button" class="btn-close" @click="errorMessage = ''" aria-label="Close"></button>
      </div>
    </template>

    <!-- TAB 1: DASHBOARD OVERVIEW -->
    <div v-if="currentTab === 'dashboard'">
      <!-- 4 Clean Metric Cards -->
      <div class="row g-3 mb-4">
        <div class="col-6 col-md-3">
          <div class="card metric-card h-100 p-3">
            <div class="metric-label mb-1">Available Treks</div>
            <div class="metric-value">
              <span v-if="loadingCatalog" class="spinner-border spinner-border-sm"></span>
              <span v-else>{{ catalog.length }}</span>
            </div>
            <div class="metric-subtext mt-1">Available to book</div>
          </div>
        </div>

        <div class="col-6 col-md-3">
          <div class="card metric-card h-100 p-3">
            <div class="metric-label mb-1">Total Bookings</div>
            <div class="metric-value">
              <span v-if="loadingStats" class="spinner-border spinner-border-sm"></span>
              <span v-else>{{ stats?.total_bookings ?? bookings.length }}</span>
            </div>
            <div class="metric-subtext mt-1">My total reservations</div>
          </div>
        </div>

        <div class="col-6 col-md-3">
          <div class="card metric-card h-100 p-3">
            <div class="metric-label mb-1">Upcoming Treks</div>
            <div class="metric-value">
              <span v-if="loadingStats" class="spinner-border spinner-border-sm"></span>
              <span v-else>{{ stats?.upcoming_treks ?? 0 }}</span>
            </div>
            <div class="metric-subtext mt-1">Departing soon</div>
          </div>
        </div>

        <div class="col-6 col-md-3">
          <div class="card metric-card h-100 p-3">
            <div class="metric-label mb-1">Completed Treks</div>
            <div class="metric-value">
              <span v-if="loadingStats" class="spinner-border spinner-border-sm"></span>
              <span v-else>{{ stats?.completed_treks ?? 0 }}</span>
            </div>
            <div class="metric-subtext mt-1">Summits completed</div>
          </div>
        </div>
      </div>

      <!-- Next Upcoming Expedition Spotlight -->
      <div v-if="nextUpcomingBooking" class="card content-card secondary-panel p-3 p-md-4 mb-4" style="border-left: 4px solid #123B2D !important;">
        <div class="d-flex flex-column flex-sm-row justify-content-between align-items-sm-center pb-2 mb-3 border-bottom" style="border-color: #E7E5DC !important;">
          <div class="d-flex align-items-center">
            <span class="badge badge-confirmed me-2">UPCOMING TREK</span>
            <span class="small text-muted">Confirmed departure</span>
          </div>
          <small class="text-muted fw-semibold">Booking #TM-{{ nextUpcomingBooking.id }}</small>
        </div>

        <div class="row g-3 align-items-center">
          <div class="col-12 col-md-8">
            <h3 class="h5 fw-bold text-dark mb-1">{{ nextUpcomingBooking.trek_title }}</h3>
            <div class="small text-muted mb-2">
              <i class="bi bi-geo-alt-fill text-danger me-1"></i> {{ nextUpcomingBooking.trek_location }}
            </div>
            <p class="small text-muted mb-0">
              Departure: <strong>{{ formatDate(nextUpcomingBooking.start_date) }}</strong> &mdash; Return: <strong>{{ formatDate(nextUpcomingBooking.end_date) }}</strong>
              &bull; Reserved for <strong>{{ nextUpcomingBooking.num_trekkers }} Person{{ nextUpcomingBooking.num_trekkers > 1 ? 's' : '' }}</strong>
            </p>
          </div>
          <div class="col-12 col-md-4 text-md-end">
            <button class="btn btn-sm btn-primary-custom" @click="openBookingDetails(nextUpcomingBooking)">
              View Details
            </button>
          </div>
        </div>
      </div>

      <!-- Recent Bookings Table -->
      <div class="card content-card p-3 p-md-4 mb-4">
        <div class="d-flex justify-content-between align-items-center mb-3">
          <h2 class="section-heading mb-0">My Recent Reservations</h2>
          <button class="btn btn-sm btn-link text-decoration-none p-0 text-success fw-semibold small" @click="currentTab = 'my-bookings'">
            View all bookings &rarr;
          </button>
        </div>

        <div v-if="loadingBookings" class="text-center py-4 text-muted small">
          <div class="spinner-border spinner-border-sm text-success me-2"></div> Loading your reservations...
        </div>

        <div v-else-if="bookings.length === 0" class="text-center py-5 text-muted">
          <i class="bi bi-backpack4 fs-2 d-block mb-2 text-muted"></i>
          <h3 class="h6 fw-semibold text-dark mb-1">No bookings recorded</h3>
          <p class="small text-muted mb-3">You haven't reserved any Himalayan trail passes yet.</p>
          <button class="btn btn-sm btn-primary-custom" @click="currentTab = 'explore'">
            Explore Available Treks
          </button>
        </div>

        <div v-else class="table-responsive">
          <table class="table table-hover align-middle mb-0 clean-table">
            <thead>
              <tr>
                <th>Booking ID</th>
                <th>Expedition</th>
                <th>Departure Window</th>
                <th>Seats</th>
                <th>Total Paid</th>
                <th>Status</th>
                <th class="text-end">Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="b in bookings.slice(0, 5)" :key="b.id">
                <td class="fw-semibold">#TM-{{ b.id }}</td>
                <td>
                  <div class="fw-medium text-dark">{{ b.trek_title }}</div>
                  <small class="text-muted">{{ b.trek_location }}</small>
                </td>
                <td class="small">
                  <div>{{ formatDate(b.start_date) }}</div>
                  <small class="text-muted">to {{ formatDate(b.end_date) }}</small>
                </td>
                <td>
                  <span class="badge bg-light text-dark border">
                    {{ b.num_trekkers }} Person{{ b.num_trekkers > 1 ? 's' : '' }}
                  </span>
                </td>
                <td class="fw-semibold text-dark">₹{{ b.total_price?.toLocaleString('en-IN') }}</td>
                <td>
                  <span class="badge" :class="getStatusBadgeClass(b.status)">
                    {{ b.status?.toUpperCase() }}
                  </span>
                </td>
                <td class="text-end">
                  <div class="btn-group btn-group-sm">
                    <button class="btn btn-outline-secondary" @click="openBookingDetails(b)" title="View Details">
                      Details
                    </button>
                    <button
                      v-if="b.status === 'confirmed'"
                      class="btn btn-outline-danger"
                      :disabled="cancellingId === b.id"
                      @click="handleCancel(b.id)"
                      title="Cancel Booking"
                    >
                      <span v-if="cancellingId === b.id" class="spinner-border spinner-border-sm"></span>
                      <span v-else>Cancel</span>
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- TAB 2: EXPLORE TREKS (DISCOVER & BOOK) -->
    <div v-else-if="currentTab === 'explore'">
      <div class="card content-card p-3 p-md-4 mb-4">
        <!-- Hero Search & Filter Section -->
        <div class="d-flex flex-column flex-md-row justify-content-between align-items-md-center gap-3 mb-4">
          <div>
            <h2 class="section-heading mb-1">Available Treks</h2>
            <p class="text-muted small mb-0">Search and filter open treks by difficulty, duration, or location.</p>
          </div>
          <div class="d-flex gap-2 align-items-center">
            <div class="input-group input-group-sm" style="min-width: 260px;">
              <span class="input-group-text bg-white border-end-0"><i class="bi bi-search text-muted"></i></span>
              <input
                v-model="catalogSearch"
                type="text"
                class="form-control border-start-0"
                placeholder="Search by trek name or location..."
              />
            </div>
          </div>
        </div>

        <!-- Filter Controls -->
        <div class="row g-2 mb-4 align-items-center bg-light p-3 rounded-2 border">
          <div class="col-12 col-md-5 d-flex align-items-center flex-wrap gap-1">
            <span class="small fw-semibold text-dark me-2">Difficulty:</span>
            <button
              v-for="d in ['All', 'Easy', 'Moderate', 'Hard']"
              :key="d"
              class="btn btn-sm py-1 px-2"
              :class="selectedDiff === d ? 'btn-primary-custom' : 'btn-outline-secondary'"
              @click="selectedDiff = d"
            >
              {{ d }}
            </button>
          </div>

          <div class="col-12 col-md-4 d-flex align-items-center flex-wrap gap-1">
            <span class="small fw-semibold text-dark me-2">Duration:</span>
            <button
              v-for="dur in ['All', '1-4 Days', '5+ Days']"
              :key="dur"
              class="btn btn-sm py-1 px-2"
              :class="selectedDuration === dur ? 'btn-primary-custom' : 'btn-outline-secondary'"
              @click="selectedDuration = dur"
            >
              {{ dur }}
            </button>
          </div>

          <div class="col-12 col-md-3 text-md-end">
            <span class="small text-muted">{{ filteredCatalog.length }} trails available</span>
          </div>
        </div>

        <!-- Catalog Grid -->
        <div v-if="loadingCatalog" class="text-center py-5 text-muted small">
          <div class="spinner-border spinner-border-sm text-success me-2"></div> Loading live trails catalog...
        </div>

        <div v-else-if="filteredCatalog.length === 0" class="text-center py-5 text-muted small">
          No expeditions match your search criteria.
        </div>

        <div v-else class="row g-3">
          <div v-for="t in filteredCatalog" :key="t.id" class="col-12 col-md-6 col-lg-4">
            <div class="card content-card h-100 p-3 d-flex flex-column">
              <div class="d-flex justify-content-between align-items-start mb-2">
                <span class="badge" :class="getDiffBadge(t.difficulty)">{{ t.difficulty }}</span>
                <span class="small text-muted"><i class="bi bi-clock me-1"></i>{{ t.duration_days }} Days</span>
              </div>
              <h4 class="h6 fw-bold text-dark mb-1">{{ t.title }}</h4>
              <div class="small text-muted mb-2">
                <i class="bi bi-geo-alt-fill text-danger me-1"></i>{{ t.location }}
              </div>
              <p class="small text-muted mb-3 flex-grow-1" style="line-height: 1.4;">
                {{ t.description }}
              </p>
              <div class="d-flex justify-content-between align-items-center pt-2 border-top mt-auto">
                <div>
                  <small class="text-muted d-block" style="font-size: 0.72rem;">Starting from</small>
                  <span class="fw-bold text-dark">₹{{ t.price?.toLocaleString('en-IN') }}</span>
                </div>
                <div class="d-flex gap-1">
                  <button class="btn btn-sm btn-outline-secondary py-1 px-2" @click="openTrekDetailsModal(t)">
                    Details
                  </button>
                  <button class="btn btn-sm btn-primary-custom py-1 px-3" @click="openBookingModal(t)">
                    Book Slot
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- TAB 3: MY BOOKINGS -->
    <div v-else-if="currentTab === 'my-bookings'">
      <div class="card content-card p-3 p-md-4">
        <div class="d-flex flex-column flex-md-row justify-content-between align-items-md-center gap-3 mb-3">
          <div>
            <h2 class="section-heading mb-0">My Bookings</h2>
            <p class="text-muted small mb-0">View booked treks, track booking status, and export booking history as CSV.</p>
          </div>
          <div class="d-flex gap-2">
            <button
              class="btn btn-sm btn-outline-secondary"
              @click="exportBookingsCSV"
              :disabled="exportingCSV || bookings.length === 0"
            >
              <span v-if="exportingCSV" class="spinner-border spinner-border-sm me-1"></span>
              <i v-else class="bi bi-file-earmark-arrow-down me-1"></i>
              Export CSV
            </button>
          </div>
        </div>

        <!-- Filter Pills -->
        <div class="d-flex flex-wrap gap-2 mb-3">
          <button
            v-for="f in ['All', 'Confirmed', 'Completed', 'Cancelled']"
            :key="f"
            class="btn btn-sm py-1 px-3"
            :class="bookingFilter === f ? 'btn-primary-custom' : 'btn-outline-secondary'"
            @click="bookingFilter = f"
          >
            {{ f }}
          </button>
        </div>

        <div v-if="filteredBookings.length === 0" class="text-center py-5 text-muted small">
          <i class="bi bi-calendar-x fs-2 d-block mb-2 text-muted"></i>
          No bookings found in this category.
        </div>

        <div v-else class="table-responsive">
          <table class="table table-hover align-middle mb-0 clean-table">
            <thead>
              <tr>
                <th>Booking ID</th>
                <th>Trek Name</th>
                <th>Departure Dates</th>
                <th>Seats</th>
                <th>Total Price</th>
                <th>Status</th>
                <th class="text-end">Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="b in filteredBookings" :key="b.id">
                <td class="fw-semibold">#TM-{{ b.id }}</td>
                <td>
                  <div class="fw-medium text-dark">{{ b.trek_title }}</div>
                  <small class="text-muted">{{ b.trek_location }}</small>
                </td>
                <td class="small">
                  <div>{{ formatDate(b.start_date) }}</div>
                  <small class="text-muted">to {{ formatDate(b.end_date) }}</small>
                </td>
                <td><span class="badge bg-light text-dark border">{{ b.num_trekkers }}</span></td>
                <td class="fw-semibold text-dark">₹{{ b.total_price?.toLocaleString('en-IN') }}</td>
                <td>
                  <span class="badge" :class="getStatusBadgeClass(b.status)">
                    {{ b.status?.toUpperCase() }}
                  </span>
                </td>
                <td class="text-end">
                  <div class="btn-group btn-group-sm">
                    <button class="btn btn-outline-secondary" @click="openBookingDetails(b)">
                      Details
                    </button>
                    <button
                      v-if="b.status === 'confirmed'"
                      class="btn btn-outline-danger"
                      :disabled="cancellingId === b.id"
                      @click="handleCancel(b.id)"
                    >
                      <span v-if="cancellingId === b.id" class="spinner-border spinner-border-sm"></span>
                      <span v-else>Cancel</span>
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- TAB 4: TREKKING HISTORY -->
    <div v-else-if="currentTab === 'history'">
      <div class="card content-card p-3 p-md-4">
        <div class="d-flex flex-column flex-md-row justify-content-between align-items-md-center gap-3 mb-3">
          <div>
            <h2 class="section-heading mb-0">Trekking History</h2>
            <p class="text-muted small mb-0">Historical records of all your past and completed trek bookings.</p>
          </div>
          <button
            class="btn btn-sm btn-outline-secondary"
            @click="exportBookingsCSV"
            :disabled="exportingCSV || bookings.length === 0"
          >
            <i class="bi bi-file-earmark-arrow-down me-1"></i> Export History CSV
          </button>
        </div>

        <div v-if="bookings.length === 0" class="text-center py-5 text-muted small">
          <i class="bi bi-clock-history fs-2 d-block mb-2 text-muted"></i>
          No past trek bookings recorded yet.
        </div>

        <div v-else class="table-responsive">
          <table class="table table-hover align-middle mb-0 clean-table">
            <thead>
              <tr>
                <th>Booking ID</th>
                <th>Trek Name</th>
                <th>Location</th>
                <th>Dates</th>
                <th>Trekkers</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="b in bookings" :key="b.id">
                <td class="fw-semibold">#TM-{{ b.id }}</td>
                <td class="fw-medium text-dark">{{ b.trek_title }}</td>
                <td class="small text-muted">{{ b.trek_location }}</td>
                <td class="small">{{ formatDate(b.start_date) }} &mdash; {{ formatDate(b.end_date) }}</td>
                <td>{{ b.num_trekkers }} Person{{ b.num_trekkers > 1 ? 's' : '' }}</td>
                <td>
                  <span class="badge" :class="getStatusBadgeClass(b.status)">
                    {{ b.status?.toUpperCase() }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- TAB 5: NOTIFICATIONS -->
    <div v-else-if="currentTab === 'notifications'">
      <div class="card content-card p-3 p-md-4">
        <h2 class="section-heading mb-1">Trekker Alerts &amp; Notifications</h2>
        <p class="text-muted small mb-3">Live updates regarding departure reminders, confirmations, and packing guidelines.</p>

        <div v-if="notifications.length === 0" class="text-center py-4 text-muted small">
          No notifications recorded.
        </div>

        <div v-else class="list-group list-group-flush border rounded-2">
          <div v-for="notif in notifications" :key="notif.id" class="list-group-item p-3">
            <div class="d-flex justify-content-between align-items-center mb-1">
              <div class="d-flex align-items-center gap-2">
                <i :class="notif.icon + ' text-success fs-5'"></i>
                <h6 class="mb-0 fw-semibold text-dark">{{ notif.title }}</h6>
              </div>
              <span class="badge bg-light text-dark border">{{ notif.badge }}</span>
            </div>
            <p class="text-muted small mb-1 mt-2">{{ notif.message }}</p>
            <small class="text-muted">{{ formatDate(notif.timestamp) }}</small>
          </div>
        </div>
      </div>
    </div>

    <!-- TAB 6: PROFILE -->
    <div v-else-if="currentTab === 'profile'">
      <div class="row g-4">
        <div class="col-12 col-lg-7">
          <div class="card content-card p-4">
            <h2 class="section-heading mb-3">Personal Information</h2>
            <form @submit.prevent="updateProfile">
              <div class="mb-3">
                <label class="form-label small fw-semibold">Full Name</label>
                <input v-model="profileForm.full_name" type="text" class="form-control form-control-sm" required />
              </div>
              <div class="mb-3">
                <label class="form-label small fw-semibold">Phone Number</label>
                <input v-model="profileForm.phone" type="tel" class="form-control form-control-sm" placeholder="+91 98765 43210" />
              </div>
              <div class="mb-3">
                <label class="form-label small fw-semibold">Email Address</label>
                <input v-model="profileForm.email" type="email" class="form-control form-control-sm bg-light" readonly disabled />
              </div>
              <button type="submit" class="btn btn-sm btn-primary-custom" :disabled="savingProfile">
                <span v-if="savingProfile" class="spinner-border spinner-border-sm me-1"></span>
                Save Contact Details
              </button>
            </form>
          </div>

          <!-- Change Password Form -->
          <div class="card content-card p-4 mt-4">
            <h2 class="section-heading mb-3">Change Account Password</h2>
            <form @submit.prevent="changePassword">
              <div class="mb-3">
                <label class="form-label small fw-semibold">Current Password</label>
                <input v-model="passwordForm.old_password" type="password" class="form-control form-control-sm" required />
              </div>
              <div class="mb-3">
                <label class="form-label small fw-semibold">New Password (min 6 characters)</label>
                <input v-model="passwordForm.new_password" type="password" minlength="6" class="form-control form-control-sm" required />
              </div>
              <button type="submit" class="btn btn-sm btn-outline-secondary" :disabled="changingPassword">
                <span v-if="changingPassword" class="spinner-border spinner-border-sm me-1"></span>
                Update Password
              </button>
            </form>
          </div>
        </div>

        <div class="col-12 col-lg-5">
          <div class="card content-card p-4">
            <h2 class="section-heading mb-3">Account Details</h2>
            <div class="p-3 bg-light rounded-2 border mb-3 small">
              <div class="mb-1"><strong>User ID:</strong> #{{ user?.id }}</div>
              <div class="mb-1"><strong>Username:</strong> @{{ user?.username }}</div>
              <div class="mb-1"><strong>Role:</strong> {{ user?.role?.toUpperCase() }}</div>
              <div><strong>Account Status:</strong> <span class="badge badge-confirmed">ACTIVE</span></div>
            </div>
            <div class="d-grid mt-4">
              <button type="button" class="btn btn-sm btn-outline-danger" @click="handleLogout">
                <i class="bi bi-box-arrow-right me-1"></i> Sign Out
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- ==================== MODALS ==================== -->
    <!-- 1. TREK DETAILS MODAL -->
    <div v-if="showTrekDetailsModal" class="modal fade show d-block" style="background: rgba(0,0,0,0.5);" tabindex="-1">
      <div class="modal-dialog modal-dialog-centered modal-lg">
        <div class="modal-content border-0 shadow-sm" style="border-radius: 8px;">
          <div class="modal-header border-bottom">
            <div>
              <h5 class="modal-title fw-semibold text-dark mb-0">{{ selectedTrekDetails?.title }}</h5>
              <small class="text-muted">{{ selectedTrekDetails?.location }} &middot; {{ selectedTrekDetails?.difficulty }}</small>
            </div>
            <button type="button" class="btn-close" @click="showTrekDetailsModal = false"></button>
          </div>
          <div class="modal-body p-3 p-md-4" v-if="selectedTrekDetails">
            <div class="row g-3 mb-3">
              <div class="col-md-6">
                <div class="p-3 bg-light rounded-2 border h-100 small">
                  <div class="fw-semibold text-dark mb-2">Trek Information</div>
                  <div class="mb-1"><strong>Duration:</strong> {{ selectedTrekDetails.duration_days }} Days</div>
                  <div class="mb-1"><strong>Price:</strong> ₹{{ selectedTrekDetails.price?.toLocaleString('en-IN') }} per person</div>
                  <div class="mb-1"><strong>Difficulty:</strong> <span class="badge ms-1" :class="getDiffBadge(selectedTrekDetails.difficulty)">{{ selectedTrekDetails.difficulty }}</span></div>
                  <div><strong>Location:</strong> {{ selectedTrekDetails.location }}</div>
                </div>
              </div>
              <div class="col-md-6">
                <div class="p-3 bg-light rounded-2 border h-100 small">
                  <div class="fw-semibold text-dark mb-2">Instructions &amp; Requirements</div>
                  <div class="text-muted">{{ selectedTrekDetails.instructions || 'Carry photo ID, personal water bottle, and appropriate trekking shoes.' }}</div>
                </div>
              </div>
            </div>

            <div class="mb-3 small">
              <div class="fw-semibold text-dark mb-1">Description</div>
              <p class="text-muted mb-0 bg-light p-3 rounded-2 border">{{ selectedTrekDetails.description }}</p>
            </div>

            <!-- Departure Batches List -->
            <div class="card p-3 bg-light border rounded-2">
              <h6 class="fw-semibold text-dark mb-2">Available Departure Batches</h6>
              <div v-if="!selectedTrekDetails.slots || selectedTrekDetails.slots.length === 0" class="text-muted small">
                No open departure batches currently scheduled for this route.
              </div>
              <div v-else class="list-group list-group-flush border rounded-2 small">
                <div
                  v-for="s in selectedTrekDetails.slots"
                  :key="s.id"
                  class="list-group-item d-flex justify-content-between align-items-center p-2"
                >
                  <div>
                    <span class="fw-medium text-dark">{{ formatDate(s.start_date) }} to {{ formatDate(s.end_date) }}</span>
                    <span class="text-muted ms-2">({{ s.available_seats }} seats remaining)</span>
                  </div>
                  <button
                    class="btn btn-sm btn-primary-custom py-0 px-2"
                    :disabled="s.available_seats === 0"
                    @click="showTrekDetailsModal = false; openBookingModalWithSlot(selectedTrekDetails, s.id)"
                  >
                    {{ s.available_seats === 0 ? 'Full' : 'Book Batch' }}
                  </button>
                </div>
              </div>
            </div>
          </div>
          <div class="modal-footer border-top">
            <button type="button" class="btn btn-sm btn-outline-secondary" @click="showTrekDetailsModal = false">Close</button>
          </div>
        </div>
      </div>
    </div>

    <!-- 2. BOOKING MODAL -->
    <div v-if="showBookingModal" class="modal fade show d-block" style="background: rgba(0,0,0,0.5);" tabindex="-1">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content border-0 shadow-sm" style="border-radius: 8px;">
          <div class="modal-header border-bottom">
            <h5 class="modal-title fw-semibold text-dark">
              Book Trek: {{ activeTrek?.title }}
            </h5>
            <button type="button" class="btn-close" @click="showBookingModal = false"></button>
          </div>
          <form @submit.prevent="submitBooking">
            <div class="modal-body">
              <div class="mb-3">
                <label class="form-label small fw-semibold">Choose Departure Batch</label>
                <div v-if="!activeTrek?.slots || activeTrek.slots.length === 0" class="text-danger small">
                  No slots currently available for this trek.
                </div>
                <select v-else v-model="bookingForm.slot_id" class="form-select form-select-sm" required>
                  <option value="" disabled>Select a scheduled departure</option>
                  <option
                    v-for="s in activeTrek.slots"
                    :key="s.id"
                    :value="s.id"
                    :disabled="s.available_seats === 0"
                  >
                    {{ formatDate(s.start_date) }} &mdash; {{ formatDate(s.end_date) }} ({{ s.available_seats }} seats left)
                  </option>
                </select>
              </div>

              <div class="mb-3">
                <label class="form-label small fw-semibold">Number of Trekkers</label>
                <input
                  v-model.number="bookingForm.num_trekkers"
                  type="number"
                  min="1"
                  max="10"
                  class="form-control form-control-sm"
                  required
                />
              </div>

              <div class="mb-3">
                <label class="form-label small fw-semibold">Special Medical / Dietary Requests</label>
                <input
                  v-model="bookingForm.special_requests"
                  type="text"
                  class="form-control form-control-sm"
                  placeholder="None / Vegetarian / High-altitude asthma"
                />
              </div>

              <div class="bg-light p-3 rounded-2 border mt-3">
                <div class="d-flex justify-content-between align-items-center">
                  <span class="small text-muted">Total Payable:</span>
                  <span class="fw-bold text-dark fs-5">
                    ₹{{ ((activeTrek?.price || 0) * (bookingForm.num_trekkers || 1)).toLocaleString('en-IN') }}
                  </span>
                </div>
              </div>
            </div>
            <div class="modal-footer border-top">
              <button type="button" class="btn btn-sm btn-outline-secondary" @click="showBookingModal = false">Cancel</button>
              <button type="submit" class="btn btn-sm btn-primary-custom" :disabled="submittingBooking || !bookingForm.slot_id">
                <span v-if="submittingBooking" class="spinner-border spinner-border-sm me-1"></span>
                Confirm Booking
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>

    <!-- 3. BOOKING DETAILS MODAL -->
    <div v-if="showBookingDetailsModal" class="modal fade show d-block" style="background: rgba(0,0,0,0.5);" tabindex="-1">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content border-0 shadow-sm" style="border-radius: 8px;">
          <div class="modal-header border-bottom">
            <h5 class="modal-title fw-semibold text-dark">Booking Details: #TM-{{ selectedBooking?.id }}</h5>
            <button type="button" class="btn-close" @click="showBookingDetailsModal = false"></button>
          </div>
          <div class="modal-body" v-if="selectedBooking">
            <div class="p-3 bg-light rounded-2 border mb-3 small">
              <div class="mb-1"><strong>Trek Name:</strong> {{ selectedBooking.trek_title }}</div>
              <div class="mb-1"><strong>Location:</strong> {{ selectedBooking.trek_location }}</div>
              <div class="mb-1">
                <strong>Dates:</strong> {{ formatDate(selectedBooking.start_date) }} to {{ formatDate(selectedBooking.end_date) }}
              </div>
              <div class="mb-1"><strong>Trekkers / Seats:</strong> {{ selectedBooking.num_trekkers }} Person(s)</div>
              <div class="mb-1"><strong>Total Amount:</strong> ₹{{ selectedBooking.total_price?.toLocaleString('en-IN') }}</div>
              <div>
                <strong>Booking Status:</strong>
                <span class="badge ms-1" :class="getStatusBadgeClass(selectedBooking.status)">
                  {{ selectedBooking.status?.toUpperCase() }}
                </span>
              </div>
            </div>
            <div v-if="selectedBooking.special_requests" class="small mb-2">
              <strong>Special Requests:</strong>
              <p class="text-muted mb-0">{{ selectedBooking.special_requests }}</p>
            </div>
          </div>
          <div class="modal-footer border-top">
            <button type="button" class="btn btn-sm btn-outline-secondary" @click="showBookingDetailsModal = false">Close</button>
          </div>
        </div>
      </div>
    </div>
  </DashboardLayout>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import DashboardLayout from '../components/DashboardLayout.vue'
import api from '../services/api'
import { useAuth } from '../services/auth'

const router = useRouter()
const { user, logout } = useAuth()
const currentTab = ref('dashboard')

// Trekker navigation items
const trekkerNavItems = [
  { id: 'dashboard', label: 'Dashboard', icon: 'bi-grid-1x2' },
  { id: 'explore', label: 'Explore Treks', icon: 'bi-compass' },
  { id: 'my-bookings', label: 'My Bookings', icon: 'bi-calendar2-check' },
  { id: 'history', label: 'Trek History', icon: 'bi-clock-history' },
  { id: 'notifications', label: 'Notifications', icon: 'bi-bell' },
  { id: 'profile', label: 'Profile', icon: 'bi-person-circle' }
]

const currentTitle = computed(() => {
  switch (currentTab.value) {
    case 'explore': return 'Explore Treks'
    case 'my-bookings': return 'My Bookings'
    case 'history': return 'Trekking History'
    case 'notifications': return 'Trekker Notifications'
    case 'profile': return 'Trekker Profile'
    default: return 'Trekker Dashboard'
  }
})

const currentDescription = computed(() => {
  switch (currentTab.value) {
    case 'explore': return 'Browse available Himalayan trails and reserve departure slots directly.'
    case 'my-bookings': return 'Review your confirmed permits and upcoming departure dates.'
    case 'history': return 'Completed high-altitude expeditions and mountaineering journey.'
    case 'notifications': return 'Timely departure reminders and booking confirmations.'
    case 'profile': return 'Manage your contact details and account security.'
    default: return `Welcome back, ${user.value?.full_name || user.value?.username || 'Explorer'}! Manage your trail passes and itineraries.`
  }
})

// Data state
const stats = ref(null)
const bookings = ref([])
const catalog = ref([])
const notifications = ref([])
const loadingStats = ref(true)
const loadingBookings = ref(true)
const loadingCatalog = ref(false)
const cancellingId = ref(null)
const actionMessage = ref('')
const errorMessage = ref('')

// In-dashboard search & filters
const catalogSearch = ref('')
const selectedDiff = ref('All')
const selectedDuration = ref('All')
const bookingFilter = ref('All')

// Modals
const showBookingModal = ref(false)
const activeTrek = ref(null)
const submittingBooking = ref(false)
const bookingForm = reactive({
  slot_id: '',
  num_trekkers: 1,
  special_requests: ''
})

const showTrekDetailsModal = ref(false)
const selectedTrekDetails = ref(null)

const showBookingDetailsModal = ref(false)
const selectedBooking = ref(null)

// Forms
const savingProfile = ref(false)
const profileForm = reactive({
  full_name: '',
  username: '',
  email: '',
  phone: ''
})

const passwordForm = reactive({
  old_password: '',
  new_password: ''
})
const changingPassword = ref(false)

const nextUpcomingBooking = computed(() => {
  return bookings.value.find(b => b.status === 'confirmed')
})

const activeTreksCount = computed(() => {
  const today = new Date().toISOString().split('T')[0]
  return bookings.value.filter(b => b.status === 'confirmed' && b.start_date <= today && b.end_date >= today).length
})

const filteredCatalog = computed(() => {
  return catalog.value.filter(t => {
    const q = catalogSearch.value.trim().toLowerCase()
    const matchesSearch = !q ||
      t.title.toLowerCase().includes(q) ||
      t.location.toLowerCase().includes(q)
    const matchesDiff = selectedDiff.value === 'All' || t.difficulty === selectedDiff.value

    let matchesDuration = true
    if (selectedDuration.value === '1-4 Days') {
      matchesDuration = t.duration_days <= 4
    } else if (selectedDuration.value === '5+ Days') {
      matchesDuration = t.duration_days >= 5
    }

    return matchesSearch && matchesDiff && matchesDuration
  })
})

const filteredBookings = computed(() => {
  if (bookingFilter.value === 'All') return bookings.value
  return bookings.value.filter(b => b.status?.toLowerCase() === bookingFilter.value.toLowerCase())
})

function getDiffBadge(diff) {
  if (diff === 'Easy') return 'badge-easy'
  if (diff === 'Moderate') return 'badge-moderate'
  return 'badge-challenging'
}

function getStatusBadgeClass(status) {
  if (status === 'confirmed' || status === 'available' || status === 'open') return 'badge-confirmed'
  if (status === 'completed') return 'bg-success text-white border-0'
  return 'badge-cancelled'
}

function formatDate(dateStr) {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  return d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

async function fetchStats() {
  loadingStats.value = true
  try {
    const res = await api.get('/user/stats')
    if (res.data?.success) {
      stats.value = res.data.data
    }
  } catch (err) {
    // handled
  } finally {
    loadingStats.value = false
  }
}

async function fetchBookings() {
  loadingBookings.value = true
  try {
    const res = await api.get('/user/bookings')
    if (res.data?.success) {
      bookings.value = res.data.data
    }
  } catch (err) {
    errorMessage.value = 'Failed to load bookings history.'
  } finally {
    loadingBookings.value = false
  }
}

async function fetchCatalog() {
  loadingCatalog.value = true
  try {
    const res = await api.get('/treks')
    if (res.data?.success) {
      catalog.value = res.data.data
    }
  } catch (err) {
    // handled
  } finally {
    loadingCatalog.value = false
  }
}

async function fetchNotifications() {
  try {
    const res = await api.get('/user/notifications')
    if (res.data?.success) {
      notifications.value = res.data.data
    }
  } catch (err) {
    // optional
  }
}

function fetchData() {
  fetchStats()
  fetchBookings()
  fetchCatalog()
  fetchNotifications()
}

function openTrekDetailsModal(trek) {
  selectedTrekDetails.value = trek
  showTrekDetailsModal.value = true
}

function openBookingModal(trek) {
  activeTrek.value = trek
  const openSlot = trek.slots && trek.slots.find(s => s.available_seats > 0)
  bookingForm.slot_id = openSlot ? openSlot.id : (trek.slots?.[0]?.id || '')
  bookingForm.num_trekkers = 1
  bookingForm.special_requests = ''
  showBookingModal.value = true
}

function openBookingModalWithSlot(trek, slotId) {
  activeTrek.value = trek
  bookingForm.slot_id = slotId
  bookingForm.num_trekkers = 1
  bookingForm.special_requests = ''
  showBookingModal.value = true
}

function openBookingDetails(booking) {
  selectedBooking.value = booking
  showBookingDetailsModal.value = true
}

async function submitBooking() {
  submittingBooking.value = true
  actionMessage.value = ''
  errorMessage.value = ''
  try {
    const res = await api.post('/bookings', {
      slot_id: bookingForm.slot_id,
      num_trekkers: bookingForm.num_trekkers,
      special_requests: bookingForm.special_requests
    })
    if (res.data?.success) {
      actionMessage.value = 'Booking confirmed successfully! Your trail pass is now active.'
      showBookingModal.value = false
      fetchData()
      currentTab.value = 'my-bookings'
    }
  } catch (err) {
    errorMessage.value = err.response?.data?.message || 'Booking failed.'
  } finally {
    submittingBooking.value = false
  }
}

const exportingCSV = ref(false)

async function exportBookingsCSV() {
  exportingCSV.value = true
  actionMessage.value = 'Initiating background CSV export...'
  errorMessage.value = ''
  try {
    // 1. Trigger asynchronous background export task (202 Accepted)
    const triggerRes = await api.post('/user/bookings/export-csv')
    const jobId = triggerRes.data?.job_id
    if (!jobId) {
      throw new Error('Export task could not be queued.')
    }

    actionMessage.value = 'Background worker generating your CSV...'

    // 2. Poll status until complete
    let attempts = 0
    let completed = false
    while (attempts < 20 && !completed) {
      await new Promise(resolve => setTimeout(resolve, 600))
      attempts++
      const statusRes = await api.get(`/user/bookings/export-csv/status/${jobId}`)
      if (statusRes.data?.status === 'completed') {
        completed = true
      } else if (statusRes.data?.status === 'failed') {
        throw new Error(statusRes.data?.error || 'CSV generation failed in background worker.')
      }
    }

    if (!completed) {
      throw new Error('Background export timed out. Please try again.')
    }

    // 3. Download ready CSV file
    actionMessage.value = 'Export ready! Downloading file...'
    const downloadRes = await api.get(`/user/bookings/export-csv/download/${jobId}`, {
      responseType: 'blob'
    })
    const url = window.URL.createObjectURL(new Blob([downloadRes.data], { type: 'text/csv' }))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `trekmate_bookings_${user.value?.username || 'user'}.csv`)
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
    actionMessage.value = 'Booking history CSV generated in background and downloaded successfully.'
  } catch (err) {
    errorMessage.value = err.response?.data?.message || err.message || 'Failed to export booking history to CSV.'
  } finally {
    exportingCSV.value = false
  }
}

async function handleCancel(bookingId) {
  if (!confirm('Are you sure you want to cancel this booking? This will release your reserved seats.')) {
    return
  }
  cancellingId.value = bookingId
  actionMessage.value = ''
  errorMessage.value = ''
  try {
    const res = await api.post(`/bookings/${bookingId}/cancel`)
    if (res.data?.success) {
      actionMessage.value = res.data.message || 'Booking cancelled successfully.'
      fetchData()
    }
  } catch (err) {
    errorMessage.value = err.response?.data?.message || 'Cancellation failed.'
  } finally {
    cancellingId.value = null
  }
}

async function updateProfile() {
  savingProfile.value = true
  actionMessage.value = ''
  errorMessage.value = ''
  try {
    const res = await api.put('/auth/profile', {
      full_name: profileForm.full_name,
      phone: profileForm.phone
    })
    if (res.data?.success) {
      actionMessage.value = 'Profile updated successfully!'
      if (res.data.user) {
        user.value = res.data.user
        localStorage.setItem('trekmate_user', JSON.stringify(res.data.user))
      }
    }
  } catch (err) {
    errorMessage.value = err.response?.data?.message || 'Failed to update profile.'
  } finally {
    savingProfile.value = false
  }
}

async function changePassword() {
  changingPassword.value = true
  actionMessage.value = ''
  errorMessage.value = ''
  try {
    const res = await api.put('/auth/profile', {
      old_password: passwordForm.old_password,
      new_password: passwordForm.new_password
    })
    if (res.data?.success) {
      actionMessage.value = 'Password updated successfully!'
      passwordForm.old_password = ''
      passwordForm.new_password = ''
    }
  } catch (err) {
    errorMessage.value = err.response?.data?.message || 'Failed to change password.'
  } finally {
    changingPassword.value = false
  }
}

async function handleLogout() {
  await logout()
  router.push('/login')
}

onMounted(() => {
  fetchData()
  if (user.value) {
    profileForm.full_name = user.value.full_name || ''
    profileForm.username = user.value.username || ''
    profileForm.email = user.value.email || ''
    profileForm.phone = user.value.phone || ''
  }
})
</script>

<style scoped>
/* Strictly No Animations */
*,
*::before,
*::after {
  animation: none !important;
  transition: none !important;
}

/* Metric Cards - Warm White (#FFFEFA) with Subtle Border (#E7E5DC) */
.metric-card {
  background-color: #FFFEFA;
  border: 1px solid #E7E5DC;
  border-radius: 8px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.02);
}

.metric-label {
  font-size: 0.74rem;
  font-weight: 600;
  color: #747A72;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.metric-value {
  font-size: 1.75rem;
  font-weight: 700;
  color: #123B2D;
  line-height: 1.1;
}

.metric-subtext {
  font-size: 0.74rem;
  color: #747A72;
}

/* Content Cards */
.content-card {
  background-color: #FFFEFA;
  border: 1px solid #E7E5DC;
  border-radius: 8px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.02);
}

.secondary-panel {
  background-color: #F0EFE8 !important;
  border: 1px solid #E7E5DC !important;
}

.section-heading {
  font-size: 1.12rem;
  font-weight: 600;
  color: #123B2D;
  letter-spacing: -0.01em;
}

/* Clean Bootstrap Tables - Header (#F0EFE8) vs Rows (#FFFEFA) */
.clean-table {
  font-size: 0.88rem;
  color: #24352D;
}

.clean-table thead th {
  background-color: #F0EFE8;
  color: #24352D;
  font-size: 0.74rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  border-bottom: 1px solid #E7E5DC;
  padding: 0.75rem 0.9rem;
}

.clean-table tbody tr {
  background-color: #FFFEFA;
}

.clean-table tbody tr:hover {
  background-color: #F5F4EF;
}

.clean-table tbody td {
  padding: 0.85rem 0.9rem;
  border-bottom: 1px solid #E7E5DC;
  color: #24352D;
}

.badge-easy {
  background-color: #EBF8EC;
  color: #166534;
  border: 1px solid #BBF7D0;
}

.badge-moderate {
  background-color: #FEF8E7;
  color: #854D0E;
  border: 1px solid #FDE68A;
}

.badge-challenging {
  background-color: #FEF2F2;
  color: #991B1B;
  border: 1px solid #FECACA;
}

.badge-confirmed {
  background-color: #EDF7F1;
  color: #123B2D;
  border: 1px solid #C4E2CF;
  font-weight: 600;
  font-size: 0.72rem;
  text-transform: uppercase;
  border-radius: 20px;
  padding: 0.25rem 0.65rem;
}

.badge-cancelled {
  background-color: #F5F4EF;
  color: #747A72;
  border: 1px solid #E7E5DC;
  font-weight: 500;
  font-size: 0.72rem;
  text-transform: uppercase;
  border-radius: 20px;
  padding: 0.25rem 0.65rem;
}

.btn-primary-custom {
  background-color: #123B2D;
  color: #FFFFFF;
  border: 1px solid #123B2D;
  border-radius: 6px;
  font-weight: 500;
  padding: 0.38rem 0.85rem;
}

.btn-primary-custom:hover {
  background-color: #0D2B22;
  border-color: #0D2B22;
  color: #B7E36A;
}

.btn-outline-secondary {
  background-color: #FFFEFA;
  color: #24352D;
  border-color: #E7E5DC;
}

.btn-outline-secondary:hover {
  background-color: #F0EFE8;
  color: #123B2D;
  border-color: #D5D3C8;
}

.modal-content {
  background-color: #FFFEFA;
  border: 1px solid #E7E5DC;
}

.modal-header,
.modal-footer {
  border-color: #E7E5DC;
}
</style>