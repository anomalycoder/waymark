<template>
  <div class="landing-page">
    <!-- ================================================================= -->
    <!-- SECTION 1: HERO - CLEAN OUTDOOR ADVENTURE COMPOSITION            -->
    <!-- ================================================================= -->
    <section class="hero-section" aria-label="Hero">
      <!-- Background Image & Subtle Vignette -->
      <div class="hero-bg-layer" aria-hidden="true"></div>

      <!-- Main Hero Content (Left-Aligned, Balanced Proportions) -->
      <div class="container-fluid px-4 px-md-5 hero-content-container">
        <div class="row align-items-center">
          <div class="col-12 col-md-10 col-lg-8 col-xl-7 text-start hero-text-col">
            <!-- Eyebrow text: 2 words, color matching right-side editorial text -->
            <div class="mb-3">
              <span class="hero-eyebrow">
                HANDPICKED TREKS
              </span>
            </div>

            <!-- Two-Line Headline: Line 1 White, Line 2 Warm White -->
            <h1 class="hero-headline">
              <span class="headline-line headline-first">Explore Untamed Trails.</span>
              <span class="headline-line headline-second">Discover the wild.</span>
            </h1>

            <!-- Description: Dim Warm White -->
            <p class="hero-description mb-4">
              Leave the paved roads behind. Discover silent alpine ridgelines,
              moss-draped pine trails, and authentic mountain expeditions.
            </p>

            <!-- Dark Green Explore Action Button (Links to /signup) -->
            <div class="hero-action-wrapper">
              <router-link to="/signup" class="btn btn-hero-signin">
                <span>Explore</span>
                <i class="bi bi-arrow-right ms-2"></i>
              </router-link>
            </div>
          </div>
        </div>
      </div>

      <!-- Center Bottom Scroll Indicator (Static - no animation) -->
      <a href="#destinations" class="hero-scroll-down text-decoration-none" aria-label="Scroll to destinations">
        <span class="scroll-label">SCROLL</span>
        <i class="bi bi-chevron-down scroll-chevron" aria-hidden="true"></i>
      </a>

      <!-- Right-side Minimalist Vertical Editorial Text (No Icons) -->
      <aside class="hero-right-editorial d-none d-lg-flex" aria-label="Expedition Tag">
        <span class="hero-right-text">EXPEDITIONS &amp; UNTAMED TRAILS • EST. 2026</span>
      </aside>
    </section>

    <!-- ================================================================= -->
    <!-- SECTION 2: DESTINATIONS / FIND YOUR TRAIL                        -->
    <!-- ================================================================= -->
    <section id="destinations" class="destinations-section py-5">
      <div class="container-fluid px-4 px-md-5 py-4 py-lg-5">
        <!-- Section Header -->
        <div class="mb-5 pb-3 section-header-border">
          <span class="destinations-eyebrow d-inline-block mb-2">CURATED TRAILS</span>
          <h2 class="section-title mb-0">Find your next trail.</h2>
        </div>

        <!-- 6 Uniform Cards Grid: 3 in a Row, Same Width & Height, Static, No Link, Grounded Subtext -->
        <div class="row g-4 g-lg-4">
          <div
            v-for="dest in featuredDestinations"
            :key="dest.id"
            class="col-12 col-md-6 col-lg-4"
          >
            <div class="destination-card h-100">
              <div class="destination-img-wrapper">
                <img
                  :src="dest.image"
                  :alt="dest.alt"
                  class="w-100 h-100 object-fit-cover"
                  loading="lazy"
                />
              </div>
              <div class="pt-3 pb-1">
                <h3 class="destination-name mb-2">{{ dest.name }}</h3>
                <p class="destination-subtext mb-0">{{ dest.subtext }}</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- ================================================================= -->
    <!-- SECTION 3: ABOUT US                                              -->
    <!-- ================================================================= -->
    <section id="about" class="about-section py-5">
      <div class="container-fluid px-4 px-md-5 py-4 py-lg-5">
        <div class="row align-items-center g-5">
          <div class="col-12 col-lg-6">
            <span class="about-eyebrow d-inline-block mb-2">ABOUT WAYMARK</span>
            <h2 class="about-title mb-3">Born from the silence of the high mountains.</h2>
            <p class="about-desc mb-4">
              Founded by native Himalayan guides, Waymark crafts intimate, respectful mountain expeditions. We lead small groups with certified local experts, cook fresh campsite meals, and strictly honor a zero-waste Leave No Trace philosophy.
            </p>

            <div class="row g-4 mt-2">
              <div class="col-6 col-sm-4">
                <div class="stat-num">100%</div>
                <div class="stat-label">Local Native Guides</div>
              </div>
              <div class="col-6 col-sm-4">
                <div class="stat-num">&le; 12</div>
                <div class="stat-label">Max Group Size</div>
              </div>
              <div class="col-6 col-sm-4">
                <div class="stat-num">0%</div>
                <div class="stat-label">Trail Waste Left</div>
              </div>
            </div>
          </div>

          <div class="col-12 col-lg-6">
            <div class="about-image-wrapper">
              <img
                src="/images/statement.jpg"
                alt="Trekkers on a high alpine ridge"
                class="w-100 h-100 object-fit-cover"
                loading="lazy"
              />
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- ================================================================= -->
    <!-- SECTION 4: REVIEWS                                               -->
    <!-- ================================================================= -->
    <section id="reviews" class="reviews-section py-5">
      <div class="container-fluid px-4 px-md-5 py-4 py-lg-5">
        <!-- Center-Aligned Header for Trekker Experiences -->
        <div class="text-center mb-5 pb-2">
          <span class="reviews-eyebrow d-inline-block mb-2">TREKKER EXPERIENCES</span>
          <h2 class="reviews-title mb-0">What our explorers say.</h2>
        </div>

        <div class="row g-4">
          <div class="col-12 col-md-4" v-for="review in reviews" :key="review.id">
            <div class="review-card h-100 p-4">
              <div class="review-stars mb-3">
                <i class="bi bi-star-fill text-warning me-1" v-for="n in 5" :key="n"></i>
              </div>
              <p class="review-text mb-4">
                &ldquo;{{ review.comment }}&rdquo;
              </p>
              <div class="d-flex align-items-center mt-auto">
                <div class="review-avatar me-3">
                  {{ review.avatar }}
                </div>
                <div>
                  <h4 class="review-author mb-0">{{ review.author }}</h4>
                  <span class="review-trek text-muted small">{{ review.trek }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
const featuredDestinations = [
  {
    id: 1,
    name: 'Himalayan Trails',
    image: '/images/himalaya.jpg',
    alt: 'Himalayan alpine ridgelines',
    subtext: 'High-altitude ridgelines, snowfields, and ancient mountain passes.'
  },
  {
    id: 2,
    name: 'Western Ghats',
    image: '/images/ghats.jpg',
    alt: 'Western Ghats misty mountain ranges',
    subtext: 'Misty green valleys, rain-soaked cliffs, and dense tropical canopies.'
  },
  {
    id: 3,
    name: 'Valley Expeditions',
    image: '/images/valley.jpg',
    alt: 'Valley river expeditions',
    subtext: 'Glacial rivers, wildflower meadows, and serene backcountry campsites.'
  },
  {
    id: 4,
    name: 'Pine Ridge Trails',
    image: '/images/ridge.jpg',
    alt: 'Pine ridge alpine trails',
    subtext: 'Fragrant pine ridges, sunrise views, and quiet forest pathways.'
  },
  {
    id: 5,
    name: 'High Mountain Passes',
    image: '/images/pass.jpg',
    alt: 'High mountain glacial passes',
    subtext: 'Remote crossover passes and rugged rocky ascents above the tree line.'
  },
  {
    id: 6,
    name: 'Alpine Lakes',
    image: '/images/lakes.jpg',
    alt: 'Pristine alpine lakes',
    subtext: 'Clear turquoise glacial tarns tucked between towering Himalayan peaks.'
  }
]

const reviews = [
  {
    id: 1,
    author: 'Aarav Mehta',
    trek: 'Hampta Pass Expedition',
    avatar: 'AM',
    comment: 'The transition from the green valley of Kullu to the stark desert of Spiti was breathtaking. The safety briefings and local campsite knowledge of the Waymark guides were unmatched.'
  },
  {
    id: 2,
    author: 'Priya Sharma',
    trek: 'Kedarkantha Winter Summit',
    avatar: 'PS',
    comment: 'My first winter snow trek. The small group size made everyone feel like family. Reaching the summit at sunrise with hot tea was an experience I will never forget.'
  },
  {
    id: 3,
    author: 'Rohan Nair',
    trek: 'Kashmir Great Lakes',
    avatar: 'RN',
    comment: 'Six alpine lakes in seven days. The pace was measured, the Leave-No-Trace ethos was real, and the mountain camaraderie was something I will cherish for years.'
  }
]
</script>

<style scoped>
.landing-page {
  background-color: var(--trek-black);
  color: var(--trek-cream);
  overflow-x: hidden;
}

/* ==========================================================================
   HERO SECTION
   ========================================================================== */
.hero-section {
  position: relative;
  width: 100%;
  min-height: 100vh;
  min-height: 100dvh;
  display: flex;
  align-items: center;
  overflow: hidden;
  padding-top: 5.5rem;
  padding-bottom: 3.5rem;
}

/* Background Image Layer (Subtle, balanced horizontal position) */
.hero-bg-layer {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-image:
    linear-gradient(90deg, rgba(3, 8, 5, 0.88) 0%, rgba(3, 8, 5, 0.55) 36%, rgba(3, 8, 5, 0.04) 64%, rgba(3, 8, 5, 0.25) 100%),
    linear-gradient(0deg, rgba(3, 8, 5, 0.35) 0%, transparent 12%),
    url('/hero-bg.jpg');
  background-size: cover;
  background-position: calc(50% + 15px) center; /* Adjusted subtly back to the left */
  background-repeat: no-repeat;
  filter: brightness(1.08) contrast(1.04);
  z-index: 1;
}

.hero-content-container {
  position: relative;
  z-index: 2;
  width: 100%;
}

.hero-text-col {
  max-width: 820px;
  padding-left: clamp(1rem, 3.5vw, 4rem); /* Move hero text slightly right */
  transform: translateY(-28px); /* Move left side text slightly up */
}

/* Eyebrow: Short compact font, light tone with increased transparency */
.hero-eyebrow {
  font-family: var(--font-main);
  font-size: 0.71rem; /* Short compact font like right-side text */
  font-weight: 500; /* Refined weight */
  letter-spacing: 0.22em; /* Same tracking as right-side text */
  color: var(--color-leaf-vivid) !important; /* Lighter tone (#E1F7A0) */
  opacity: 0.62; /* Increased transparency for light, soft contrast */
  text-transform: uppercase;
  display: inline-block;
}

/* Clean, Modern Sans-Serif Headline: strictly 2 lines with balanced gap */
.hero-headline {
  font-family: var(--font-main);
  font-size: clamp(2.55rem, 3.9vw, 3.85rem); /* Sizing */
  font-weight: 400;
  line-height: 1.22;
  letter-spacing: -0.015em;
  margin-top: 0;
  margin-bottom: 1.15rem; /* Reduced gap between heading and subheading very little */
  text-shadow: 0 3px 20px rgba(0, 0, 0, 0.6);
}

.headline-line {
  display: block;
}

@media (min-width: 768px) {
  .headline-line {
    white-space: nowrap; /* Strictly two lines on desktop & tablet */
  }
}

.headline-line:not(:last-child) {
  margin-bottom: 0.5rem; /* Reduced gap between the two heading lines */
}

/* First line: Crisp Pure White */
.headline-first {
  color: #FFFFFF;
}

/* Second line: Radiant sunlit alpine grass (calibrated balance #D8F584) */
.headline-second {
  color: var(--color-leaf-vivid); /* #D8F584 - balanced meadow tone */
  text-shadow: 0 2px 18px rgba(216, 245, 132, 0.3);
}

/* Description paragraph (Subheading): Dim Warm White */
.hero-description {
  font-family: var(--font-main);
  font-size: 0.95rem;
  line-height: 1.65;
  color: rgba(247, 246, 242, 0.62); /* Dim Warm White */
  max-width: 460px;
  font-weight: 400;
}

/* Explore Action Button: moved down */
.hero-action-wrapper {
  display: flex;
  align-items: center;
  margin-top: 2.35rem; /* Moved button down */
}

.btn-hero-signin {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-family: var(--font-main);
  font-size: 0.9rem;
  font-weight: 600;
  letter-spacing: 0.03em;
  text-transform: none; /* First letter capital Explore */
  color: #121e06; /* Deep forest charcoal ink for sharp legibility on alpine grass */
  background-color: var(--color-leaf-btn); /* #BDEE32 - sunlit alpine grass neon */
  border: 1.5px solid var(--color-leaf-btn);
  padding: 0.65rem 1.95rem;
  border-radius: 9999px;
  text-decoration: none;
  transition: background-color 0.2s ease, border-color 0.2s ease, transform 0.2s ease;
  box-shadow: 0 4px 18px rgba(189, 238, 50, 0.35);
}

.btn-hero-signin:hover,
.btn-hero-signin:focus {
  background-color: var(--color-leaf-btn-hover);
  border-color: var(--color-leaf-btn-hover);
  color: #060c02;
}

/* Center Bottom Scroll Indicator - Static (No Animations) */
.hero-scroll-down {
  position: absolute;
  bottom: 2.2rem;
  left: 50%;
  transform: translateX(-50%);
  z-index: 10;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.35rem;
  color: var(--color-soft-sage);
  opacity: 0.8;
  transition: color 0.2s ease;
  cursor: pointer;
}

.hero-scroll-down:hover {
  color: var(--color-forest-sage);
  opacity: 1;
}

.scroll-label {
  font-family: var(--font-main);
  font-size: 0.68rem;
  font-weight: 600;
  letter-spacing: 0.26em;
  text-transform: uppercase;
}

.scroll-chevron {
  font-size: 0.88rem;
}

/* Forest Sage Action Button for Statement Section */
.btn-hero-ref {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-family: var(--font-main);
  font-size: 0.78rem;
  font-weight: 700;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: #FFFFFF;
  background-color: var(--color-forest-sage);
  border: none;
  padding: 0.85rem 1.95rem;
  border-radius: 4px;
  text-decoration: none;
  transition: all 0.2s ease;
  box-shadow: 0 4px 15px rgba(97, 121, 106, 0.25);
}

.btn-hero-ref:hover,
.btn-hero-ref:focus {
  background-color: var(--color-forest-hover);
  color: #FFFFFF;
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(97, 121, 106, 0.35);
}

/* Right-side Minimalist Vertical Editorial Text */
.hero-right-editorial {
  position: absolute;
  right: 2.25rem;
  top: 50%;
  transform: translateY(-50%);
  z-index: 10;
}

.hero-right-text {
  font-size: 0.72rem;
  font-weight: 500;
  letter-spacing: 0.22em;
  color: var(--color-leaf-vivid) !important; /* Lighter tone (#E1F7A0) */
  opacity: 0.55; /* Increased transparency for gentle contrast */
  writing-mode: vertical-rl;
  transform: rotate(180deg);
  text-transform: uppercase;
  user-select: none;
}

/* ==========================================================================
   SECTION 2: DESTINATIONS - WARM PAPER THEME (#F7F6F2, Ink, White Cards, Stone Borders)
   ========================================================================== */
.destinations-section {
  background-color: var(--color-paper);
  position: relative;
  z-index: 2;
  border-top: 1px solid var(--color-stone);
}

.section-header-border {
  border-bottom: 1px solid var(--color-stone);
}

.destinations-eyebrow {
  font-family: var(--font-main);
  font-size: 0.72rem;
  font-weight: 600;
  letter-spacing: 0.22em;
  color: #1b4421;
  text-transform: uppercase;
}

.section-eyebrow {
  font-size: 0.76rem;
  font-weight: 700;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  display: inline-block;
}

.section-title,
.about-title,
.reviews-title {
  font-family: var(--font-main);
  font-size: clamp(2.1rem, 3.8vw, 3.2rem);
  font-weight: 400; /* Same sleek, refined font weight as hero headline */
  line-height: 1.22;
  letter-spacing: -0.015em;
  color: var(--color-ink);
}

.destination-card {
  background-color: var(--color-white);
  border: 1.5px solid #EAE6DF; /* Warm stone white border */
  border-radius: 8px;
  padding: 0.85rem;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.04);
  transition: none; /* No animation */
}

