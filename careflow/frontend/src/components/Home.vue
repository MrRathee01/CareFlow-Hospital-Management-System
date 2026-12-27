<template>
  <div class="careflow-landing">
    <!-- Top Navigation -->
    <header class="landing-nav">
      <div class="container-xl d-flex align-items-center justify-content-between py-3">
        <router-link to="/" class="brand-logo text-decoration-none">
          <span class="brand-mark">🏥</span>
          <span class="brand-text">CareFlow</span>
          <span class="brand-tag">HMS</span>
        </router-link>

        <nav class="d-none d-md-flex align-items-center gap-4 nav-links">
          <a href="#features" class="nav-anchor">Features</a>
          <a href="#portals" class="nav-anchor">Portals</a>
        </nav>

        <div class="d-flex align-items-center gap-2">
          <router-link to="/login" class="btn btn-nav-ghost">Sign In</router-link>
          <router-link to="/register" class="btn btn-nav-primary">Get Started</router-link>
        </div>
      </div>
    </header>

    <!-- Hero Section -->
    <section class="hero-section">
      <div class="container-xl">
        <div class="row align-items-center g-5">
          <div class="col-lg-6">
            <div class="hero-badge">
              <span class="pulse-dot"></span>
              CareFlow · Clinical Scheduling &amp; Records Platform
            </div>

            <h1 class="hero-title mt-3">
              CareFlow<br />
              <span class="hero-accent">Hospital Operations,</span><br />
              Simplified.
            </h1>

            <p class="hero-subtitle mt-3">
              One unified platform for doctors, patients, and hospital admins — featuring conflict-free slot booking, digital treatment histories, and automated reminders &amp; reports.
            </p>

            <div class="d-flex flex-wrap gap-3 mt-4">
              <router-link to="/register" class="btn btn-hero-primary">
                Book an Appointment →
              </router-link>
              <router-link to="/login" class="btn btn-hero-outline">
                Staff &amp; Patient Sign In
              </router-link>
            </div>

            <!-- Key Platform Highlights -->
            <div class="metrics-strip mt-5">
              <div class="metric-item">
                <div class="metric-value">3 Portals</div>
                <div class="metric-label">Admin · Doctor · Patient</div>
              </div>
              <div class="metric-divider"></div>
              <div class="metric-item">
                <div class="metric-value">Zero Overlaps</div>
                <div class="metric-label">DB-Enforced Slot Locking</div>
              </div>
              <div class="metric-divider"></div>
              <div class="metric-item">
                <div class="metric-value">Async Jobs</div>
                <div class="metric-label">Reminders &amp; CSV Exports</div>
              </div>
            </div>
          </div>

          <div class="col-lg-6">
            <div class="hero-visual-card">
              <img
                src="../assets/hero_healthcare_team.png"
                alt="CareFlow Medical Team"
                class="hero-image img-fluid"
              />
              <div class="visual-caption">
                <div>
                  <strong>CareFlow Clinical Suite</strong>
                  <span>Real-time availability, treatment tracking &amp; exports</span>
                </div>
                <span class="status-pill">Live</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Role Portals -->
    <section id="portals" class="portals-section">
      <div class="container-xl">
        <div class="text-center mb-5">
          <span class="section-eyebrow">BUILT FOR EVERY ROLE</span>
          <h2 class="section-heading mt-2">Dedicated Portals in CareFlow</h2>
        </div>

        <div class="row g-4">
          <div class="col-md-4">
            <div class="portal-card">
              <div class="portal-icon admin">🛡️</div>
              <h3>Admin Portal</h3>
              <p>Onboard doctors, organize departments, monitor hospital appointment stats, and manage user access.</p>
            </div>
          </div>
          <div class="col-md-4">
            <div class="portal-card">
              <div class="portal-icon doctor">🩺</div>
              <h3>Doctor Portal</h3>
              <p>Publish 7-day availability windows, manage daily queues, and record diagnoses &amp; prescriptions.</p>
            </div>
          </div>
          <div class="col-md-4">
            <div class="portal-card">
              <div class="portal-icon patient">🧑‍⚕️</div>
              <h3>Patient Portal</h3>
              <p>Search specialists by department, book or reschedule slots instantly, and export treatment history as CSV.</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Core Features -->
    <section id="features" class="features-section">
      <div class="container-xl">
        <div class="text-center mb-5">
          <span class="section-eyebrow">WHY CAREFLOW</span>
          <h2 class="section-heading mt-2">Engineered for Reliability</h2>
        </div>

        <div class="row g-4">
          <div class="col-md-4">
            <div class="feature-card">
              <div class="feature-icon">📅</div>
              <h3>Conflict-Free Scheduling</h3>
              <p>Database-level unique constraints guarantee two patients can never book the same doctor time slot concurrently.</p>
            </div>
          </div>
          <div class="col-md-4">
            <div class="feature-card">
              <div class="feature-icon">📋</div>
              <h3>Electronic Health Records</h3>
              <p>Structured visit notes, prescriptions, and follow-up dates stay linked to every completed appointment.</p>
            </div>
          </div>
          <div class="col-md-4">
            <div class="feature-card">
              <div class="feature-icon">⚡</div>
              <h3>Automated Workflows</h3>
              <p>Celery &amp; Redis power daily appointment reminders, monthly doctor activity reports, and async CSV exports.</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Footer -->
    <footer class="landing-footer">
      <div class="container-xl d-flex flex-column flex-sm-row justify-content-between align-items-center gap-2">
        <div class="fw-semibold text-dark">🏥 CareFlow HMS</div>
        <div class="text-muted small">Role-Based Hospital Management &amp; Scheduling Platform</div>
      </div>
    </footer>
  </div>
