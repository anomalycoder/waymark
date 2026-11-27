<template>
  <footer class="trekmate-custom-footer" aria-label="Footer">
    <!-- Top Mountain & Trekker Silhouette Banner Layer -->
    <div class="footer-silhouette-layer" aria-hidden="true">
      <img
        src="/images/footer-silhouette-white.png"
        alt="Mountain silhouette with trekker"
        class="w-100 footer-silhouette-graphic"
        loading="lazy"
      />
    </div>

    <!-- Dark Forest Ground Area with Floating Sheet -->
    <div class="footer-dark-ground">
      <div class="footer-card-outer">
        <!-- Wide White Footer Card Overlapping the Silhouette Hill (Flush to bottom, rounded top) -->
        <div class="footer-white-card">
          <!-- 3 Clean Columns: Brand Logo, Exactly 2-3 Links, Non-working Mail Thing -->
          <div class="row g-4 g-lg-5 mb-4 align-items-start">
            <!-- Col 1: Brand & Bio -->
            <div class="col-12 col-md-5 col-lg-5">
              <div class="d-flex align-items-center mb-2">
                <svg
                  class="me-2 flex-shrink-0"
                  width="26"
                  height="26"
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
                <span class="footer-brand-title">WAYMARK</span>
              </div>
              <p class="footer-brand-subtext mb-3">
                Handcrafted Himalayan expeditions &amp; untamed trails for nature lovers. Certified native guides with zero-trace Leave No Trace philosophy.
              </p>
              <div class="small text-muted d-flex align-items-center">
                <i class="bi bi-geo-alt-fill text-success me-1"></i>
                <span>Manali &bull; Sankri &bull; Leh</span>
              </div>
            </div>

            <!-- Col 2: Only 2 - 3 Clean Links (As explicitly requested) -->
            <div class="col-6 col-md-3 col-lg-3 offset-lg-0">
              <div class="footer-col-heading mb-3">EXPLORE</div>
              <ul class="list-unstyled mb-0 d-flex flex-column gap-2">
                <li>
                  <router-link to="/explore" class="footer-clean-link">Treks &amp; Trails</router-link>
                </li>
                <li>
                  <a href="#about" class="footer-clean-link">About Us</a>
                </li>
                <li>
                  <router-link to="/login" class="footer-clean-link footer-clean-link-accent">Sign In</router-link>
                </li>
              </ul>
            </div>

            <!-- Col 3: Mountain Dispatch (Non-working mail thing) -->
            <div class="col-12 col-md-4 col-lg-4">
              <div class="footer-col-heading mb-3">MOUNTAIN DISPATCH</div>
              <p class="footer-dispatch-subtext mb-3">
                Receive seasonal trail opening alerts, weather advisories, and high-altitude route notes.
              </p>
              <form @submit.prevent class="d-flex gap-2 mb-2">
                <input
                  type="email"
                  class="form-control footer-email-input"
                  placeholder="your.email@example.com"
                  readonly
                />
                <button type="button" class="btn footer-email-btn" disabled>
                  <span>Subscribe</span>
                </button>
              </form>
              <small class="footer-email-note text-muted d-block">
                Non-working demonstration newsletter field.
              </small>
            </div>
          </div>

          <!-- Bottom Divider & Rights Reserved -->
          <div class="footer-bottom-row pt-3 border-top d-flex flex-column flex-sm-row justify-content-between align-items-center gap-2">
            <span class="footer-copyright-text">
              &copy; 2026 Waymark Expeditions. All rights reserved.
            </span>
            <span class="footer-tagline-text text-muted small">
              Crafted with reverence for the high mountains.
            </span>
          </div>
        </div>
      </div>
    </div>
  </footer>
</template>

<script setup>
// TrekMate Minimal Clean Footer (Few Links, Exactly 2-3 links, Non-working mail thing)
</script>

<style scoped>
/* Strictly No Animations */
*,
*::before,
*::after {
  animation: none !important;
  transition: none !important;
}

