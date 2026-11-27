<template>
  <DashboardLayout
    :nav-items="adminNavItems"
    :active-tab="currentTab"
    @update:active-tab="currentTab = $event"
    :page-title="currentTitle"
    :page-description="currentDescription"
    role-subtitle="Admin Console"
  >
    <!-- Header Actions Slot -->
    <template #header-actions>
      <button class="btn btn-sm btn-outline-secondary" @click="fetchAdminData" :disabled="loadingStats">
        <i class="bi bi-arrow-clockwise me-1"></i> Refresh
      </button>
    </template>

    <!-- Alerts Slot -->
    <template #alerts>
      <div v-if="actionSuccess" class="alert alert-success alert-dismissible fade show small mb-4 py-2" role="alert">
        <i class="bi bi-check-circle-fill me-1"></i> {{ actionSuccess }}
        <button type="button" class="btn-close" @click="actionSuccess = ''" aria-label="Close"></button>
      </div>
      <div v-if="actionError" class="alert alert-danger alert-dismissible fade show small mb-4 py-2" role="alert">
        <i class="bi bi-exclamation-triangle-fill me-1"></i> {{ actionError }}
        <button type="button" class="btn-close" @click="actionError = ''" aria-label="Close"></button>
      </div>
    </template>

    <!-- TAB 1: OVERVIEW DASHBOARD -->
    <div v-if="currentTab === 'dashboard'">
      <!-- Six Clean Metric Cards -->
      <div class="row g-3 mb-4">
        <div class="col-6 col-md-4 col-lg-2">
          <div class="card metric-card h-100 p-3">
            <div class="metric-label mb-1">Total Treks</div>
            <div class="metric-value">
              <span v-if="loadingStats" class="spinner-border spinner-border-sm"></span>
              <span v-else>{{ stats?.total_treks ?? 0 }}</span>
            </div>
            <div class="metric-subtext mt-1">In catalog</div>
          </div>
        </div>

        <div class="col-6 col-md-4 col-lg-2">
          <div class="card metric-card h-100 p-3">
            <div class="metric-label mb-1">Total Users</div>
            <div class="metric-value">
              <span v-if="loadingStats" class="spinner-border spinner-border-sm"></span>
              <span v-else>{{ stats?.total_trekkers ?? 0 }}</span>
            </div>
            <div class="metric-subtext mt-1">Trekkers</div>
          </div>
        </div>

        <div class="col-6 col-md-4 col-lg-2">
          <div class="card metric-card h-100 p-3">
            <div class="metric-label mb-1">Total Staff</div>
            <div class="metric-value">
              <span v-if="loadingStats" class="spinner-border spinner-border-sm"></span>
              <span v-else>{{ stats?.total_staff ?? 0 }}</span>
            </div>
            <div class="metric-subtext mt-1">Guides</div>
          </div>
        </div>

        <div class="col-6 col-md-4 col-lg-2">
          <div class="card metric-card h-100 p-3">
            <div class="metric-label mb-1">Total Bookings</div>
            <div class="metric-value">
              <span v-if="loadingStats" class="spinner-border spinner-border-sm"></span>
              <span v-else>{{ stats?.total_bookings ?? 0 }}</span>
            </div>
            <div class="metric-subtext mt-1">{{ stats?.confirmed_bookings ?? 0 }} confirmed</div>
          </div>
        </div>

        <div class="col-6 col-md-4 col-lg-2">
          <div class="card metric-card h-100 p-3">
            <div class="metric-label mb-1">Upcoming Treks</div>
            <div class="metric-value">
              <span v-if="loadingStats" class="spinner-border spinner-border-sm"></span>
              <span v-else>{{ stats?.upcoming_slots ?? 0 }}</span>
            </div>
            <div class="metric-subtext mt-1">Batches</div>
          </div>
        </div>

        <div class="col-6 col-md-4 col-lg-2">
          <div class="card metric-card h-100 p-3">
            <div class="metric-label mb-1">Active Treks</div>
            <div class="metric-value">
              <span v-if="loadingStats" class="spinner-border spinner-border-sm"></span>
              <span v-else>{{ stats?.active_treks ?? 0 }}</span>
            </div>
            <div class="metric-subtext mt-1">Active routes</div>
          </div>
        </div>
      </div>

      <!-- Main Dashboard Grid -->
      <div class="row g-4">
        <!-- Left Column: Popular Treks, Recent Bookings, Upcoming Batches -->
        <div class="col-12 col-lg-8">
          <!-- Popular Treks Table -->
          <div class="card content-card mb-4 p-3 p-md-4">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <h2 class="section-heading mb-0">Popular Treks</h2>
              <span class="small text-muted">Most booked mountain expeditions</span>
            </div>

            <div v-if="loadingStats" class="text-center py-4 text-muted small">
              <div class="spinner-border spinner-border-sm text-success me-2"></div> Loading popular treks...
            </div>

            <div v-else-if="!stats?.popular_treks || stats.popular_treks.length === 0" class="text-center py-4 text-muted small">
              No popularity metrics yet.
            </div>

            <div v-else class="table-responsive">
              <table class="table table-hover align-middle mb-0 clean-table">
                <thead>
                  <tr>
                    <th>Trek Destination</th>
                    <th>Location</th>
                    <th>Grade</th>
                    <th class="text-center">Bookings</th>
                    <th class="text-center">Trekkers</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="pt in stats.popular_treks" :key="pt.id">
                    <td class="fw-semibold text-dark">{{ pt.title }}</td>
                    <td class="small text-muted">{{ pt.location }}</td>
                    <td>
                      <span class="badge" :class="getDiffBadge(pt.difficulty)">{{ pt.difficulty }}</span>
                    </td>
                    <td class="text-center small">{{ pt.bookings_count }}</td>
                    <td class="text-center fw-semibold text-dark">{{ pt.participants_count }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- Recent Bookings Table -->
          <div class="card content-card mb-4 p-3 p-md-4">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <h2 class="section-heading mb-0">Recent Bookings</h2>
              <button class="btn btn-sm btn-link text-decoration-none p-0 text-success fw-semibold small" @click="currentTab = 'bookings'">
                View all &rarr;
              </button>
            </div>

            <div v-if="loadingStats" class="text-center py-4 text-muted small">
              <div class="spinner-border spinner-border-sm text-success me-2"></div> Loading bookings...
            </div>

            <div v-else-if="!stats?.recent_bookings || stats.recent_bookings.length === 0" class="text-center py-4 text-muted small">
              No bookings recorded yet.
            </div>

            <div v-else class="table-responsive">
              <table class="table table-hover align-middle mb-0 clean-table">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Trekker</th>
                    <th>Expedition</th>
                    <th>Seats</th>
                    <th>Amount</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="b in stats.recent_bookings" :key="b.id">
                    <td class="fw-semibold">#TM-{{ b.id }}</td>
                    <td>
                      <div class="fw-medium text-dark">{{ b.user_name || 'Trekker' }}</div>
                      <small class="text-muted">{{ b.user_email }}</small>
                    </td>
                    <td class="small">{{ b.trek_title }}</td>
                    <td><span class="badge bg-light text-dark border">{{ b.num_trekkers }}</span></td>
                    <td class="fw-semibold text-dark">₹{{ b.total_price?.toLocaleString('en-IN') }}</td>
                    <td>
                      <span class="badge" :class="b.status === 'confirmed' ? 'badge-confirmed' : 'badge-cancelled'">
                        {{ b.status }}
                      </span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- Upcoming Departure Batches -->
          <div class="card content-card p-3 p-md-4">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <h2 class="section-heading mb-0">Upcoming Departure Batches</h2>
              <button class="btn btn-sm btn-link text-decoration-none p-0 text-success fw-semibold small" @click="currentTab = 'treks'">
                Manage inventory &rarr;
              </button>
            </div>

            <div v-if="loadingTreks" class="text-center py-4 text-muted small">
              <div class="spinner-border spinner-border-sm text-success me-2"></div> Loading batches...
            </div>

            <div v-else-if="treksWithSlots.length === 0" class="text-center py-4 text-muted small">
              No upcoming batches scheduled.
            </div>

            <div v-else class="table-responsive">
              <table class="table table-hover align-middle mb-0 clean-table">
                <thead>
                  <tr>
                    <th>Trek Title</th>
                    <th>Dates</th>
                    <th>Location</th>
                    <th>Capacity</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="slot in upcomingSlotList.slice(0, 5)" :key="slot.id">
                    <td class="fw-medium text-dark">{{ slot.trek_title }}</td>
                    <td class="small">{{ formatDate(slot.start_date) }} &mdash; {{ formatDate(slot.end_date) }}</td>
                    <td class="small text-muted">{{ slot.trek_location }}</td>
                    <td>
                      <span class="small">{{ slot.booked_count }} / {{ slot.max_capacity }} booked</span>
                    </td>
                    <td>
                      <span class="badge" :class="slot.status === 'available' ? 'badge-confirmed' : 'badge-cancelled'">
                        {{ slot.status }}
                      </span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>

        <!-- Right Column: Quick Actions & System Info -->
        <div class="col-12 col-lg-4">
          <!-- Quick Management Shortcuts -->
          <div class="card content-card mb-4 p-3 p-md-4">
            <h2 class="section-heading mb-3">Quick Actions</h2>
            <div class="d-flex flex-column gap-2">
              <button class="btn btn-sm btn-outline-secondary text-start d-flex justify-content-between align-items-center" @click="currentTab = 'treks'">
                <span><i class="bi bi-compass me-2 text-success"></i> Manage Treks</span>
                <i class="bi bi-chevron-right small text-muted"></i>
              </button>
              <button class="btn btn-sm btn-outline-secondary text-start d-flex justify-content-between align-items-center" @click="currentTab = 'staff'">
                <span><i class="bi bi-person-badge me-2 text-success"></i> Manage Staff</span>
                <i class="bi bi-chevron-right small text-muted"></i>
              </button>
              <button class="btn btn-sm btn-outline-secondary text-start d-flex justify-content-between align-items-center" @click="currentTab = 'bookings'">
                <span><i class="bi bi-calendar2-check me-2 text-success"></i> View All Bookings</span>
                <i class="bi bi-chevron-right small text-muted"></i>
              </button>
              <button class="btn btn-sm btn-outline-secondary text-start d-flex justify-content-between align-items-center" @click="currentTab = 'reports'">
                <span><i class="bi bi-file-earmark-bar-graph me-2 text-success"></i> Monthly Reports &amp; Jobs</span>
                <i class="bi bi-chevron-right small text-muted"></i>
              </button>
            </div>
          </div>

          <!-- System Info -->
          <div class="card content-card p-3 p-md-4">
            <h2 class="section-heading mb-3">System Information</h2>
            <ul class="list-unstyled mb-0 d-flex flex-column gap-2 small">
              <li class="d-flex justify-content-between py-1 border-bottom" style="border-color: #E7E5DC !important;">
                <span class="text-muted">Database</span>
                <span class="badge bg-light text-dark border">SQLite</span>
              </li>
              <li class="d-flex justify-content-between py-1 border-bottom" style="border-color: #E7E5DC !important;">
                <span class="text-muted">Caching</span>
                <span class="badge bg-light text-dark border">{{ stats?.cache_status ?? 'Redis Active' }}</span>
              </li>
              <li class="d-flex justify-content-between py-1 border-bottom" style="border-color: #E7E5DC !important;">
                <span class="text-muted">Upcoming Batches</span>
                <span class="fw-semibold text-dark">{{ stats?.upcoming_slots ?? 0 }} batches</span>
              </li>
              <li class="d-flex justify-content-between py-1">
                <span class="text-muted">Total Revenue</span>
                <span class="fw-semibold text-dark">₹{{ stats?.total_revenue?.toLocaleString('en-IN') ?? 0 }}</span>
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>

    <!-- TAB 2: TREK INVENTORY -->
    <div v-else-if="currentTab === 'treks'">
      <div class="card content-card p-3 p-md-4">
        <div class="d-flex flex-column flex-sm-row justify-content-between align-items-sm-center mb-3 gap-2">
          <div>
            <h2 class="section-heading mb-0">Mountain Trails Inventory</h2>
            <span class="small text-muted">{{ treks.length }} expeditions in catalog</span>
          </div>
          <div class="d-flex gap-2">
            <button class="btn btn-sm btn-primary-custom" @click="openAddTrekModal">
              <i class="bi bi-plus-lg me-1"></i> Add New Trek
            </button>
          </div>
        </div>

        <div v-if="loadingTreks" class="text-center py-4 text-muted small">
          <div class="spinner-border spinner-border-sm text-success me-2"></div> Loading catalog...
        </div>

        <div v-else class="table-responsive">
          <table class="table table-hover align-middle mb-0 clean-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Trek Title</th>
                <th>Location</th>
                <th>Difficulty</th>
                <th>Duration</th>
                <th>Price</th>
                <th>Status</th>
                <th>Batches</th>
                <th class="text-end">Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="t in treks" :key="t.id">
                <td class="fw-semibold">#{{ t.id }}</td>
                <td class="fw-medium text-dark">{{ t.title }}</td>
                <td class="small text-muted">{{ t.location }}</td>
                <td>
                  <span class="badge" :class="getDiffBadge(t.difficulty)">{{ t.difficulty }}</span>
                </td>
                <td class="small">{{ t.duration_days }} Days</td>
                <td class="fw-semibold text-dark">₹{{ t.price?.toLocaleString('en-IN') }}</td>
                <td>
                  <span class="badge" :class="t.is_active ? 'badge-confirmed' : 'badge-cancelled'">
                    {{ t.is_active ? 'Active' : 'Inactive' }}
                  </span>
                </td>
                <td>
                  <button class="btn btn-sm btn-outline-secondary py-0 px-2 small" @click="manageSlots(t)">
                    {{ t.slots ? t.slots.length : 0 }} Batches <i class="bi bi-chevron-right ms-1"></i>
                  </button>
                </td>
                <td class="text-end">
                  <div class="btn-group btn-group-sm">
                    <button
                      class="btn btn-outline-secondary"
                      @click="handleToggleTrekStatus(t)"
                      :title="t.is_active ? 'Deactivate Trek' : 'Activate Trek'"
                    >
                      <i :class="t.is_active ? 'bi bi-pause-circle' : 'bi bi-play-circle'"></i>
                    </button>
                    <button class="btn btn-outline-secondary" @click="openEditTrekModal(t)" title="Edit Trek">
                      <i class="bi bi-pencil"></i>
                    </button>
                    <button class="btn btn-outline-danger" @click="handleDeleteTrek(t.id)" title="Delete Trek">
                      <i class="bi bi-trash"></i>
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- TAB 3: ALL BOOKINGS -->
    <div v-else-if="currentTab === 'bookings'">
      <div class="card content-card p-3 p-md-4">
        <div class="d-flex flex-column flex-md-row justify-content-between align-items-md-center mb-3 gap-3">
          <div>
            <h2 class="section-heading mb-0">Customer Reservations</h2>
            <span class="small text-muted">{{ filteredBookings.length }} of {{ allBookings.length }} total bookings recorded</span>
          </div>
          <div style="min-width: 250px;">
            <div class="input-group input-group-sm">
              <span class="input-group-text bg-white border-end-0"><i class="bi bi-search text-muted"></i></span>
              <input
                v-model="bookingSearchQuery"
                type="text"
                class="form-control border-start-0"
                placeholder="Search by ID, trekker, or trek..."
              />
            </div>
          </div>
        </div>

        <!-- Booking Status Filter Pills -->
        <div class="d-flex flex-wrap gap-2 mb-3 align-items-center">
          <span class="small text-muted me-2">Status:</span>
          <button
            v-for="st in ['all', 'confirmed', 'cancelled']"
            :key="st"
            class="btn btn-sm py-1 px-3"
            :class="bookingStatusFilter === st ? 'btn-primary-custom' : 'btn-outline-secondary'"
            @click="bookingStatusFilter = st"
          >
            {{ st === 'all' ? 'All Bookings' : (st === 'confirmed' ? 'Confirmed / Booked' : 'Cancelled') }}
          </button>
        </div>

        <div v-if="loadingBookings" class="text-center py-4 text-muted small">
          <div class="spinner-border spinner-border-sm text-success me-2"></div> Loading bookings...
        </div>

        <div v-else-if="filteredBookings.length === 0" class="text-center py-4 text-muted small">
          No bookings match your current filter.
        </div>

        <div v-else class="table-responsive">
          <table class="table table-hover align-middle mb-0 clean-table">
            <thead>
              <tr>
                <th>Booking ID</th>
                <th>Trekker Name</th>
                <th>Expedition</th>
                <th>Dates</th>
                <th>Seats</th>
                <th>Total Paid</th>
                <th>Status</th>
                <th class="text-end">Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="b in filteredBookings" :key="b.id">
                <td class="fw-semibold">#TM-{{ b.id }}</td>
                <td>
                  <div class="fw-medium text-dark">{{ b.user_name || 'Trekker' }}</div>
                  <small class="text-muted">{{ b.user_email }}</small>
                </td>
                <td class="small">{{ b.trek_title }}</td>
                <td class="small">{{ formatDate(b.start_date) }}</td>
                <td><span class="badge bg-light text-dark border">{{ b.num_trekkers }}</span></td>
                <td class="fw-semibold text-dark">₹{{ b.total_price?.toLocaleString('en-IN') }}</td>
                <td>
                  <span class="badge" :class="b.status === 'confirmed' ? 'badge-confirmed' : 'badge-cancelled'">
                    {{ b.status }}
                  </span>
                </td>
                <td class="text-end">
                  <div class="btn-group btn-group-sm">
                    <button
                      class="btn btn-outline-secondary py-1 px-2"
                      @click="openBookingDetails(b)"
                      title="View Booking Details"
                    >
                      Details
                    </button>
                    <button
                      v-if="b.status === 'confirmed'"
                      class="btn btn-outline-danger py-1 px-2"
                      @click="updateBookingStatus(b.id, 'cancelled')"
                    >
                      Cancel
                    </button>
                    <button
                      v-else
                      class="btn btn-outline-success py-1 px-2"
                      @click="updateBookingStatus(b.id, 'confirmed')"
                    >
                      Confirm
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- TAB 4: TREKKERS & USERS -->
    <div v-else-if="currentTab === 'trekkers'">
      <div class="card content-card p-3 p-md-4">
        <div class="d-flex flex-column flex-md-row justify-content-between align-items-md-center mb-3 gap-2">
          <div>
            <h2 class="section-heading mb-0">Registered Platform Trekkers</h2>
            <span class="small text-muted">{{ filteredTrekkers.length }} of {{ trekkersOnly.length }} registered explorers</span>
          </div>
          <div style="min-width: 250px;">
            <div class="input-group input-group-sm">
              <span class="input-group-text bg-white border-end-0"><i class="bi bi-search text-muted"></i></span>
              <input
                v-model="searchUsersQuery"
                type="text"
                class="form-control border-start-0"
                placeholder="Search trekkers by name, email, or ID..."
              />
            </div>
          </div>
        </div>

        <div v-if="filteredTrekkers.length === 0" class="text-center py-5 text-muted small">
          <i class="bi bi-person-x fs-2 d-block mb-2 text-muted"></i>
          No trekkers found matching "{{ searchUsersQuery }}".
        </div>

        <div v-else class="table-responsive">
          <table class="table table-hover align-middle mb-0 clean-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Username</th>
                <th>Email</th>
                <th>Status</th>
                <th>Joined</th>
                <th class="text-end">Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="u in filteredTrekkers" :key="u.id">
                <td class="fw-semibold">#{{ u.id }}</td>
                <td class="fw-medium text-dark">{{ u.full_name }}</td>
                <td class="text-muted small">@{{ u.username }}</td>
                <td class="small">{{ u.email }}</td>
                <td>
                  <span class="badge" :class="u.is_active !== false ? 'badge-confirmed' : 'badge-cancelled'">
                    {{ u.is_active !== false ? 'ACTIVE' : 'DEACTIVATED' }}
                  </span>
                </td>
                <td class="small text-muted">{{ formatDate(u.created_at) }}</td>
                <td class="text-end">
                  <div class="btn-group btn-group-sm">
                    <button
                      class="btn btn-outline-secondary py-1 px-2"
                      @click="openUserProfile(u.id)"
                      title="View Complete Profile & Booking History"
                    >
                      <i class="bi bi-eye me-1"></i> Profile
                    </button>
                    <button
                      class="btn py-1 px-2"
                      :class="u.is_active !== false ? 'btn-outline-danger' : 'btn-outline-success'"
                      @click="toggleUserStatus(u.id)"
                    >
                      {{ u.is_active !== false ? 'Deactivate' : 'Activate' }}
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- TAB 5: STAFF & GUIDES -->
    <div v-else-if="currentTab === 'staff'">
      <div class="card content-card p-3 p-md-4">
        <div class="d-flex flex-column flex-md-row justify-content-between align-items-md-center mb-3 gap-2">
          <div>
            <h2 class="section-heading mb-0">Native Guides &amp; Field Staff</h2>
            <span class="small text-muted">{{ filteredStaff.length }} of {{ staffList.length }} certified guides</span>
          </div>
          <div class="d-flex gap-2 align-items-center">
            <div class="input-group input-group-sm" style="min-width: 200px;">
              <span class="input-group-text bg-white border-end-0"><i class="bi bi-search text-muted"></i></span>
              <input
                v-model="searchStaffQuery"
                type="text"
                class="form-control border-start-0"
                placeholder="Search guides..."
              />
            </div>
            <button class="btn btn-sm btn-primary-custom text-nowrap" @click="showAddStaffModal = true">
              <i class="bi bi-person-plus me-1"></i> Add Staff Guide
            </button>
          </div>
        </div>

        <div v-if="filteredStaff.length === 0" class="text-center py-5 text-muted small">
          <i class="bi bi-person-x fs-2 d-block mb-2 text-muted"></i>
          No guides found matching "{{ searchStaffQuery }}".
        </div>

        <div v-else class="table-responsive">
          <table class="table table-hover align-middle mb-0 clean-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Guide Name</th>
                <th>Username</th>
                <th>Email</th>
                <th>Phone</th>
                <th>Status</th>
                <th class="text-end">Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="s in filteredStaff" :key="s.id">
                <td class="fw-semibold">#{{ s.id }}</td>
                <td class="fw-medium text-dark">{{ s.full_name }}</td>
                <td class="text-muted small">@{{ s.username }}</td>
                <td class="small">{{ s.email }}</td>
                <td class="small">{{ s.phone || 'N/A' }}</td>
                <td>
                  <span class="badge" :class="s.is_active !== false ? 'badge-confirmed' : 'badge-cancelled'">
                    {{ s.is_active !== false ? 'ACTIVE' : 'DEACTIVATED' }}
                  </span>
                </td>
                <td class="text-end">
                  <div class="btn-group btn-group-sm">
                    <button
                      class="btn btn-outline-secondary py-1 px-2"
                      @click="openEditStaffModal(s)"
                      title="Edit Staff Profile"
                    >
                      <i class="bi bi-pencil me-1"></i> Edit
                    </button>
                    <button
                      class="btn py-1 px-2"
                      :class="s.is_active !== false ? 'btn-outline-danger' : 'btn-outline-success'"
                      @click="toggleUserStatus(s.id)"
                    >
                      {{ s.is_active !== false ? 'Deactivate' : 'Activate' }}
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- TAB 6: REPORTS & BACKGROUND AUTOMATION -->
    <div v-else-if="currentTab === 'reports'">
      <div class="row g-4">
        <!-- Top Controls & Action Bar -->
        <div class="col-12">
          <div class="card content-card p-3 p-md-4">
            <div class="d-flex flex-column flex-md-row justify-content-between align-items-md-center gap-3 mb-3">
              <div>
                <h2 class="section-heading mb-1">Platform Reports &amp; Automated Activities</h2>
                <p class="text-muted small mb-0">
                  Inspect scheduled daemon jobs, review real-time SMTP delivery logs, and generate executive activity reports.
                </p>
              </div>
              <div class="d-flex flex-wrap gap-2">
                <button
                  class="btn btn-sm btn-primary-custom text-nowrap"
                  :disabled="triggeringMonthlyReport"
                  @click="handleTriggerMonthlyReport"
                >
                  <span v-if="triggeringMonthlyReport" class="spinner-border spinner-border-sm me-1"></span>
                  <i v-else class="bi bi-envelope-paper me-1"></i> Send Monthly Report Email
                </button>
                <button
                  class="btn btn-sm btn-outline-secondary text-nowrap"
                  :disabled="triggeringDailyReminders"
                  @click="handleTriggerDailyReminders"
                >
                  <span v-if="triggeringDailyReminders" class="spinner-border spinner-border-sm me-1"></span>
                  <i v-else class="bi bi-bell me-1"></i> Dispatch Daily Reminders
                </button>
                <button class="btn btn-sm btn-outline-secondary text-nowrap" @click="fetchSystemLogs">
                  <i class="bi bi-arrow-clockwise me-1"></i> Refresh Logs
                </button>
              </div>
            </div>

            <!-- In-page Live Banner / Trigger Notification -->
            <div v-if="dailyRemindersResult" class="alert alert-info alert-dismissible fade show small py-2 mb-3" role="alert">
              <i class="bi bi-info-circle-fill me-1"></i>
              <strong>Daily Reminders:</strong> {{ dailyRemindersResult.message }}
              <button type="button" class="btn-close" @click="dailyRemindersResult = null"></button>
            </div>

            <!-- Platform Summary In-Page Card -->
            <div class="row g-3 mb-1">
              <div class="col-6 col-md-3">
                <div class="p-3 bg-light rounded-2 border text-center">
                  <div class="text-muted small">Total Treks</div>
                  <div class="fs-4 fw-bold text-dark mt-1">{{ stats?.total_treks ?? 0 }}</div>
                  <small class="text-muted">In catalog</small>
                </div>
              </div>
              <div class="col-6 col-md-3">
                <div class="p-3 bg-light rounded-2 border text-center">
                  <div class="text-muted small">Total Users</div>
                  <div class="fs-4 fw-bold text-dark mt-1">{{ stats?.total_trekkers ?? 0 }}</div>
                  <small class="text-muted">Registered trekkers</small>
                </div>
              </div>
              <div class="col-6 col-md-3">
                <div class="p-3 bg-light rounded-2 border text-center">
                  <div class="text-muted small">Total Bookings</div>
                  <div class="fs-4 fw-bold text-success mt-1">{{ stats?.confirmed_bookings ?? 0 }}</div>
                  <small class="text-muted">Confirmed reservations</small>
                </div>
              </div>
              <div class="col-6 col-md-3">
                <div class="p-3 bg-light rounded-2 border text-center">
                  <div class="text-muted small">Total Revenue</div>
                  <div class="fs-4 fw-bold text-dark mt-1">₹{{ stats?.total_revenue?.toLocaleString('en-IN') ?? 0 }}</div>
                  <small class="text-muted">Booking payments</small>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- In-Page Monthly Activity Report Display (Rendered In-Page, NO POPUPS!) -->
        <div v-if="monthlyReportResult" class="col-12">
          <div class="card content-card p-3 p-md-4" style="border-left: 4px solid #123B2D;">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <div>
                <span class="badge badge-confirmed mb-1">
                  Official Monthly Report Generated &amp; Dispatched
                </span>
                <h3 class="section-heading mb-0">Executive Monthly Activity Summary</h3>
                <small class="text-muted">
                  Recipient: <strong>admin@trekmate.in</strong> &middot; Delivered via Local SMTP Socket
                </small>
              </div>
              <button class="btn btn-sm btn-outline-secondary" @click="monthlyReportResult = null">
                Dismiss Summary
              </button>
            </div>

            <!-- 3 Main Required Information Cards -->
            <div class="row g-3 mb-4">
              <div class="col-12 col-md-4">
                <div class="p-3 rounded-2 border bg-light text-center">
                  <div class="text-muted small text-uppercase fw-semibold">1. Treks Conducted</div>
                  <div class="fs-3 fw-bold text-dark mt-1">{{ monthlyReportResult.treks_conducted }} Trails</div>
                  <small class="text-muted">Active scheduled routes</small>
                </div>
              </div>
              <div class="col-12 col-md-4">
                <div class="p-3 rounded-2 border bg-light text-center">
                  <div class="text-muted small text-uppercase fw-semibold">2. Users Participated</div>
                  <div class="fs-3 fw-bold text-dark mt-1">{{ monthlyReportResult.participants_count }} Trekkers</div>
                  <small class="text-muted">Confirmed participants</small>
                </div>
              </div>
              <div class="col-12 col-md-4">
                <div class="p-3 rounded-2 border bg-light text-center">
                  <div class="text-muted small text-uppercase fw-semibold">3. Popular Destinations</div>
                  <div class="fs-3 fw-bold text-dark mt-1">{{ monthlyReportResult.popular_treks?.length || 0 }} Ranked</div>
                  <small class="text-muted">By booking volume</small>
                </div>
              </div>
            </div>

            <!-- Popular Treks Breakdown Table -->
            <h6 class="fw-semibold text-dark mb-2">Ranked Popular Treks (Conducted in Monthly Cycle)</h6>
            <div class="table-responsive border rounded-2">
              <table class="table table-hover align-middle mb-0 clean-table">
                <thead>
                  <tr>
                    <th>Expedition Name</th>
                    <th>Location</th>
                    <th>Grade</th>
                    <th class="text-center">Bookings</th>
                    <th class="text-center">Participants</th>
                    <th class="text-end">Revenue</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="t in monthlyReportResult.popular_treks" :key="t.id">
                    <td class="fw-medium text-dark">{{ t.title }}</td>
                    <td class="small text-muted">{{ t.location }}</td>
                    <td>
                      <span class="badge" :class="getDiffBadge(t.difficulty)">{{ t.difficulty }}</span>
                    </td>
                    <td class="text-center small">{{ t.bookings }}</td>
                    <td class="text-center fw-semibold small">{{ t.participants }}</td>
                    <td class="text-end fw-semibold text-dark small">₹{{ t.revenue?.toLocaleString('en-IN') }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>

        <!-- Scheduled Background Jobs & Automated Tasks Monitor -->
        <div class="col-12 col-lg-7">
          <div class="card content-card p-3 p-md-4 h-100">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <div>
                <h3 class="section-heading mb-0">Scheduled System Activities &amp; Jobs</h3>
                <small class="text-muted">Automated background daemon jobs (No Celery)</small>
              </div>
              <span class="badge badge-confirmed">4 Active</span>
            </div>

            <div class="table-responsive">
              <table class="table table-hover align-middle mb-0 clean-table">
                <thead>
                  <tr>
                    <th>Job / Service</th>
                    <th>Schedule</th>
                    <th>Target / Purpose</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="job in systemJobs" :key="job.name">
                    <td>
                      <div class="fw-medium text-dark">{{ job.name }}</div>
                      <small class="text-muted">{{ job.type }}</small>
                    </td>
                    <td class="small text-muted">{{ job.schedule }}</td>
                    <td class="small">
                      <div class="text-dark">{{ job.target }}</div>
                      <small class="text-muted">{{ job.purpose }}</small>
                    </td>
                    <td>
                      <span class="badge badge-confirmed">{{ job.status }}</span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>

        <!-- Automated Notification & Email Delivery Logs -->
        <div class="col-12 col-lg-5">
          <div class="card content-card p-3 p-md-4 h-100">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <div>
                <h3 class="section-heading mb-0">Notification Delivery Logs</h3>
                <small class="text-muted">Local SMTP transmissions ({{ totalDeliveredEmails }} total)</small>
              </div>
              <span class="badge bg-light text-dark border">Port 1025</span>
            </div>

            <div v-if="loadingSystemLogs" class="text-center py-4 text-muted small">
              <div class="spinner-border spinner-border-sm text-success me-2"></div> Loading logs...
            </div>
            <div v-else-if="emailLogs.length === 0" class="text-center py-4 text-muted small">
              No recent email transmissions recorded.
            </div>
            <div v-else class="list-group list-group-flush border rounded-2 small" style="max-height: 380px; overflow-y: auto;">
              <div v-for="(log, idx) in emailLogs" :key="idx" class="list-group-item p-2">
                <div class="d-flex justify-content-between align-items-center mb-1">
                  <span class="fw-semibold text-dark text-truncate" style="max-width: 200px;">{{ log.to }}</span>
                  <span class="badge badge-confirmed py-0 px-1">{{ log.status }}</span>
                </div>
                <div class="text-muted text-truncate mb-1">{{ log.subject }}</div>
                <div class="d-flex justify-content-between text-muted" style="font-size: 11px;">
                  <span>From: {{ log.from }}</span>
                  <span>{{ log.time_str }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- ==================== MODALS ==================== -->
    <!-- ADD / EDIT TREK MODAL -->
    <div v-if="showTrekModal" class="modal fade show d-block" style="background: rgba(0,0,0,0.5);" tabindex="-1">
      <div class="modal-dialog modal-dialog-centered modal-lg">
        <div class="modal-content border-0 shadow-sm" style="border-radius: 8px;">
          <div class="modal-header border-bottom">
            <h5 class="modal-title fw-semibold text-dark">
              {{ editingTrekId ? 'Edit Trek Expedition' : 'Create New Trek' }}
            </h5>
            <button type="button" class="btn-close" @click="showTrekModal = false"></button>
          </div>
          <form @submit.prevent="saveTrek">
            <div class="modal-body row g-3">
              <div class="col-md-6">
                <label class="form-label small fw-semibold">Trek Title</label>
                <input v-model="trekForm.title" type="text" class="form-control form-control-sm" required />
              </div>
              <div class="col-md-6">
                <label class="form-label small fw-semibold">Location (State/Region)</label>
                <input v-model="trekForm.location" type="text" class="form-control form-control-sm" required />
              </div>
              <div class="col-md-4">
                <label class="form-label small fw-semibold">Difficulty</label>
                <select v-model="trekForm.difficulty" class="form-select form-select-sm">
                  <option value="Easy">Easy</option>
                  <option value="Moderate">Moderate</option>
                  <option value="Challenging">Challenging</option>
                </select>
              </div>
              <div class="col-md-4">
                <label class="form-label small fw-semibold">Duration (Days)</label>
                <input v-model.number="trekForm.duration_days" type="number" min="1" class="form-control form-control-sm" required />
              </div>
              <div class="col-md-4">
                <label class="form-label small fw-semibold">Price per Trekker (₹)</label>
                <input v-model.number="trekForm.price" type="number" min="0" class="form-control form-control-sm" required />
              </div>
              <div class="col-md-6">
                <label class="form-label small fw-semibold">Max Group Size</label>
                <input v-model.number="trekForm.max_participants" type="number" min="1" class="form-control form-control-sm" required />
              </div>
              <div class="col-md-6">
                <label class="form-label small fw-semibold">Cover Image URL (Optional)</label>
                <input v-model="trekForm.image_url" type="url" class="form-control form-control-sm" placeholder="https://images.unsplash.com/..." />
              </div>
              <div class="col-12">
                <label class="form-label small fw-semibold">Trek Status</label>
                <select v-model="trekForm.is_active" class="form-select form-select-sm">
                  <option :value="true">Active (Published &amp; Bookable)</option>
                  <option :value="false">Pending / Deactivated</option>
                </select>
              </div>
              <div class="col-12">
                <label class="form-label small fw-semibold">Participant Instructions (Gear &amp; Items to Carry)</label>
                <textarea v-model="trekForm.instructions" rows="2" class="form-control form-control-sm" placeholder="e.g. Waterproof high-ankle trekking shoes, 4L hydration, rain poncho, thermal base layers"></textarea>
              </div>
              <div class="col-12">
                <label class="form-label small fw-semibold">Detailed Description</label>
                <textarea v-model="trekForm.description" rows="3" class="form-control form-control-sm" required></textarea>
              </div>

              <!-- Initial Departure Batch & Guide Assignment (When Creating) -->
              <div v-if="!editingTrekId" class="col-12">
                <div class="p-3 bg-light rounded-2 border">
                  <div class="fw-semibold small text-dark mb-2">
                    <i class="bi bi-calendar-plus me-1"></i> Initial Departure Batch &amp; Guide Assignment (Optional)
                  </div>
                  <div class="row g-2">
                    <div class="col-md-3">
                      <label class="form-label small text-muted">Start Date</label>
                      <input v-model="trekForm.start_date" type="date" class="form-control form-control-sm" />
                    </div>
                    <div class="col-md-3">
                      <label class="form-label small text-muted">End Date</label>
                      <input v-model="trekForm.end_date" type="date" class="form-control form-control-sm" />
                    </div>
                    <div class="col-md-3">
                      <label class="form-label small text-muted">Available Slots</label>
                      <input v-model.number="trekForm.available_slots" type="number" min="1" class="form-control form-control-sm" />
                    </div>
                    <div class="col-md-3">
                      <label class="form-label small text-muted">Assigned Guide</label>
                      <select v-model="trekForm.staff_id" class="form-select form-select-sm">
                        <option value="">No guide assigned</option>
                        <option v-for="st in staffList" :key="st.id" :value="st.id">
                          {{ st.full_name }}
                        </option>
                      </select>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            <div class="modal-footer border-top">
              <button type="button" class="btn btn-sm btn-outline-secondary" @click="showTrekModal = false">Cancel</button>
              <button type="submit" class="btn btn-sm btn-primary-custom">Save Trek</button>
            </div>
          </form>
        </div>
      </div>
    </div>

    <!-- MANAGE DEPARTURE SLOTS MODAL -->
    <div v-if="showSlotsModal" class="modal fade show d-block" style="background: rgba(0,0,0,0.5);" tabindex="-1">
      <div class="modal-dialog modal-dialog-centered modal-lg">
        <div class="modal-content border-0 shadow-sm" style="border-radius: 8px;">
          <div class="modal-header border-bottom">
            <h5 class="modal-title fw-semibold text-dark">
              Departure Batches: {{ activeTrek?.title }}
            </h5>
            <button type="button" class="btn-close" @click="showSlotsModal = false"></button>
          </div>
          <div class="modal-body">
            <!-- Add Slot Sub-form -->
            <form @submit.prevent="createSlot" class="bg-light p-3 rounded-2 border mb-4">
              <div class="fw-semibold small text-dark mb-2">Schedule New Departure Batch</div>
              <div class="row g-2">
                <div class="col-md-4">
                  <label class="form-label small text-muted">Start Date</label>
                  <input v-model="newSlot.start_date" type="date" class="form-control form-control-sm" required />
                </div>
                <div class="col-md-4">
                  <label class="form-label small text-muted">End Date</label>
                  <input v-model="newSlot.end_date" type="date" class="form-control form-control-sm" required />
                </div>
                <div class="col-md-2">
                  <label class="form-label small text-muted">Capacity</label>
                  <input v-model.number="newSlot.max_capacity" type="number" min="1" class="form-control form-control-sm" required />
                </div>
                <div class="col-md-2 d-flex align-items-end">
                  <button type="submit" class="btn btn-sm btn-primary-custom w-100">Add</button>
                </div>
              </div>
            </form>

            <!-- Existing Slots List -->
            <div class="fw-semibold small text-dark mb-2">Current Scheduled Batches</div>
            <div v-if="!activeTrek?.slots || activeTrek.slots.length === 0" class="text-muted small text-center py-3">
              No departure slots scheduled yet.
            </div>
            <div v-else class="list-group list-group-flush border rounded-2">
              <div
                v-for="s in activeTrek.slots"
                :key="s.id"
                class="list-group-item d-flex flex-column flex-md-row justify-content-between align-items-md-center py-2 px-3 small gap-2"
              >
                <div>
                  <div class="d-flex align-items-center gap-2">
                    <span class="fw-medium text-dark">{{ formatDate(s.start_date) }} &mdash; {{ formatDate(s.end_date) }}</span>
                    <span class="badge" :class="s.status === 'available' ? 'badge-confirmed' : 'badge-cancelled'">
                      {{ s.status }}
                    </span>
                  </div>
                  <small class="text-muted">Seats: {{ s.booked_count }} / {{ s.max_capacity }} booked ({{ s.available_seats }} available)</small>
                </div>
                <div class="d-flex align-items-center gap-2">
                  <button class="btn btn-sm btn-outline-secondary py-0 px-2" @click="viewSlotParticipants(s)">
                    <i class="bi bi-people me-1"></i> Trekkers ({{ s.booked_count }})
                  </button>
                  <button class="btn btn-sm btn-outline-secondary py-0 px-2" @click="openAssignStaff(s)">
                    <i class="bi bi-person-plus me-1"></i> Guide
                  </button>
                  <select
                    :value="s.status"
                    @change="handleUpdateSlotStatus(s.id, $event.target.value)"
                    class="form-select form-select-sm py-0 px-1 text-muted"
                    style="width: 110px;"
                  >
                    <option value="available">Available</option>
                    <option value="full">Full</option>
                    <option value="completed">Completed</option>
                    <option value="cancelled">Cancelled</option>
                  </select>
                  <button
                    class="btn btn-sm btn-outline-danger py-0 px-2"
                    :disabled="s.booked_count > 0"
                    @click="deleteSlot(s.id)"
                    title="Delete Slot"
                  >
                    <i class="bi bi-trash"></i>
                  </button>
                </div>
              </div>
            </div>
          </div>
          <div class="modal-footer border-top">
            <button type="button" class="btn btn-sm btn-outline-secondary" @click="showSlotsModal = false">Close</button>
          </div>
        </div>
      </div>
    </div>

    <!-- SLOT PARTICIPANTS MODAL -->
    <div v-if="showSlotParticipantsModal" class="modal fade show d-block" style="background: rgba(0,0,0,0.5);" tabindex="-1">
      <div class="modal-dialog modal-dialog-centered modal-lg">
        <div class="modal-content border-0 shadow-sm" style="border-radius: 8px;">
          <div class="modal-header border-bottom">
            <div>
              <h5 class="modal-title fw-semibold text-dark mb-0">Registered Trekkers</h5>
              <small class="text-muted">
                Departure batch: {{ formatDate(selectedSlotParticipants?.slot?.start_date) }} to {{ formatDate(selectedSlotParticipants?.slot?.end_date) }}
              </small>
            </div>
            <button type="button" class="btn-close" @click="showSlotParticipantsModal = false"></button>
          </div>
          <div class="modal-body">
            <div v-if="loadingSlotParticipants" class="text-center py-4">
              <div class="spinner-border spinner-border-sm text-success me-2"></div> Loading participants...
            </div>
            <div v-else-if="!selectedSlotParticipants?.participants || selectedSlotParticipants.participants.length === 0" class="text-center py-4 text-muted small">
              No registered participants found for this departure batch.
            </div>
            <div v-else class="table-responsive border rounded-2">
              <table class="table table-hover align-middle mb-0 clean-table">
                <thead>
                  <tr>
                    <th>Booking ID</th>
                    <th>Trekker Name</th>
                    <th>Email</th>
                    <th>Phone</th>
                    <th class="text-center">Seats</th>
                    <th>Total Paid</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="p in selectedSlotParticipants.participants" :key="p.id">
                    <td class="fw-semibold">#TM-{{ p.id }}</td>
                    <td class="fw-medium text-dark">{{ p.user_name || 'Trekker' }}</td>
                    <td class="small text-muted">{{ p.user_email }}</td>
                    <td class="small text-muted">{{ p.user_phone || 'N/A' }}</td>
                    <td class="text-center"><span class="badge bg-light text-dark border">{{ p.num_trekkers }}</span></td>
                    <td class="fw-semibold text-dark small">₹{{ p.total_price?.toLocaleString('en-IN') }}</td>
                    <td>
                      <span class="badge" :class="p.status === 'confirmed' ? 'badge-confirmed' : 'badge-cancelled'">
                        {{ p.status }}
                      </span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
          <div class="modal-footer border-top">
            <button type="button" class="btn btn-sm btn-outline-secondary" @click="showSlotParticipantsModal = false">Close</button>
          </div>
        </div>
      </div>
    </div>

    <!-- ASSIGN STAFF MODAL -->
    <div v-if="showAssignModal" class="modal fade show d-block" style="background: rgba(0,0,0,0.5);" tabindex="-1">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content border-0 shadow-sm" style="border-radius: 8px;">
          <div class="modal-header border-bottom">
            <h5 class="modal-title fw-semibold text-dark">Assign Guide to Slot #{{ activeSlot?.id }}</h5>
            <button type="button" class="btn-close" @click="showAssignModal = false"></button>
          </div>
          <form @submit.prevent="submitStaffAssignment">
            <div class="modal-body">
              <div class="mb-3">
                <label class="form-label small fw-semibold">Select Staff / Native Guide</label>
                <select v-model="assignForm.staff_id" class="form-select form-select-sm" required>
                  <option value="" disabled>Choose a registered guide</option>
                  <option v-for="st in staffList" :key="st.id" :value="st.id">
                    {{ st.full_name }} ({{ st.email }})
                  </option>
                </select>
              </div>
              <div class="mb-3">
                <label class="form-label small fw-semibold">Role</label>
                <select v-model="assignForm.role" class="form-select form-select-sm">
                  <option value="Lead Guide">Lead Guide</option>
                  <option value="Assistant Guide">Assistant Guide</option>
                  <option value="Camp Medic">Camp Medic</option>
                </select>
              </div>
            </div>
            <div class="modal-footer border-top">
              <button type="button" class="btn btn-sm btn-outline-secondary" @click="showAssignModal = false">Cancel</button>
              <button type="submit" class="btn btn-sm btn-primary-custom">Assign</button>
            </div>
          </form>
        </div>
      </div>
    </div>

    <!-- ADD STAFF GUIDE MODAL -->
    <div v-if="showAddStaffModal" class="modal fade show d-block" style="background: rgba(0,0,0,0.5);" tabindex="-1">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content border-0 shadow-sm" style="border-radius: 8px;">
          <div class="modal-header border-bottom">
            <h5 class="modal-title fw-semibold text-dark">Register Native Guide / Staff</h5>
            <button type="button" class="btn-close" @click="showAddStaffModal = false"></button>
          </div>
          <form @submit.prevent="saveNewStaff">
            <div class="modal-body">
              <div class="mb-3">
                <label class="form-label small fw-semibold">Full Name</label>
                <input v-model="staffForm.full_name" type="text" class="form-control form-control-sm" required placeholder="e.g. Tenzing Norgay" />
              </div>
              <div class="mb-3">
                <label class="form-label small fw-semibold">Username</label>
                <input v-model="staffForm.username" type="text" class="form-control form-control-sm" required placeholder="e.g. guide_tenzing" />
              </div>
              <div class="mb-3">
                <label class="form-label small fw-semibold">Email Address</label>
                <input v-model="staffForm.email" type="email" class="form-control form-control-sm" required placeholder="e.g. tenzing@trekmate.in" />
              </div>
              <div class="mb-3">
                <label class="form-label small fw-semibold">Phone Number</label>
                <input v-model="staffForm.phone" type="tel" class="form-control form-control-sm" placeholder="+91 98765 00000" />
              </div>
              <div class="mb-3">
                <label class="form-label small fw-semibold">Temporary Password</label>
                <input v-model="staffForm.password" type="password" minlength="6" class="form-control form-control-sm" required placeholder="Minimum 6 characters" />
              </div>
            </div>
            <div class="modal-footer border-top">
              <button type="button" class="btn btn-sm btn-outline-secondary" @click="showAddStaffModal = false">Cancel</button>
              <button type="submit" class="btn btn-sm btn-primary-custom">Create Staff Account</button>
            </div>
          </form>
        </div>
      </div>
    </div>

    <!-- USER PROFILE & COMPLETE BOOKING HISTORY MODAL -->
    <div v-if="showUserProfileModal" class="modal fade show d-block" style="background: rgba(0,0,0,0.5);" tabindex="-1">
      <div class="modal-dialog modal-dialog-centered modal-lg">
        <div class="modal-content border-0 shadow-sm" style="border-radius: 8px;">
          <div class="modal-header border-bottom">
            <h5 class="modal-title fw-semibold text-dark">
              Trekker Profile: {{ selectedUserProfile?.user?.full_name || selectedUserProfile?.user?.username || 'User Profile' }}
            </h5>
            <button type="button" class="btn-close" @click="showUserProfileModal = false"></button>
          </div>
          <div class="modal-body">
            <div v-if="loadingUserProfile" class="text-center py-4">
              <div class="spinner-border spinner-border-sm text-success me-2"></div> Loading profile &amp; history...
            </div>
            <div v-else-if="selectedUserProfile">
              <!-- Personal Information & Quick Metrics -->
              <div class="row g-3 mb-4">
                <div class="col-12 col-md-6">
                  <div class="p-3 bg-light rounded-2 border h-100">
                    <div class="fw-semibold text-dark mb-2">Personal Information</div>
                    <div class="small text-muted mb-1"><strong>Name:</strong> {{ selectedUserProfile.user.full_name }}</div>
                    <div class="small text-muted mb-1"><strong>Username:</strong> @{{ selectedUserProfile.user.username }}</div>
                    <div class="small text-muted mb-1"><strong>Email:</strong> {{ selectedUserProfile.user.email }}</div>
                    <div class="small text-muted mb-1"><strong>Phone:</strong> {{ selectedUserProfile.user.phone || 'Not provided' }}</div>
                    <div class="small text-muted mb-1"><strong>Member Since:</strong> {{ formatDate(selectedUserProfile.user.created_at) }}</div>
                    <div class="small text-muted mt-2">
                      <strong>Account Status:</strong>
                      <span class="badge ms-1" :class="selectedUserProfile.user.is_active ? 'badge-confirmed' : 'badge-cancelled'">
                        {{ selectedUserProfile.user.is_active ? 'ACTIVE' : 'DEACTIVATED' }}
                      </span>
                    </div>
                  </div>
                </div>

                <div class="col-12 col-md-6">
                  <div class="row g-2 h-100">
                    <div class="col-6">
                      <div class="p-2 border rounded-2 bg-light text-center h-100 d-flex flex-column justify-content-center">
                        <div class="small text-muted">Total Bookings</div>
                        <div class="fs-5 fw-bold text-dark">{{ selectedUserProfile.total_bookings }}</div>
                      </div>
                    </div>
                    <div class="col-6">
                      <div class="p-2 border rounded-2 bg-light text-center h-100 d-flex flex-column justify-content-center">
                        <div class="small text-muted">Completed Treks</div>
                        <div class="fs-5 fw-bold text-success">{{ selectedUserProfile.completed_treks }}</div>
                      </div>
                    </div>
                    <div class="col-6">
                      <div class="p-2 border rounded-2 bg-light text-center h-100 d-flex flex-column justify-content-center">
                        <div class="small text-muted">Upcoming Treks</div>
                        <div class="fs-5 fw-bold text-primary">{{ selectedUserProfile.upcoming_treks }}</div>
                      </div>
                    </div>
                    <div class="col-6">
                      <div class="p-2 border rounded-2 bg-light text-center h-100 d-flex flex-column justify-content-center">
                        <div class="small text-muted">Cancelled</div>
                        <div class="fs-5 fw-bold text-danger">{{ selectedUserProfile.cancelled_bookings }}</div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <!-- Complete Booking History Table -->
              <h6 class="fw-semibold text-dark mb-2">Trekker Booking History</h6>
              <div v-if="!selectedUserProfile.booking_history || selectedUserProfile.booking_history.length === 0" class="text-center py-3 text-muted small border rounded-2 bg-light">
                No past or active bookings recorded for this explorer.
              </div>
              <div v-else class="table-responsive border rounded-2">
                <table class="table table-hover align-middle mb-0 clean-table">
                  <thead>
                    <tr>
                      <th>Booking ID</th>
                      <th>Expedition</th>
                      <th>Dates</th>
                      <th>Seats</th>
                      <th>Amount</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="b in selectedUserProfile.booking_history" :key="b.id">
                      <td class="fw-semibold">#TM-{{ b.id }}</td>
                      <td class="small fw-medium text-dark">{{ b.trek_title }}</td>
                      <td class="small text-muted">{{ formatDate(b.start_date) }}</td>
                      <td class="small">{{ b.num_trekkers }}</td>
                      <td class="small fw-semibold">₹{{ b.total_price?.toLocaleString('en-IN') }}</td>
                      <td>
                        <span class="badge" :class="b.status === 'confirmed' ? 'badge-confirmed' : 'badge-cancelled'">
                          {{ b.status }}
                        </span>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
          <div class="modal-footer border-top d-flex justify-content-between">
            <button
              v-if="selectedUserProfile"
              class="btn btn-sm"
              :class="selectedUserProfile.user.is_active ? 'btn-outline-danger' : 'btn-outline-success'"
              @click="toggleUserStatus(selectedUserProfile.user.id); showUserProfileModal = false;"
            >
              {{ selectedUserProfile.user.is_active ? 'Deactivate Account' : 'Reactivate Account' }}
            </button>
            <button type="button" class="btn btn-sm btn-outline-secondary" @click="showUserProfileModal = false">Close</button>
          </div>
        </div>
      </div>
    </div>

    <!-- EDIT STAFF PROFILE MODAL -->
    <div v-if="showEditStaffModal" class="modal fade show d-block" style="background: rgba(0,0,0,0.5);" tabindex="-1">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content border-0 shadow-sm" style="border-radius: 8px;">
          <div class="modal-header border-bottom">
            <h5 class="modal-title fw-semibold text-dark">Edit Guide Profile</h5>
            <button type="button" class="btn-close" @click="showEditStaffModal = false"></button>
          </div>
          <form @submit.prevent="saveEditStaff">
            <div class="modal-body">
              <div class="mb-3">
                <label class="form-label small fw-semibold">Full Name</label>
                <input v-model="editStaffForm.full_name" type="text" class="form-control form-control-sm" required />
              </div>
              <div class="mb-3">
                <label class="form-label small fw-semibold">Email Address</label>
                <input v-model="editStaffForm.email" type="email" class="form-control form-control-sm" required />
              </div>
              <div class="mb-3">
                <label class="form-label small fw-semibold">Phone Number</label>
                <input v-model="editStaffForm.phone" type="tel" class="form-control form-control-sm" />
              </div>
              <div class="mb-3">
                <label class="form-label small fw-semibold">Reset Password (leave empty to keep current)</label>
                <input v-model="editStaffForm.password" type="password" minlength="6" class="form-control form-control-sm" placeholder="Optional new password" />
              </div>
            </div>
            <div class="modal-footer border-top">
              <button type="button" class="btn btn-sm btn-outline-secondary" @click="showEditStaffModal = false">Cancel</button>
              <button type="submit" class="btn btn-sm btn-primary-custom">Update Guide Profile</button>
            </div>
          </form>
        </div>
      </div>
    </div>

    <!-- BOOKING DETAILS MODAL -->
    <div v-if="showBookingDetailsModal" class="modal fade show d-block" style="background: rgba(0,0,0,0.5);" tabindex="-1">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content border-0 shadow-sm" style="border-radius: 8px;">
          <div class="modal-header border-bottom">
            <h5 class="modal-title fw-semibold text-dark">Booking Details #TM-{{ selectedBookingDetails?.id }}</h5>
            <button type="button" class="btn-close" @click="showBookingDetailsModal = false"></button>
          </div>
          <div class="modal-body" v-if="selectedBookingDetails">
            <div class="p-3 bg-light rounded-2 border mb-3">
              <div class="row g-2 small">
                <div class="col-6"><strong>Trekker Name:</strong> {{ selectedBookingDetails.user_name || 'Trekker' }}</div>
                <div class="col-6"><strong>Email:</strong> {{ selectedBookingDetails.user_email }}</div>
                <div class="col-6"><strong>Expedition:</strong> {{ selectedBookingDetails.trek_title }}</div>
                <div class="col-6"><strong>Location:</strong> {{ selectedBookingDetails.trek_location }}</div>
                <div class="col-6"><strong>Dates:</strong> {{ formatDate(selectedBookingDetails.start_date) }} to {{ formatDate(selectedBookingDetails.end_date) }}</div>
                <div class="col-6"><strong>Seats Reserved:</strong> {{ selectedBookingDetails.num_trekkers }}</div>
                <div class="col-6"><strong>Total Price:</strong> ₹{{ selectedBookingDetails.total_price?.toLocaleString('en-IN') }}</div>
                <div class="col-6">
                  <strong>Status:</strong>
                  <span class="badge ms-1" :class="selectedBookingDetails.status === 'confirmed' ? 'badge-confirmed' : 'badge-cancelled'">
                    {{ selectedBookingDetails.status }}
                  </span>
                </div>
              </div>
            </div>
            <div class="small">
              <strong>Special Instructions / Notes:</strong>
              <p class="text-muted mb-0 mt-1">
                {{ selectedBookingDetails.special_requests || 'No special requests submitted.' }}
              </p>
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
import DashboardLayout from '../components/DashboardLayout.vue'
import api from '../services/api'

// Tab state
const currentTab = ref('dashboard')

// Admin navigation: Clean & focused (Settings removed per user request)
const adminNavItems = [
  { id: 'dashboard', label: 'Dashboard', icon: 'bi-grid-1x2' },
  { id: 'treks', label: 'Treks', icon: 'bi-compass' },
  { id: 'bookings', label: 'Bookings', icon: 'bi-calendar2-check' },
  { id: 'trekkers', label: 'Trekkers', icon: 'bi-people' },
  { id: 'staff', label: 'Staff', icon: 'bi-person-badge' },
  { id: 'reports', label: 'Reports', icon: 'bi-file-earmark-text' }
]

// Dynamic titles & descriptions
const currentTitle = computed(() => {
  switch (currentTab.value) {
    case 'treks': return 'Trek Inventory'
    case 'bookings': return 'Customer Bookings'
    case 'trekkers': return 'Trekkers'
    case 'staff': return 'Field Staff & Guides'
    case 'reports': return 'Executive Reports'
    default: return 'Admin Overview'
  }
})

const currentDescription = computed(() => {
  switch (currentTab.value) {
    case 'treks': return 'Manage mountain expeditions, prices, and scheduled departure batches.'
    case 'bookings': return 'Review live reservation records, seat assignments, and booking statuses.'
    case 'trekkers': return 'Registered platform user accounts.'
    case 'staff': return 'Certified Himalayan guides and field expedition staff.'
    case 'reports': return 'Generate monthly executive reports and platform summaries.'
    default: return 'Platform metrics, trek inventory, recent bookings, and catalog distribution.'
  }
})

// Data state
const stats = ref(null)
const treks = ref([])
const allBookings = ref([])
const usersList = ref([])
const staffList = ref([])

const loadingStats = ref(true)
const loadingTreks = ref(true)
const loadingBookings = ref(true)

const actionSuccess = ref('')
const actionError = ref('')

// Trek Modal
const showTrekModal = ref(false)
const editingTrekId = ref(null)
const trekForm = reactive({
  title: '',
  location: '',
  difficulty: 'Moderate',
  duration_days: 5,
  price: 9000,
  description: '',
  max_participants: 15,
  image_url: '',
  instructions: '',
  is_active: true,
  start_date: '',
  end_date: '',
  available_slots: 15,
  staff_id: ''
})

// Slot Modal
const showSlotsModal = ref(false)
const activeTrek = ref(null)
const newSlot = reactive({
  start_date: '',
  end_date: '',
  max_capacity: 15
})

// Slot Participants Modal
const showSlotParticipantsModal = ref(false)
const selectedSlotParticipants = ref(null)
const loadingSlotParticipants = ref(false)

// Background Activities & Reports State
const monthlyReportResult = ref(null)
const dailyRemindersResult = ref(null)
const systemJobs = ref([])
const emailLogs = ref([])
const totalDeliveredEmails = ref(0)
const loadingSystemLogs = ref(false)

// Assign Staff Modal
const showAssignModal = ref(false)
const activeSlot = ref(null)
const assignForm = reactive({
  staff_id: '',
  role: 'Lead Guide'
})

// Search & Filter state
const searchUsersQuery = ref('')
const searchStaffQuery = ref('')
const bookingStatusFilter = ref('all')
const bookingSearchQuery = ref('')

// User Profile Modal
const showUserProfileModal = ref(false)
const selectedUserProfile = ref(null)
const loadingUserProfile = ref(false)

async function openUserProfile(userId) {
  showUserProfileModal.value = true
  loadingUserProfile.value = true
  selectedUserProfile.value = null
  try {
    const res = await api.get(`/admin/users/${userId}`)
    if (res.data?.success) {
      selectedUserProfile.value = res.data.data
    }
  } catch (err) {
    actionError.value = 'Failed to load user profile.'
  } finally {
    loadingUserProfile.value = false
  }
}

// Edit Staff Modal
const showEditStaffModal = ref(false)
const editStaffForm = reactive({
  id: null,
  full_name: '',
  email: '',
  phone: '',
  password: ''
})

function openEditStaffModal(staff) {
  editStaffForm.id = staff.id
  editStaffForm.full_name = staff.full_name || ''
  editStaffForm.email = staff.email || ''
  editStaffForm.phone = staff.phone || ''
  editStaffForm.password = ''
  showEditStaffModal.value = true
}

async function saveEditStaff() {
  try {
    const res = await api.put(`/admin/staff/${editStaffForm.id}`, {
      full_name: editStaffForm.full_name,
      email: editStaffForm.email,
      phone: editStaffForm.phone,
      password: editStaffForm.password || undefined
    })
    if (res.data?.success) {
      actionSuccess.value = res.data.message || 'Staff profile updated successfully.'
      showEditStaffModal.value = false
      fetchUsers()
      fetchStats()
    }
  } catch (err) {
    actionError.value = err.response?.data?.message || 'Failed to update staff profile.'
  }
}

// Booking Details Modal
const showBookingDetailsModal = ref(false)
const selectedBookingDetails = ref(null)

function openBookingDetails(booking) {
  selectedBookingDetails.value = booking
  showBookingDetailsModal.value = true
}

// Add Staff Modal
const showAddStaffModal = ref(false)
const staffForm = reactive({
  username: '',
  email: '',
  password: '',
  full_name: '',
  phone: ''
})

// Computed helper lists
const trekkersOnly = computed(() => {
  return usersList.value.filter(u => u.role === 'trekker')
})

const filteredTrekkers = computed(() => {
  let list = trekkersOnly.value
  if (searchUsersQuery.value.trim()) {
    const q = searchUsersQuery.value.trim().toLowerCase()
    list = list.filter(u =>
      (u.full_name && u.full_name.toLowerCase().includes(q)) ||
      (u.username && u.username.toLowerCase().includes(q)) ||
      (u.email && u.email.toLowerCase().includes(q))
    )
  }
  return list
})

const filteredStaff = computed(() => {
  let list = staffList.value
  if (searchStaffQuery.value.trim()) {
    const q = searchStaffQuery.value.trim().toLowerCase()
    list = list.filter(s =>
      (s.full_name && s.full_name.toLowerCase().includes(q)) ||
      (s.username && s.username.toLowerCase().includes(q)) ||
      (s.email && s.email.toLowerCase().includes(q))
    )
  }
  return list
})

const filteredBookings = computed(() => {
  let list = allBookings.value
  if (bookingStatusFilter.value !== 'all') {
    list = list.filter(b => b.status === bookingStatusFilter.value)
  }
  if (bookingSearchQuery.value.trim()) {
    const q = bookingSearchQuery.value.trim().toLowerCase()
    list = list.filter(b =>
      (b.id && String(b.id).includes(q)) ||
      (b.user_name && b.user_name.toLowerCase().includes(q)) ||
      (b.user_email && b.user_email.toLowerCase().includes(q)) ||
      (b.trek_title && b.trek_title.toLowerCase().includes(q))
    )
  }
  return list
})

const treksWithSlots = computed(() => {
  return treks.value.filter(t => t.slots && t.slots.length > 0)
})

const upcomingSlotList = computed(() => {
  const list = []
  treks.value.forEach(t => {
    if (t.slots) {
      t.slots.forEach(s => {
        list.push({
          ...s,
          trek_title: t.title,
          trek_location: t.location
        })
      })
    }
  })
  return list
})

function getDiffBadge(diff) {
  if (diff === 'Easy') return 'badge-easy'
  if (diff === 'Moderate') return 'badge-moderate'
  return 'badge-challenging'
}

function formatDate(dateStr) {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  return d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}


async function fetchStats() {
  loadingStats.value = true
  try {
    const res = await api.get('/admin/stats')
    if (res.data?.success) {
      stats.value = res.data.data
    }
  } catch (err) {
    // handled
  } finally {
    loadingStats.value = false
  }
}

async function fetchTreks() {
  loadingTreks.value = true
  try {
    const res = await api.get('/admin/treks')
    if (res.data?.success) {
      treks.value = res.data.data
    }
  } catch (err) {
    // handled
  } finally {
    loadingTreks.value = false
  }
}

async function fetchBookings() {
  loadingBookings.value = true
  try {
    const res = await api.get('/admin/bookings')
    if (res.data?.success) {
      allBookings.value = res.data.data
    }
  } catch (err) {
    // handled
  } finally {
    loadingBookings.value = false
  }
}

async function fetchUsers() {
  try {
    const [usersRes, staffRes] = await Promise.all([
      api.get('/admin/users'),
      api.get('/admin/staff')
    ])
    if (usersRes.data?.success) usersList.value = usersRes.data.data
    if (staffRes.data?.success) staffList.value = staffRes.data.data
  } catch (err) {
    // handled
  }
}

function fetchAdminData() {
  fetchStats()
  fetchTreks()
  fetchBookings()
  fetchUsers()
  fetchSystemLogs()
}

function openAddTrekModal() {
  editingTrekId.value = null
  trekForm.title = ''
  trekForm.location = ''
  trekForm.difficulty = 'Moderate'
  trekForm.duration_days = 5
  trekForm.price = 9000
  trekForm.description = ''
  trekForm.max_participants = 15
  trekForm.image_url = ''
  trekForm.instructions = ''
  trekForm.is_active = true
  trekForm.start_date = ''
  trekForm.end_date = ''
  trekForm.available_slots = 15
  trekForm.staff_id = staffList.value[0]?.id || ''
  showTrekModal.value = true
}

function openEditTrekModal(t) {
  editingTrekId.value = t.id
  trekForm.title = t.title
  trekForm.location = t.location
  trekForm.difficulty = t.difficulty
  trekForm.duration_days = t.duration_days
  trekForm.price = t.price
  trekForm.description = t.description
  trekForm.max_participants = t.max_participants
  trekForm.image_url = t.image_url || ''
  trekForm.instructions = ''
  trekForm.is_active = t.is_active !== false
  showTrekModal.value = true
}

async function handleToggleTrekStatus(t) {
  try {
    const res = await api.put(`/admin/treks/${t.id}/toggle-status`)
    if (res.data?.success) {
      actionSuccess.value = res.data.message
      fetchTreks()
      fetchStats()
    }
  } catch (err) {
    actionError.value = err.response?.data?.message || 'Failed to toggle trek status.'
  }
}

async function handleUpdateSlotStatus(slotId, newStatus) {
  try {
    const res = await api.put(`/admin/slots/${slotId}/status`, { status: newStatus })
    if (res.data?.success) {
      actionSuccess.value = res.data.message || 'Slot status updated.'
      fetchTreks()
    }
  } catch (err) {
    actionError.value = err.response?.data?.message || 'Failed to update slot status.'
  }
}

async function viewSlotParticipants(slot) {
  showSlotParticipantsModal.value = true
  loadingSlotParticipants.value = true
  selectedSlotParticipants.value = null
  try {
    const res = await api.get(`/admin/slots/${slot.id}/participants`)
    if (res.data?.success) {
      selectedSlotParticipants.value = res.data
    }
  } catch (err) {
    actionError.value = 'Failed to load slot participants.'
  } finally {
    loadingSlotParticipants.value = false
  }
}

async function fetchSystemLogs() {
  loadingSystemLogs.value = true
  try {
    const res = await api.get('/admin/system-activity-logs')
    if (res.data?.success) {
      systemJobs.value = res.data.jobs || []
      emailLogs.value = res.data.email_logs || []
      totalDeliveredEmails.value = res.data.total_delivered_count || 0
    }
  } catch (err) {
    // handled
  } finally {
    loadingSystemLogs.value = false
  }
}

async function saveTrek() {
  try {
    if (editingTrekId.value) {
      await api.put(`/admin/treks/${editingTrekId.value}`, trekForm)
      actionSuccess.value = 'Trek updated successfully!'
    } else {
      await api.post('/admin/treks', trekForm)
      actionSuccess.value = 'New trek created successfully!'
    }
    showTrekModal.value = false
    fetchAdminData()
  } catch (err) {
    actionError.value = err.response?.data?.message || 'Failed to save trek.'
  }
}

async function handleDeleteTrek(id) {
  if (!confirm('Are you sure you want to delete this trek?')) return
  try {
    await api.delete(`/admin/treks/${id}`)
    actionSuccess.value = 'Trek removed from catalog.'
    fetchAdminData()
  } catch (err) {
    actionError.value = err.response?.data?.message || 'Failed to delete trek.'
  }
}

function manageSlots(t) {
  activeTrek.value = t
  showSlotsModal.value = true
}

async function createSlot() {
  try {
    await api.post('/admin/slots', {
      trek_id: activeTrek.value.id,
      start_date: newSlot.start_date,
      end_date: newSlot.end_date,
      max_capacity: newSlot.max_capacity
    })
    actionSuccess.value = 'New departure slot added!'
    showSlotsModal.value = false
    fetchAdminData()
  } catch (err) {
    actionError.value = err.response?.data?.message || 'Failed to create slot.'
  }
}

async function deleteSlot(slotId) {
  if (!confirm('Delete this departure slot?')) return
  try {
    await api.delete(`/admin/slots/${slotId}`)
    actionSuccess.value = 'Slot deleted.'
    showSlotsModal.value = false
    fetchAdminData()
  } catch (err) {
    actionError.value = err.response?.data?.message || 'Failed to delete slot.'
  }
}

function openAssignStaff(slot) {
  activeSlot.value = slot
  assignForm.staff_id = staffList.value[0]?.id || ''
  assignForm.role = 'Lead Guide'
  showAssignModal.value = true
}

async function submitStaffAssignment() {
  try {
    await api.post('/admin/assignments', {
      staff_id: assignForm.staff_id,
      slot_id: activeSlot.value.id,
      role: assignForm.role
    })
    actionSuccess.value = 'Staff member assigned successfully.'
    showAssignModal.value = false
  } catch (err) {
    actionError.value = err.response?.data?.message || 'Assignment failed.'
  }
}

async function updateBookingStatus(id, newStatus) {
  try {
    await api.put(`/admin/bookings/${id}/status`, { status: newStatus })
    actionSuccess.value = `Booking status changed to ${newStatus}.`
    fetchAdminData()
  } catch (err) {
    actionError.value = 'Failed to update booking status.'
  }
}

const triggeringMonthlyReport = ref(false)
const triggeringDailyReminders = ref(false)

async function handleTriggerMonthlyReport() {
  triggeringMonthlyReport.value = true
  actionSuccess.value = ''
  actionError.value = ''
  try {
    const res = await api.post('/admin/trigger-monthly-report')
    if (res.data?.success) {
      actionSuccess.value = res.data.message || 'Monthly activity report generated and sent to Admin email successfully.'
      monthlyReportResult.value = res.data.data
    } else {
      actionError.value = res.data?.message || 'Monthly report trigger reported an issue.'
    }
  } catch (err) {
    actionError.value = err.response?.data?.message || 'Failed to trigger monthly report.'
  } finally {
    triggeringMonthlyReport.value = false
    fetchSystemLogs()
  }
}

async function handleTriggerDailyReminders() {
  triggeringDailyReminders.value = true
  actionSuccess.value = ''
  actionError.value = ''
  try {
    const res = await api.post('/admin/trigger-daily-reminders')
    if (res.data?.success) {
      actionSuccess.value = res.data.message || `Dispatched ${res.data.reminders_sent || 0} reminder email(s).`
      dailyRemindersResult.value = res.data
    } else {
      actionError.value = res.data?.message || 'Daily reminders trigger reported an issue.'
    }
  } catch (err) {
    actionError.value = err.response?.data?.message || 'Failed to trigger daily reminders.'
  } finally {
    triggeringDailyReminders.value = false
    fetchSystemLogs()
  }
}

async function generateReport() {
  try {
    const res = await api.get('/admin/report')
    if (res.data?.success) {
      actionSuccess.value = 'Platform executive summary refreshed.'
      fetchStats()
    }
  } catch (err) {
    actionError.value = 'Report generation failed.'
  }
}

async function toggleUserStatus(userId) {
  try {
    const res = await api.put(`/admin/users/${userId}/toggle-status`)
    if (res.data?.success) {
      actionSuccess.value = res.data.message
      fetchUsers()
      fetchStats()
    }
  } catch (err) {
    actionError.value = err.response?.data?.message || 'Failed to update user status.'
  }
}

async function saveNewStaff() {
  try {
    const res = await api.post('/admin/staff', staffForm)
    if (res.data?.success) {
      actionSuccess.value = res.data.message || 'Staff guide created successfully!'
      showAddStaffModal.value = false
      staffForm.username = ''
      staffForm.email = ''
      staffForm.password = ''
      staffForm.full_name = ''
      staffForm.phone = ''
      fetchUsers()
      fetchStats()
    }
  } catch (err) {
    actionError.value = err.response?.data?.message || 'Failed to create staff member.'
  }
}

onMounted(() => {
  fetchAdminData()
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
  font-size: 0.76rem;
  font-weight: 600;
  color: #747A72;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.metric-value {
  font-size: 1.8rem;
  font-weight: 700;
  color: #123B2D;
  line-height: 1.1;
}

.metric-subtext {
  font-size: 0.76rem;
  color: #747A72;
}

/* Content Cards */
.content-card {
  background-color: #FFFEFA;
  border: 1px solid #E7E5DC;
  border-radius: 8px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.02);
}

/* Secondary Panel Background (#F0EFE8) */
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

/* Custom Soft Status Badges */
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

.badge-easy {
  background-color: #EDF7F1;
  color: #123B2D;
  border: 1px solid #C4E2CF;
  font-size: 0.72rem;
  font-weight: 600;
  padding: 0.25rem 0.55rem;
  border-radius: 4px;
}

.badge-moderate {
  background-color: #FEFCE8;
  color: #854D0E;
  border: 1px solid #FEF08A;
  font-size: 0.72rem;
  font-weight: 600;
  padding: 0.25rem 0.55rem;
  border-radius: 4px;
}

.badge-challenging {
  background-color: #FEF2F2;
  color: #991B1B;
  border: 1px solid #FECACA;
  font-size: 0.72rem;
  font-weight: 600;
  padding: 0.25rem 0.55rem;
  border-radius: 4px;
}

/* Clean Progress Bar */
.clean-progress {
  height: 6px;
  background-color: #E7E5DC;
  border-radius: 4px;
}

/* Custom Primary Button */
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

/* Outline Buttons */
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

/* Modals & Sub-panels */
.modal-content {
  background-color: #FFFEFA;
  border: 1px solid #E7E5DC;
}

.modal-header,
.modal-footer {
  border-color: #E7E5DC;
}
</style>