</template>

<script setup lang="ts">
// CareFlow landing page
</script>

<style scoped>
.careflow-landing {
  background: #f8fafc;
  color: #0f172a;
  min-height: 100vh;
  overflow-x: hidden;
}

/* Navbar */
.landing-nav {
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid #e2e8f0;
  position: sticky;
  top: 0;
  z-index: 20;
}

.brand-logo {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
}

.brand-mark {
  font-size: 1.5rem;
}

.brand-text {
  font-size: 1.35rem;
  font-weight: 800;
  color: #0f172a;
  letter-spacing: -0.03em;
}

.brand-tag {
  font-size: 0.7rem;
  font-weight: 700;
  background: #dbeafe;
  color: #1d4ed8;
  padding: 0.15rem 0.45rem;
  border-radius: 6px;
  letter-spacing: 0.04em;
}

.nav-anchor {
  color: #475569;
  font-weight: 500;
  text-decoration: none;
  font-size: 0.95rem;
  transition: color 0.2s;
}

.nav-anchor:hover {
  color: #2563eb;
}

.btn-nav-ghost {
  color: #334155;
  font-weight: 600;
  padding: 0.45rem 1rem;
  border-radius: 999px;
}

.btn-nav-ghost:hover {
  background: #f1f5f9;
}

.btn-nav-primary {
  background: #2563eb;
  color: #fff;
  font-weight: 600;
  padding: 0.45rem 1.2rem;
  border-radius: 999px;
}

.btn-nav-primary:hover {
  background: #1d4ed8;
  color: #fff;
}

/* Hero */
.hero-section {
  padding: 4rem 0 4.5rem;
  background: radial-gradient(circle at top right, #eff6ff 0%, #f8fafc 55%);
}

.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  background: #eff6ff;
  border: 1px solid #bfdbfe;
  color: #1e40af;
  font-size: 0.82rem;
  font-weight: 600;
  padding: 0.35rem 0.85rem;
  border-radius: 999px;
}

.pulse-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #16a34a;
}

.hero-title {
  font-size: clamp(2.4rem, 5vw, 3.85rem);
  font-weight: 800;
  line-height: 1.08;
  letter-spacing: -0.04em;
  color: #0f172a;
}