.trekmate-custom-footer {
  background-color: #FFFFFF;
  position: relative;
  overflow: hidden;
  display: block;
}

/* Top silhouette image layer - White Sky Background */
.footer-silhouette-layer {
  width: 100%;
  background-color: #FFFFFF;
  line-height: 0;
  display: block;
  margin-bottom: -1px;
}

.footer-silhouette-graphic {
  width: 100%;
  max-width: 100%;
  height: auto;
  display: block;
}

/* Dark forest ground below the silhouette */
.footer-dark-ground {
  background-color: #022819; /* Exact dark forest green matching silhouette */
  padding-bottom: 0 !important; /* Flat flush bottom, exactly like reference */
  margin-top: -1px;
}

/* Outer container providing horizontal frame of dark green */
.footer-card-outer {
  max-width: 1320px;
  margin: 0 auto;
  padding: 0 1.5rem;
}

/* Wide White Card Overlapping the Dark Hill (Flush to bottom, rounded top) */
.footer-white-card {
  background-color: #FFFFFF;
  border-top-left-radius: 28px;
  border-top-right-radius: 28px;
  border-bottom-left-radius: 0;
  border-bottom-right-radius: 0;
  padding: 3.5rem 3.5rem 2rem 3.5rem;
  box-shadow: 0 -10px 40px rgba(0, 0, 0, 0.25);
  margin-top: -140px; /* Pulls card up into the dark silhouette hill below the ridge */
  position: relative;
  z-index: 2;
}

.footer-brand-title {
  font-family: var(--font-main, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif);
  font-size: 1.25rem;
  font-weight: 700;
  letter-spacing: 0.12em;
  color: #022819;
}

.footer-brand-subtext {
  font-family: var(--font-main, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif);
  font-size: 0.88rem;
  line-height: 1.6;
  color: #55635b;
}

.footer-col-heading {
  font-family: var(--font-main, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif);
  font-size: 0.85rem;
  font-weight: 700;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: #022819;
}

.footer-clean-link {
  font-family: var(--font-main, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif);
  font-size: 0.95rem;
  font-weight: 500;
  color: #3f4e45;
  text-decoration: none;
}

.footer-clean-link:hover {
  color: #022819;
  text-decoration: underline;
}

.footer-clean-link-accent {
  font-weight: 700;
  color: #022819;
}

.footer-dispatch-subtext {
  font-size: 0.86rem;
  line-height: 1.5;
  color: #55635b;
}

.footer-email-input {
  background-color: #F8F7F4;
  border: 1.5px solid #EAE6DF;
  border-radius: 4px;
  font-size: 0.88rem;
  padding: 0.55rem 0.95rem;
  color: #202522;
}

.footer-email-input:focus {
  background-color: #FFFFFF;
  border-color: #022819;
  box-shadow: none;
}

.footer-email-btn {
  background-color: var(--color-leaf-btn, #BDEE32);
  border: 1.5px solid #82CD26;
  border-radius: 4px;
  font-weight: 600;
  font-size: 0.88rem;
  padding: 0.55rem 1.15rem;
  color: #121e06;
  white-space: nowrap;
  opacity: 0.9;
  cursor: default;
}

.footer-email-note {
  font-size: 0.74rem;
  color: #8c9890;
}

.footer-bottom-row {
  border-top-color: #EAE6DF !important;
}

.footer-copyright-text {
  font-family: var(--font-main, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif);
  font-size: 0.85rem;
  color: #55635b;
}

@media (max-width: 991.98px) {
  .footer-white-card {
    padding: 2.5rem 2rem 1.75rem 2rem;
    margin-top: -80px;
    border-top-left-radius: 20px;
    border-top-right-radius: 20px;
  }
}

@media (max-width: 575.98px) {
  .footer-white-card {
    padding: 2rem 1.25rem 1.5rem 1.25rem;
    margin-top: -45px;
    border-top-left-radius: 16px;
    border-top-right-radius: 16px;
  }
  .footer-card-outer {
    padding: 0 0.75rem;
  }
}
</style>
