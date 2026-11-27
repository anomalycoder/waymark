<template>
  <DashboardLayout
    :nav-items="staffNavItems"
    :active-tab="currentTab"
    @update:active-tab="currentTab = $event"
    :page-title="currentTitle"
    :page-description="currentDescription"
    role-subtitle="Guide & Field Portal"
  >
    <!-- Header Actions Slot -->
    <template #header-actions>
      <button class="btn btn-sm btn-outline-secondary" @click="fetchStaffData" :disabled="loading">
        <i class="bi bi-arrow-clockwise me-1"></i> Refresh Schedule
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

    <!-- TAB 1: DASHBOARD OVERVIEW -->
    <div v-if="currentTab === 'dashboard'">
      <!-- 6 Clean Metric Cards -->
      <div class="row g-3 mb-4">
        <div class="col-6 col-md-4 col-lg-2">
          <div class="card metric-card h-100 p-3">
            <div class="metric-label mb-1">Assigned Treks</div>
            <div class="metric-value">
              <span v-if="loading" class="spinner-border spinner-border-sm"></span>
              <span v-else>{{ staffStats?.assigned_treks ?? assignedBatches.length }}</span>
            </div>
            <div class="metric-subtext mt-1">My assigned routes</div>
          </div>
        </div>

        <div class="col-6 col-md-4 col-lg-2">
          <div class="card metric-card h-100 p-3">
            <div class="metric-label mb-1">Upcoming Treks</div>
            <div class="metric-value">
              <span v-if="loading" class="spinner-border spinner-border-sm"></span>
              <span v-else>{{ staffStats?.upcoming_treks ?? upcomingTreksCount }}</span>
            </div>
            <div class="metric-subtext mt-1">Future departures</div>
          </div>
        </div>

        <div class="col-6 col-md-4 col-lg-2">
          <div class="card metric-card h-100 p-3">
            <div class="metric-label mb-1">Active Treks</div>
            <div class="metric-value">
              <span v-if="loading" class="spinner-border spinner-border-sm"></span>
              <span v-else>{{ staffStats?.active_treks ?? activeTreksCount }}</span>
            </div>
            <div class="metric-subtext mt-1">Currently on trail</div>
          </div>
        </div>

        <div class="col-6 col-md-4 col-lg-2">
          <div class="card metric-card h-100 p-3">
            <div class="metric-label mb-1">Completed Treks</div>
            <div class="metric-value">
              <span v-if="loading" class="spinner-border spinner-border-sm"></span>
              <span v-else>{{ staffStats?.completed_treks ?? completedTreksCount }}</span>
            </div>
            <div class="metric-subtext mt-1">Summits logged</div>
          </div>
        </div>

        <div class="col-6 col-md-4 col-lg-2">
          <div class="card metric-card h-100 p-3">
            <div class="metric-label mb-1">Total Trekkers</div>
            <div class="metric-value">
              <span v-if="loading" class="spinner-border spinner-border-sm"></span>
              <span v-else>{{ staffStats?.total_participants ?? totalParticipants }}</span>
            </div>
            <div class="metric-subtext mt-1">Confirmed participants</div>
          </div>
        </div>

        <div class="col-6 col-md-4 col-lg-2">
          <div class="card metric-card h-100 p-3">
            <div class="metric-label mb-1">Available Slots</div>
            <div class="metric-value">
              <span v-if="loading" class="spinner-border spinner-border-sm"></span>
              <span v-else>{{ staffStats?.available_slots ?? totalAvailableSlots }}</span>
            </div>
            <div class="metric-subtext mt-1">Remaining capacity</div>
          </div>
        </div>
      </div>

      <!-- Main Content: Full-width Assigned Batches & Recent Bookings -->
      <div class="row g-4">
        <div class="col-12">
          <!-- Assigned Treks List -->
          <div class="card content-card mb-4 p-3 p-md-4">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <h2 class="section-heading mb-0">My Assigned Trail Batches</h2>
              <button class="btn btn-sm btn-link text-decoration-none p-0 text-success fw-semibold small" @click="currentTab = 'my-treks'">
                All assigned treks &rarr;
              </button>
            </div>

            <div v-if="loading" class="text-center py-4 text-muted small">
              <div class="spinner-border spinner-border-sm text-success me-2"></div> Loading schedule...
            </div>

            <div v-else-if="assignedBatches.length === 0" class="text-center py-4 text-muted small">
              No departure batches currently assigned by Admin.
            </div>

            <div v-else class="table-responsive">
              <table class="table table-hover align-middle mb-0 clean-table">
                <thead>
                  <tr>
                    <th>Trek Expedition</th>
                    <th>Departure Dates</th>
                    <th>My Role</th>
                    <th>Booked / Cap</th>
                    <th>Status</th>
                    <th class="text-end">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="b in assignedBatches" :key="b.assignment_id">
                    <td>
                      <div class="fw-medium text-dark">{{ b.trek_title }}</div>
                      <small class="text-muted">{{ b.trek_location }} &middot; {{ b.trek_difficulty }}</small>
                    </td>
                    <td class="small">
                      {{ formatDate(b.slot?.start_date) }} &mdash; {{ formatDate(b.slot?.end_date) }}
                    </td>
                    <td>
                      <span class="badge bg-light text-dark border">{{ b.role }}</span>
                    </td>
                    <td>
                      <span class="small fw-semibold text-dark">{{ b.slot?.booked_count }} / {{ b.slot?.max_capacity }}</span>
                      <div class="small text-muted">{{ b.slot?.available_seats }} left</div>
                    </td>
                    <td>
                      <span class="badge" :class="getStatusBadgeClass(b.slot?.status)">
                        {{ b.slot?.status?.toUpperCase() }}
                      </span>
                    </td>
                    <td class="text-end">
                      <div class="btn-group btn-group-sm">
                        <button
                          class="btn btn-outline-secondary"
                          @click="openTrekDetails(b)"
                          title="Manage Trek &amp; Capacity"
                        >
                          <i class="bi bi-gear me-1"></i> Manage
                        </button>
                        <button
                          class="btn btn-outline-secondary"
                          @click="viewParticipants(b.slot?.id, b.trek_title)"
                          title="View Participant Roster"
                        >
                          <i class="bi bi-people"></i>
                        </button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- Recent Booking Activities on Assigned Treks -->
          <div class="card content-card p-3 p-md-4">
            <h2 class="section-heading mb-3">Recent Bookings on My Treks</h2>
            <div v-if="!staffStats?.recent_bookings || staffStats.recent_bookings.length === 0" class="text-center py-4 text-muted small">
              No recent bookings registered yet on your assigned routes.
            </div>
            <div v-else class="table-responsive">
              <table class="table table-hover align-middle mb-0 clean-table">
                <thead>
                  <tr>
                    <th>Booking ID</th>
                    <th>Trekker Name</th>
                    <th>Trek Title</th>
                    <th>Seats</th>
                    <th>Booked On</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="rb in staffStats.recent_bookings" :key="rb.id">
                    <td class="fw-semibold">#TM-{{ rb.id }}</td>
                    <td class="fw-medium text-dark">{{ rb.user_name || 'Trekker' }}</td>
                    <td class="small text-muted">{{ rb.trek_title }}</td>
                    <td><span class="badge bg-light text-dark border">{{ rb.num_trekkers }}</span></td>
                    <td class="small text-muted">{{ formatDate(rb.created_at) }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- TAB 2: MY ASSIGNED TREKS -->
    <div v-else-if="currentTab === 'my-treks'">
      <div class="card content-card p-3 p-md-4">
        <div class="d-flex flex-column flex-sm-row justify-content-between align-items-sm-center mb-3 gap-2">
          <div>
            <h2 class="section-heading mb-0">My Assigned Mountain Expeditions</h2>
            <p class="text-muted small mb-0">Manage capacity, departure states, and review registered participants for your routes.</p>
          </div>
          <span class="badge badge-confirmed">{{ assignedBatches.length }} Assigned Batches</span>
        </div>

        <div v-if="loading" class="text-center py-4 text-muted small">
          <div class="spinner-border spinner-border-sm text-success me-2"></div> Loading treks...
        </div>

        <div v-else-if="assignedBatches.length === 0" class="text-center py-4 text-muted small">
          No mountain expeditions are currently assigned to your staff profile.
        </div>

        <div v-else class="table-responsive">
          <table class="table table-hover align-middle mb-0 clean-table">
            <thead>
              <tr>
                <th>Trek Details</th>
                <th>Location &amp; Difficulty</th>
                <th>Dates &amp; Duration</th>
                <th>Slots &amp; Booked</th>
                <th>Trek Status</th>
                <th class="text-end">Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="b in assignedBatches" :key="b.assignment_id">
                <td>
                  <div class="fw-medium text-dark">{{ b.trek_title }}</div>
                  <small class="text-muted">Role: <strong>{{ b.role }}</strong></small>
                </td>
                <td>
                  <div class="text-dark small">{{ b.trek_location }}</div>
                  <span class="badge" :class="getDiffBadge(b.trek_difficulty)">{{ b.trek_difficulty }}</span>
                </td>
                <td class="small">
                  <div>{{ formatDate(b.slot?.start_date) }} &mdash; {{ formatDate(b.slot?.end_date) }}</div>
                  <small class="text-muted">{{ b.trek_duration_days }} Days</small>
                </td>
                <td>
                  <div class="fw-semibold text-dark">{{ b.slot?.booked_count }} / {{ b.slot?.max_capacity }} booked</div>
                  <small class="text-muted">{{ b.slot?.available_seats }} available</small>
                </td>
                <td>
                  <span class="badge" :class="getStatusBadgeClass(b.slot?.status)">
                    {{ b.slot?.status?.toUpperCase() }}
                  </span>
                </td>
                <td class="text-end">
                  <div class="btn-group btn-group-sm">
                    <button class="btn btn-outline-secondary" @click="openTrekDetails(b)" title="View &amp; Manage">
                      <i class="bi bi-gear me-1"></i> Manage
                    </button>
                    <button class="btn btn-outline-secondary" @click="viewParticipants(b.slot?.id, b.trek_title)" title="Participants">
                      <i class="bi bi-people me-1"></i> Roster
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- TAB 3: PARTICIPANTS MANAGEMENT -->
    <div v-else-if="currentTab === 'participants'">
      <div class="card content-card p-3 p-md-4">
        <div class="d-flex flex-column flex-md-row justify-content-between align-items-md-center gap-3 mb-3">
          <div>
            <h2 class="section-heading mb-0">Participant Rosters &amp; Management</h2>
            <p class="text-muted small mb-0">
              Registered explorers across your assigned departures. Staff access is strictly isolated to your own treks.
            </p>
          </div>
          <div class="d-flex gap-2">
            <button class="btn btn-sm btn-outline-secondary" @click="exportParticipantsCSV" :disabled="allStaffParticipants.length === 0">
              <i class="bi bi-download me-1"></i> Export CSV
            </button>
          </div>
        </div>

        <!-- Search & Filter Controls -->
        <div class="row g-2 mb-3">
          <div class="col-12 col-md-8">
            <div class="input-group input-group-sm">
              <span class="input-group-text bg-light border-end-0"><i class="bi bi-search"></i></span>
              <input
                v-model="participantSearchQuery"
                type="text"
                class="form-control border-start-0"
                placeholder="Search by trekker name, email, phone, booking ID, or trek..."
              />
            </div>
          </div>
          <div class="col-12 col-md-4 d-flex justify-content-md-end">
            <div class="btn-group btn-group-sm w-100 w-md-auto">
              <button
                class="btn"
                :class="participantStatusFilter === 'all' ? 'btn-primary-custom' : 'btn-outline-secondary'"
                @click="participantStatusFilter = 'all'"
              >
                All
              </button>
              <button
                class="btn"
                :class="participantStatusFilter === 'confirmed' ? 'btn-primary-custom' : 'btn-outline-secondary'"
                @click="participantStatusFilter = 'confirmed'"
              >
                Confirmed
              </button>
              <button
                class="btn"
                :class="participantStatusFilter === 'cancelled' ? 'btn-primary-custom' : 'btn-outline-secondary'"
                @click="participantStatusFilter = 'cancelled'"
              >
                Cancelled
              </button>
            </div>
          </div>
        </div>

        <div v-if="loadingParticipants" class="text-center py-4 text-muted small">
          <div class="spinner-border spinner-border-sm text-success me-2"></div> Loading participants...
        </div>

        <div v-else-if="filteredStaffParticipants.length === 0" class="text-center py-4 text-muted small">
          No participant bookings match your current criteria.
        </div>

        <div v-else class="table-responsive">
          <table class="table table-hover align-middle mb-0 clean-table">
            <thead>
              <tr>
                <th>Booking ID</th>
                <th>Trekker Name</th>
                <th>Contact</th>
                <th>Expedition</th>
                <th>Dates</th>
                <th>Seats</th>
                <th>Status</th>
                <th class="text-end">Details</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="p in filteredStaffParticipants" :key="p.booking_id">
                <td class="fw-semibold">#TM-{{ p.booking_id }}</td>
                <td>
                  <div class="fw-medium text-dark">{{ p.name }}</div>
                  <small class="text-muted">{{ p.email }}</small>
                </td>
                <td class="small text-muted">{{ p.phone }}</td>
                <td class="small fw-medium text-dark">{{ p.trek_title }}</td>
                <td class="small text-muted">{{ formatDate(p.start_date) }}</td>
                <td><span class="badge bg-light text-dark border">{{ p.num_trekkers }}</span></td>
                <td>
                  <span class="badge" :class="p.status === 'confirmed' ? 'badge-confirmed' : 'badge-cancelled'">
                    {{ p.status }}
                  </span>
                </td>
                <td class="text-end">
                  <button class="btn btn-sm btn-outline-secondary py-0 px-2" @click="openParticipantDetails(p)">
                    Details
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- TAB 4: NOTIFICATIONS -->
    <div v-else-if="currentTab === 'notifications'">
      <div class="card content-card p-3 p-md-4">
        <h2 class="section-heading mb-1">Operational Alerts &amp; Announcements</h2>
        <p class="text-muted small mb-3">Live field alerts, check-in reminders, and route advisories.</p>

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
            <h2 class="section-heading mb-3">Personal &amp; Contact Details</h2>
            <form @submit.prevent="updateStaffProfile">
              <div class="mb-3">
                <label class="form-label small fw-semibold">Full Name</label>
                <input v-model="staffProfileForm.full_name" type="text" class="form-control form-control-sm" required />
              </div>
              <div class="mb-3">
                <label class="form-label small fw-semibold">Phone Number</label>
                <input v-model="staffProfileForm.phone" type="tel" class="form-control form-control-sm" placeholder="+91 98765 43210" />
              </div>
              <div class="mb-3">
                <label class="form-label small fw-semibold">Email Address (Managed by Admin)</label>
                <input type="email" class="form-control form-control-sm bg-light" :value="user?.email" readonly disabled />
              </div>
              <div class="mb-3">
                <label class="form-label small fw-semibold">Account Role</label>
                <input type="text" class="form-control form-control-sm bg-light" :value="user?.role?.toUpperCase()" readonly disabled />
              </div>
              <button type="submit" class="btn btn-sm btn-primary-custom" :disabled="savingStaffProfile">
                <span v-if="savingStaffProfile" class="spinner-border spinner-border-sm me-1"></span>
                Save Contact Details
              </button>
            </form>
          </div>

          <!-- Change Password Form -->
          <div class="card content-card p-4 mt-4">
            <h2 class="section-heading mb-3">Change Account Password</h2>
            <form @submit.prevent="changeStaffPassword">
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
            <h2 class="section-heading mb-3">Staff Identification</h2>
            <div class="p-3 bg-light rounded-2 border mb-3 small">
              <div class="mb-1"><strong>Staff ID:</strong> #ST-{{ user?.id }}</div>
              <div class="mb-1"><strong>Username:</strong> @{{ user?.username }}</div>
              <div class="mb-1"><strong>Status:</strong> <span class="badge badge-confirmed">ACTIVE GUIDE</span></div>
              <div><strong>Registration:</strong> Admin Managed</div>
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
    <!-- 1. TREK DETAILS & MANAGEMENT MODAL -->
    <div v-if="showTrekDetailsModal" class="modal fade show d-block" style="background: rgba(0,0,0,0.5);" tabindex="-1">
      <div class="modal-dialog modal-dialog-centered modal-lg">
        <div class="modal-content border-0 shadow-sm" style="border-radius: 8px;">
          <div class="modal-header border-bottom">
            <div>
              <h5 class="modal-title fw-semibold text-dark mb-0">{{ activeTrekDetails?.trek_title }}</h5>
              <small class="text-muted">{{ activeTrekDetails?.trek_location }} &middot; {{ activeTrekDetails?.trek_difficulty }}</small>
            </div>
            <button type="button" class="btn-close" @click="showTrekDetailsModal = false"></button>
          </div>
          <div class="modal-body p-3 p-md-4" v-if="activeTrekDetails">
            <!-- Trek Info & Route Guidelines -->
            <div class="row g-3 mb-4">
              <div class="col-md-6">
                <div class="p-3 bg-light rounded-2 border h-100 small">
                  <div class="fw-semibold text-dark mb-2">Expedition Overview</div>
                  <div class="mb-1"><strong>Duration:</strong> {{ activeTrekDetails.trek_duration_days }} Days</div>
                  <div class="mb-1"><strong>Price per Trekker:</strong> ₹{{ activeTrekDetails.trek_price?.toLocaleString('en-IN') }}</div>
                  <div class="mb-1">
                    <strong>Departure Dates:</strong>
                    {{ formatDate(activeTrekDetails.slot?.start_date) }} &mdash; {{ formatDate(activeTrekDetails.slot?.end_date) }}
                  </div>
                  <div class="mb-1"><strong>Assigned Role:</strong> {{ activeTrekDetails.role }}</div>
                  <div>
                    <strong>Trek Status:</strong>
                    <span class="badge ms-1" :class="getStatusBadgeClass(activeTrekDetails.slot?.status)">
                      {{ activeTrekDetails.slot?.status?.toUpperCase() }}
                    </span>
                  </div>
                </div>
              </div>

              <div class="col-md-6">
                <div class="p-3 bg-light rounded-2 border h-100 small">
                  <div class="fw-semibold text-dark mb-2">Trek Instructions &amp; Gear</div>
                  <div class="text-muted mb-1">{{ activeTrekDetails.trek_instructions || 'Standard trekking instructions and participant gear check.' }}</div>
                  <div class="text-muted mt-2"><strong>Location:</strong> {{ activeTrekDetails.trek_location }}</div>
                </div>
              </div>
            </div>

            <div class="mb-4 small">
              <div class="fw-semibold text-dark mb-1">Description &amp; Route Information</div>
              <p class="text-muted mb-0 bg-light p-3 rounded-2 border">{{ activeTrekDetails.trek_description || 'Standard mountain expedition route.' }}</p>
            </div>

            <!-- Management Controls for Staff -->
            <div class="card p-3 bg-light border rounded-2">
              <h6 class="fw-semibold text-dark mb-3">Field Management Controls</h6>
              <div class="row g-3">
                <div class="col-12 col-md-6">
                  <label class="form-label small fw-semibold">Update Available Slots (Capacity)</label>
                  <div class="input-group input-group-sm">
                    <input
                      v-model.number="slotCapacityForm.max_capacity"
                      type="number"
                      :min="activeTrekDetails.slot?.booked_count"
                      class="form-control"
                      placeholder="New capacity"
                    />
                    <button class="btn btn-primary-custom" @click="saveSlotCapacity">
                      Update Slots
                    </button>
                  </div>
                  <small class="text-muted">
                    Booked: {{ activeTrekDetails.slot?.booked_count }}. Cannot fall below current bookings.
                  </small>
                </div>

                <div class="col-12 col-md-6">
                  <label class="form-label small fw-semibold">Update Trek Lifecycle Status</label>
                  <div class="d-flex flex-wrap gap-1">
                    <button
                      class="btn btn-sm btn-outline-secondary"
                      :disabled="activeTrekDetails.slot?.status === 'available'"
                      @click="setTrekStatus('available')"
                    >
                      Open / Available
                    </button>
                    <button
                      class="btn btn-sm btn-outline-secondary"
                      :disabled="activeTrekDetails.slot?.status === 'full'"
                      @click="setTrekStatus('full')"
                    >
                      Close / Full
                    </button>
                    <button
                      class="btn btn-sm btn-outline-secondary text-primary"
                      :disabled="activeTrekDetails.slot?.status === 'started'"
                      @click="setTrekStatus('started')"
                    >
                      Mark Started
                    </button>
                    <button
                      class="btn btn-sm btn-outline-secondary text-success"
                      :disabled="activeTrekDetails.slot?.status === 'completed'"
                      @click="setTrekStatus('completed')"
                    >
                      Mark Completed
                    </button>
                  </div>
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

    <!-- 2. PARTICIPANT ROSTER MODAL WITH ATTENDANCE -->
    <div v-if="showRosterModal" class="modal fade show d-block" style="background: rgba(0,0,0,0.5);" tabindex="-1">
      <div class="modal-dialog modal-dialog-centered modal-lg">
        <div class="modal-content border-0 shadow-sm" style="border-radius: 8px;">
          <div class="modal-header border-bottom">
            <div>
              <h5 class="modal-title fw-semibold text-dark mb-0">Roster: {{ activeRosterTitle }}</h5>
              <small class="text-muted">
                Attendance Check-in: {{ attendedCount }} / {{ rosterParticipants.length }} Present
              </small>
            </div>
            <button type="button" class="btn-close" @click="showRosterModal = false"></button>
          </div>
          <div class="modal-body p-3 p-md-4">
            <div v-if="loadingRoster" class="text-center py-4 text-muted small">
              <div class="spinner-border spinner-border-sm text-success me-2"></div> Loading registered participants...
            </div>
            <div v-else-if="rosterParticipants.length === 0" class="text-center py-4 text-muted small">
              No confirmed trekkers registered for this departure slot yet.
            </div>
            <div v-else class="table-responsive">
              <table class="table table-hover align-middle mb-0 clean-table">
                <thead>
                  <tr>
                    <th>Present</th>
                    <th>Booking ID</th>
                    <th>Trekker Name</th>
                    <th>Email</th>
                    <th>Phone</th>
                    <th>Seats</th>
                    <th>Special Requests</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="p in rosterParticipants" :key="p.booking_id">
                    <td>
                      <input
                        type="checkbox"
                        class="form-check-input"
                        :checked="attendanceMap[p.booking_id]"
                        @change="toggleAttendance(p.booking_id)"
                      />
                    </td>
                    <td class="fw-semibold">#TM-{{ p.booking_id }}</td>
                    <td class="fw-medium text-dark">{{ p.name }}</td>
                    <td class="small">{{ p.email }}</td>
                    <td class="small text-muted">{{ p.phone }}</td>
                    <td><span class="badge bg-light text-dark border">{{ p.num_trekkers }}</span></td>
                    <td class="small text-muted">{{ p.special_requests }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
          <div class="modal-footer border-top d-flex justify-content-between">
            <button class="btn btn-sm btn-outline-secondary" @click="exportRosterCSV">
              <i class="bi bi-download me-1"></i> Export Roster CSV
            </button>
            <button type="button" class="btn btn-sm btn-outline-secondary" @click="showRosterModal = false">Close</button>
          </div>
        </div>
      </div>
    </div>

    <!-- 3. PARTICIPANT DETAILS MODAL -->
    <div v-if="showParticipantDetailsModal" class="modal fade show d-block" style="background: rgba(0,0,0,0.5);" tabindex="-1">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content border-0 shadow-sm" style="border-radius: 8px;">
          <div class="modal-header border-bottom">
            <h5 class="modal-title fw-semibold text-dark">Trekker Booking #TM-{{ selectedParticipant?.booking_id }}</h5>
            <button type="button" class="btn-close" @click="showParticipantDetailsModal = false"></button>
          </div>
          <div class="modal-body" v-if="selectedParticipant">
            <div class="p-3 bg-light rounded-2 border mb-3 small">
              <div class="mb-1"><strong>Name:</strong> {{ selectedParticipant.name }}</div>
              <div class="mb-1"><strong>Email:</strong> {{ selectedParticipant.email }}</div>
              <div class="mb-1"><strong>Phone:</strong> {{ selectedParticipant.phone }}</div>
              <div class="mb-1"><strong>Emergency Contact:</strong> {{ selectedParticipant.emergency_contact }}</div>
              <div class="mb-1"><strong>Trek Expedition:</strong> {{ selectedParticipant.trek_title }}</div>
              <div class="mb-1"><strong>Departure Dates:</strong> {{ formatDate(selectedParticipant.start_date) }} to {{ formatDate(selectedParticipant.end_date) }}</div>
              <div class="mb-1"><strong>Seats Reserved:</strong> {{ selectedParticipant.num_trekkers }} Person(s)</div>
              <div class="mb-1"><strong>Total Paid:</strong> ₹{{ selectedParticipant.total_price?.toLocaleString('en-IN') }}</div>
              <div class="mb-1"><strong>Payment Status:</strong> <span class="badge badge-confirmed">PAID IN FULL</span></div>
              <div>
                <strong>Booking Status:</strong>
                <span class="badge ms-1" :class="selectedParticipant.status === 'confirmed' ? 'badge-confirmed' : 'badge-cancelled'">
                  {{ selectedParticipant.status }}
                </span>
              </div>
            </div>
            <div class="small">
              <strong>Special Medical Requests &amp; Notes:</strong>
              <p class="text-muted mb-0 mt-1 p-2 bg-light rounded-2 border">
                {{ selectedParticipant.special_requests || 'None recorded.' }}
              </p>
            </div>
          </div>
          <div class="modal-footer border-top">
            <button type="button" class="btn btn-sm btn-outline-secondary" @click="showParticipantDetailsModal = false">Close</button>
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

// Staff navigation items specification
const staffNavItems = [
  { id: 'dashboard', label: 'Dashboard', icon: 'bi-grid-1x2' },
  { id: 'my-treks', label: 'My Treks', icon: 'bi-compass' },
  { id: 'participants', label: 'Participants', icon: 'bi-people' },
  { id: 'notifications', label: 'Notifications', icon: 'bi-bell' },
  { id: 'profile', label: 'Profile', icon: 'bi-person-circle' }
]

const currentTitle = computed(() => {
  switch (currentTab.value) {
    case 'my-treks': return 'My Assigned Treks'
    case 'participants': return 'Participant Rosters'
    case 'notifications': return 'Operational Alerts'
    case 'profile': return 'Staff Profile'
    default: return 'Staff Dashboard'
  }
})

const currentDescription = computed(() => {
  switch (currentTab.value) {
    case 'my-treks': return 'Manage available capacity, trek status, and participant rosters.'
    case 'participants': return 'View registered trekkers and participant details for your assigned treks.'
    case 'notifications': return 'Trek reminders, departures within 7 days, and capacity updates.'
    case 'profile': return 'Personal contact details and account password management.'
    default: return 'Overview of assigned treks, registered participants, and slot availability.'
  }
})

// Data state
const assignedBatches = ref([])
const staffStats = ref(null)
const allStaffParticipants = ref([])
const notifications = ref([])
const loading = ref(true)
const loadingParticipants = ref(false)
const actionSuccess = ref('')
const actionError = ref('')

// Modals
const showRosterModal = ref(false)
const loadingRoster = ref(false)
const activeRosterTitle = ref('')
const activeRosterSlotId = ref(null)
const rosterParticipants = ref([])

const showTrekDetailsModal = ref(false)
const activeTrekDetails = ref(null)
const slotCapacityForm = reactive({ max_capacity: 15 })

const showParticipantDetailsModal = ref(false)
const selectedParticipant = ref(null)

// Attendance map (booking_id -> boolean)
const attendanceMap = ref({})

// Search & Filter state for participants
const participantSearchQuery = ref('')
const participantStatusFilter = ref('all')

// Profile form
const staffProfileForm = ref({ full_name: '', phone: '' })
const savingStaffProfile = ref(false)
const passwordForm = reactive({ old_password: '', new_password: '' })
const changingPassword = ref(false)

// Computed helpers
const assignedTreksCount = computed(() => assignedBatches.value.length)
const totalParticipants = computed(() => assignedBatches.value.reduce((sum, b) => sum + (b.slot?.booked_count || 0), 0))
const totalAvailableSlots = computed(() => assignedBatches.value.reduce((sum, b) => sum + (b.slot?.available_seats || 0), 0))
const upcomingTreksCount = computed(() => {
  const today = new Date().toISOString().split('T')[0]
  return assignedBatches.value.filter(b => b.slot?.start_date && b.slot.start_date >= today && b.slot?.status !== 'completed').length
})
const activeTreksCount = computed(() => {
  return assignedBatches.value.filter(b => b.slot?.status === 'started').length
})
const completedTreksCount = computed(() => {
  return assignedBatches.value.filter(b => b.slot?.status === 'completed').length
})

const attendedCount = computed(() => {
  return rosterParticipants.value.filter(p => attendanceMap.value[p.booking_id]).length
})

const filteredStaffParticipants = computed(() => {
  let list = allStaffParticipants.value
  if (participantStatusFilter.value !== 'all') {
    list = list.filter(p => p.status === participantStatusFilter.value)
  }
  if (participantSearchQuery.value.trim()) {
    const q = participantSearchQuery.value.trim().toLowerCase()
    list = list.filter(p =>
      String(p.booking_id).includes(q) ||
      (p.name && p.name.toLowerCase().includes(q)) ||
      (p.email && p.email.toLowerCase().includes(q)) ||
      (p.phone && p.phone.toLowerCase().includes(q)) ||
      (p.trek_title && p.trek_title.toLowerCase().includes(q))
    )
  }
  return list
})

function getDiffBadge(diff) {
  if (diff === 'Easy') return 'badge-easy'
  if (diff === 'Moderate') return 'badge-moderate'
  return 'badge-challenging'
}

function getStatusBadgeClass(status) {
  if (status === 'available' || status === 'open') return 'badge-confirmed'
  if (status === 'started') return 'bg-primary text-white border-0'
  if (status === 'completed') return 'bg-success text-white border-0'
  return 'badge-cancelled'
}

function formatDate(dateStr) {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  return d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

async function fetchAssignedSlots() {
  loading.value = true
  try {
    const res = await api.get('/staff/assigned-slots')
    if (res.data?.success) {
      assignedBatches.value = res.data.data
    }
  } catch (err) {
    actionError.value = 'Failed to load assigned schedule.'
  } finally {
    loading.value = false
  }
}

async function fetchStaffStats() {
  try {
    const res = await api.get('/staff/dashboard-stats')
    if (res.data?.success) {
      staffStats.value = res.data.data
    }
  } catch (err) {
    // optional
  }
}

async function fetchAllParticipants() {
  loadingParticipants.value = true
  try {
    const res = await api.get('/staff/participants')
    if (res.data?.success) {
      allStaffParticipants.value = res.data.data
    }
  } catch (err) {
    // optional
  } finally {
    loadingParticipants.value = false
  }
}

async function fetchNotifications() {
  try {
    const res = await api.get('/staff/notifications')
    if (res.data?.success) {
      notifications.value = res.data.data
    }
  } catch (err) {
    // optional
  }
}

function fetchStaffData() {
  fetchAssignedSlots()
  fetchStaffStats()
  fetchAllParticipants()
  fetchNotifications()
}

function openTrekDetails(batch) {
  activeTrekDetails.value = batch
  slotCapacityForm.max_capacity = batch.slot?.max_capacity || 15
  showTrekDetailsModal.value = true
}

async function saveSlotCapacity() {
  if (!activeTrekDetails.value?.slot?.id) return
  const slotId = activeTrekDetails.value.slot.id
  try {
    const res = await api.put(`/staff/slots/${slotId}/status`, {
      max_capacity: slotCapacityForm.max_capacity
    })
    if (res.data?.success) {
      actionSuccess.value = `Capacity for Slot #${slotId} updated.`
      activeTrekDetails.value.slot = res.data.data
      fetchStaffData()
    }
  } catch (err) {
    actionError.value = err.response?.data?.message || 'Failed to update capacity.'
  }
}

async function setTrekStatus(newStatus) {
  if (!activeTrekDetails.value?.slot?.id) return
  const slotId = activeTrekDetails.value.slot.id
  try {
    const res = await api.put(`/staff/slots/${slotId}/status`, { status: newStatus })
    if (res.data?.success) {
      actionSuccess.value = `Trek marked as ${newStatus}.`
      activeTrekDetails.value.slot = res.data.data
      fetchStaffData()
    }
  } catch (err) {
    actionError.value = err.response?.data?.message || 'Status update failed.'
  }
}

async function viewParticipants(slotId, trekTitle) {
  activeRosterTitle.value = trekTitle
  activeRosterSlotId.value = slotId
  showRosterModal.value = true
  loadingRoster.value = true
  rosterParticipants.value = []
  try {
    const res = await api.get(`/staff/slots/${slotId}/participants`)
    if (res.data?.success) {
      rosterParticipants.value = res.data.participants
    }
  } catch (err) {
    actionError.value = 'Failed to load roster participants.'
  } finally {
    loadingRoster.value = false
  }
}

function toggleAttendance(bookingId) {
  attendanceMap.value[bookingId] = !attendanceMap.value[bookingId]
}

function openParticipantDetails(participant) {
  selectedParticipant.value = participant
  showParticipantDetailsModal.value = true
}

function exportParticipantsCSV() {
  if (filteredStaffParticipants.value.length === 0) return
  const headers = ['Booking ID', 'Trekker Name', 'Email', 'Phone', 'Expedition', 'Start Date', 'Seats', 'Status']
  const rows = filteredStaffParticipants.value.map(p => [
    `#TM-${p.booking_id}`,
    `"${p.name.replace(/"/g, '""')}"`,
    p.email,
    p.phone,
    `"${p.trek_title.replace(/"/g, '""')}"`,
    p.start_date,
    p.num_trekkers,
    p.status
  ])
  const csvContent = 'data:text/csv;charset=utf-8,' + [headers.join(','), ...rows.map(e => e.join(','))].join('\n')
  const encodedUri = encodeURI(csvContent)
  const link = document.createElement('a')
  link.setAttribute('href', encodedUri)
  link.setAttribute('download', `trekmate_assigned_participants_${new Date().toISOString().split('T')[0]}.csv`)
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}

function exportRosterCSV() {
  if (rosterParticipants.value.length === 0) return
  const headers = ['Booking ID', 'Trekker Name', 'Email', 'Phone', 'Seats', 'Attendance', 'Special Requests']
  const rows = rosterParticipants.value.map(p => [
    `#TM-${p.booking_id}`,
    `"${p.name.replace(/"/g, '""')}"`,
    p.email,
    p.phone,
    p.num_trekkers,
    attendanceMap.value[p.booking_id] ? 'Present' : 'Not Checked In',
    `"${(p.special_requests || '').replace(/"/g, '""')}"`
  ])
  const csvContent = 'data:text/csv;charset=utf-8,' + [headers.join(','), ...rows.map(e => e.join(','))].join('\n')
  const encodedUri = encodeURI(csvContent)
  const link = document.createElement('a')
  link.setAttribute('href', encodedUri)
  link.setAttribute('download', `trekmate_batch_roster_${activeRosterSlotId.value}.csv`)
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}

async function updateStaffProfile() {
  savingStaffProfile.value = true
  actionSuccess.value = ''
  actionError.value = ''
  try {
    const res = await api.put('/auth/profile', {
      full_name: staffProfileForm.value.full_name,
      phone: staffProfileForm.value.phone
    })
    if (res.data?.success) {
      actionSuccess.value = 'Contact details updated successfully!'
      if (res.data.user) {
        user.value = res.data.user
        localStorage.setItem('trekmate_user', JSON.stringify(res.data.user))
      }
    }
  } catch (err) {
    actionError.value = err.response?.data?.message || 'Failed to update contact details.'
  } finally {
    savingStaffProfile.value = false
  }
}

async function changeStaffPassword() {
  changingPassword.value = true
  actionSuccess.value = ''
  actionError.value = ''
  try {
    const res = await api.put('/auth/profile', {
      old_password: passwordForm.old_password,
      new_password: passwordForm.new_password
    })
    if (res.data?.success) {
      actionSuccess.value = 'Password changed successfully!'
      passwordForm.old_password = ''
      passwordForm.new_password = ''
    }
  } catch (err) {
    actionError.value = err.response?.data?.message || 'Failed to change password.'
  } finally {
    changingPassword.value = false
  }
}

async function handleLogout() {
  await logout()
  router.push('/login')
}

onMounted(() => {
  fetchStaffData()
  if (user.value) {
    staffProfileForm.value.full_name = user.value.full_name || ''
    staffProfileForm.value.phone = user.value.phone || ''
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