.destination-card:hover {
  border-color: #DDD8CE;
  /* Static - no animation or transform */
}

.destination-img-wrapper {
  width: 100%;
  height: 270px; /* Same uniform height for all 6 cards */
  border-radius: 6px;
  overflow: hidden;
  background-color: var(--color-stone);
}

.destination-img-wrapper img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.destination-name {
  font-family: var(--font-main);
  font-size: 1.25rem;
  font-weight: 600;
  letter-spacing: -0.01em;
  color: var(--color-ink);
}

.destination-subtext {
  font-size: 0.86rem;
  line-height: 1.5;
  color: #56645b;
}

/* ==========================================================================
   SECTION 3: ABOUT US
   ========================================================================== */
.about-section {
  background-color: var(--color-paper);
  border-top: 1px solid var(--color-stone);
  color: var(--color-ink);
}

.about-eyebrow {
  font-family: var(--font-main);
  font-size: 0.72rem;
  font-weight: 600;
  letter-spacing: 0.22em;
  color: #1b4421;
  text-transform: uppercase;
}

.about-desc {
  font-size: 1.05rem;
  line-height: 1.7;
  color: #3b4640;
}

.stat-num {
  font-size: 2.1rem;
  font-weight: 700;
  color: var(--color-ink);
  letter-spacing: -0.02em;
  line-height: 1.1;
}