.hero-accent {
  background: linear-gradient(135deg, #2563eb 0%, #7c3aed 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.hero-subtitle {
  font-size: 1.1rem;
  line-height: 1.7;
  color: #475569;
  max-width: 540px;
}

.btn-hero-primary {
  background: #2563eb;
  color: #fff;
  font-weight: 600;
  padding: 0.85rem 1.75rem;
  border-radius: 999px;
  box-shadow: 0 10px 24px -8px rgba(37, 99, 235, 0.55);
  transition: transform 0.2s, background-color 0.2s;
}

.btn-hero-primary:hover {
  background: #1d4ed8;
  color: #fff;
  transform: translateY(-2px);
}

.btn-hero-outline {
  background: #fff;
  color: #334155;
  border: 1.5px solid #cbd5e1;
  font-weight: 600;
  padding: 0.85rem 1.5rem;
  border-radius: 999px;
  transition: border-color 0.2s, background-color 0.2s;
}

.btn-hero-outline:hover {
  border-color: #94a3b8;
  background: #f8fafc;
}

.metrics-strip {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 1.25rem;
  padding: 1rem 1.25rem;
  background: #fff;
  border: 1px solid #e2e8f0;
  border-radius: 16px;
  box-shadow: 0 4px 16px -6px rgba(15, 23, 42, 0.06);
}

.metric-value {
  font-weight: 700;
  font-size: 1rem;
  color: #0f172a;
}

.metric-label {
  font-size: 0.78rem;
  color: #64748b;
}

.metric-divider {
  width: 1px;
  height: 28px;
  background: #e2e8f0;
}

.hero-visual-card {
  background: #fff;
  border: 1px solid #e2e8f0;
  border-radius: 24px;
  padding: 1.25rem;
  box-shadow: 0 24px 48px -18px rgba(15, 23, 42, 0.12);
}

.hero-image {
  border-radius: 16px;
  width: 100%;
  object-fit: cover;
}

.visual-caption {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  margin-top: 1rem;
  padding: 0.75rem 1rem;
  background: #f8fafc;
  border-radius: 12px;
}

.visual-caption strong {
  display: block;
  font-size: 0.92rem;
  color: #0f172a;
}

.visual-caption span {
  font-size: 0.8rem;
  color: #64748b;
}

.status-pill {
  background: #dcfce7;
  color: #15803d;
  font-size: 0.75rem;
  font-weight: 700;
  padding: 0.25rem 0.65rem;
  border-radius: 999px;
}

/* Sections */
.portals-section,
.features-section {
  padding: 4rem 0;
}

.portals-section {
  background: #fff;
  border-top: 1px solid #e2e8f0;
  border-bottom: 1px solid #e2e8f0;
}

.section-eyebrow {
  font-size: 0.75rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: #2563eb;
}

.section-heading {
  font-size: 2rem;
  font-weight: 800;
  letter-spacing: -0.03em;
  color: #0f172a;
}

.portal-card,
.feature-card {
  background: #fff;
  border: 1px solid #e2e8f0;
  border-radius: 20px;
  padding: 2rem;
  height: 100%;
  transition: transform 0.25s ease, box-shadow 0.25s ease;
}

.portal-card:hover,
.feature-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 18px 36px -14px rgba(15, 23, 42, 0.1);
}

.portal-icon,
.feature-icon {
  width: 52px;
  height: 52px;
  border-radius: 14px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
  margin-bottom: 1.25rem;
  background: #eff6ff;
}

.portal-icon.admin { background: #fef3c7; }
.portal-icon.doctor { background: #dbeafe; }
.portal-icon.patient { background: #dcfce7; }

.portal-card h3,
.feature-card h3 {
  font-size: 1.2rem;
  font-weight: 700;
  margin-bottom: 0.65rem;
}

.portal-card p,
.feature-card p {
  color: #475569;
  font-size: 0.94rem;
  line-height: 1.65;
  margin: 0;
}

.landing-footer {
  border-top: 1px solid #e2e8f0;
  background: #fff;
  padding: 1.5rem 0;
}

@media (max-width: 767px) {
  .hero-section {
    padding: 2.5rem 0 3rem;
  }

  .metric-divider {
    display: none;
  }
}
</style>