.stat-label {
  font-size: 0.82rem;
  font-weight: 500;
  color: #56645b;
  margin-top: 0.25rem;
}

.about-image-wrapper {
  width: 100%;
  height: 440px;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 8px 30px rgba(32, 37, 34, 0.08);
}

/* ==========================================================================
   SECTION 4: REVIEWS
   ========================================================================== */
.reviews-section {
  background-color: #FFFFFF;
  border-top: 1px solid var(--color-stone);
  color: var(--color-ink);
}

.reviews-eyebrow {
  font-family: var(--font-main);
  font-size: 0.72rem;
  font-weight: 600;
  letter-spacing: 0.22em;
  color: #1b4421;
  text-transform: uppercase;
}

.review-card {
  background-color: var(--color-white);
  border: 1.5px solid #EAE6DF; /* Warm stone white border */
  border-radius: 10px;
  display: flex;
  flex-direction: column;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.04);
  transition: none; /* No animation */
}

.review-text {
  font-size: 0.95rem;
  line-height: 1.65;
  color: #38433d;
  font-style: italic;
  flex-grow: 1;
}

.review-avatar {
  width: 42px;
  height: 42px;
  border-radius: 50%;
  background-color: #E0EBD6;
  color: #1a441e;
  font-weight: 700;
  font-size: 0.88rem;
  display: flex;
  align-items: center;
  justify-content: center;
}

.review-author {
  font-size: 0.98rem;
  font-weight: 600;
  color: var(--color-ink);
}

.review-trek {
  font-size: 0.82rem;
}

/* ==========================================================================
   RESPONSIVE ADJUSTMENTS
   ========================================================================== */
@media (max-width: 991.98px) {
  .hero-section {
    padding-top: 6rem;
    padding-bottom: 3.5rem;
  }

  .hero-bg-layer {
    background-position: 55% center;
  }

  .about-image-wrapper {
    height: 340px;
  }
}

@media (max-width: 575.98px) {
  .hero-section {
    padding-top: 5rem;
  }

  .hero-headline {
    font-size: 2.25rem;
  }

  .destination-img-wrapper {
    height: 220px;
  }
}
</style>
