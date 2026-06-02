<script setup lang="ts">
import { computed, ref } from 'vue'

const searchQuery = ref('')

interface DocSection {
  id: string
  icon: string
  title: string
  desc: string
  articles: { title: string; desc: string }[]
}

const sections: DocSection[] = [
  {
    id: 'getting-started',
    icon: 'rocket',
    title: 'Getting started',
    desc: 'Learn the basic system workflow',
    articles: [
      { title: 'System overview', desc: 'Review the core ClinicalNexus modules and end-to-end workflow.' },
      { title: 'First sign-in', desc: 'Account activation, password setup, and personal preference configuration.' },
      { title: 'Workspace tour', desc: 'A guided overview of the diagnostic workspace and key entry points.' },
      { title: 'Keyboard shortcuts', desc: 'A quick list of shortcuts and high-frequency workflow tips.' },
    ],
  },
  {
    id: 'image-viewer',
    icon: 'viewer',
    title: 'Image viewer',
    desc: 'Image browsing, windowing, and measurement tools',
    articles: [
      { title: 'Core navigation controls', desc: 'Zoom, pan, slice navigation, and window-level adjustments.' },
      { title: 'Multi-panel layouts', desc: 'Switch and configure 1x1, 2x2, and 1+2 layouts.' },
      { title: 'Measurements and annotations', desc: 'Use distance, angle, and ROI measurement tools effectively.' },
      { title: 'Comparison mode', desc: 'Review multi-series images with synchronized zoom and pan.' },
      { title: 'DICOM metadata', desc: 'Inspect and export technical metadata for the active study.' },
    ],
  },
  {
    id: 'diagnosis',
    icon: 'report',
    title: 'Diagnostic reporting',
    desc: 'Report writing, templates, and review workflow',
    articles: [
      { title: 'Write a report', desc: 'Compose findings and impression text in the editor.' },
      { title: 'Report templates', desc: 'Select and customize templates to improve reporting speed.' },
      { title: 'Insert keywords', desc: 'Use keywords and measurements to populate report content quickly.' },
      { title: 'Signing and submission', desc: 'Manage electronic signatures, review flow, and report status.' },
      { title: 'Print and export', desc: 'Configure PDF export and print formatting.' },
    ],
  },
  {
    id: 'ai-assistant',
    icon: 'ai',
    title: 'AI-assisted diagnosis',
    desc: 'AI analysis features and usage guidance',
    articles: [
      { title: 'AI capability overview', desc: 'Understand the scope and limitations of AI-assisted diagnosis.' },
      { title: 'Automated analysis output', desc: 'Review AI detections, confidence, and heatmaps.' },
      { title: 'Accepting or rejecting suggestions', desc: 'Evaluate and handle AI-generated recommendations.' },
      { title: 'Feedback annotation', desc: 'Annotate AI results to support continuous model improvement.' },
    ],
  },
  {
    id: 'patient-management',
    icon: 'patients',
    title: 'Patient management',
    desc: 'Patient lookup and exam record review',
    articles: [
      { title: 'Patient list', desc: 'Search, filter, and sort patient information.' },
      { title: 'Exam history', desc: 'Review prior studies and the case timeline.' },
      { title: 'Image comparison', desc: 'Compare imaging changes across timepoints.' },
      { title: 'Data export', desc: 'Export patient data and summary reports.' },
    ],
  },
  {
    id: 'faq',
    icon: 'faq',
    title: 'FAQ',
    desc: 'Troubleshooting and resolution guidance',
    articles: [
      { title: 'Slow image loading', desc: 'Optimization tips for network, cache, and image quality settings.' },
      { title: 'Cannot connect to the DICOM server', desc: 'PACS connectivity troubleshooting steps.' },
      { title: 'Report save failed', desc: 'How to recover from auto-save issues and manual save failures.' },
      { title: 'Contact technical support', desc: 'Find the right channel for live assistance.' },
    ],
  },
]

const expandedSection = ref('getting-started')

function toggleSection(id: string) {
  expandedSection.value = expandedSection.value === id ? '' : id
}

const filteredSections = computed(() => {
  const keyword = searchQuery.value.trim().toLowerCase()
  if (!keyword) {
    return sections
  }

  return sections
    .map((section) => ({
      ...section,
      articles: section.articles.filter(
        (article) =>
          article.title.toLowerCase().includes(keyword) ||
          article.desc.toLowerCase().includes(keyword) ||
          section.title.toLowerCase().includes(keyword),
      ),
    }))
    .filter((section) => section.articles.length > 0 || section.title.toLowerCase().includes(keyword))
})

const featuredArticles = computed(() => {
  return sections.flatMap((section) =>
    section.articles.slice(0, 1).map((article) => ({
      section: section.title,
      title: article.title,
      desc: article.desc,
    })),
  ).slice(0, 3)
})

function iconFor(section: DocSection) {
  return section.icon
}
</script>

<template>
  <div class="help-page page-shell">
    <section class="page-hero">
      <div>
        <p class="page-kicker">Support center</p>
        <h1 class="page-title">Help documentation</h1>
        <p class="page-subtitle">Find user guides, workflow explanations, and answers to common issues.</p>
      </div>

      <div class="hero-badges">
        <span class="pill-tag">Knowledge base | {{ sections.length }} topics</span>
        <span class="pill-tag">Response time &lt; 10 minutes</span>
      </div>
    </section>

    <section class="help-toolbar card">
      <div class="search-shell">
        <svg width="18" height="18" viewBox="0 0 20 20" fill="none">
          <circle cx="9" cy="9" r="6" stroke="currentColor" stroke-width="1.5"/>
          <path d="M14 14l4 4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
        </svg>
        <input v-model="searchQuery" type="text" placeholder="Search help articles, configuration notes, or troubleshooting..." />
      </div>

      <div class="toolbar-actions">
        <button class="btn btn-secondary">Submit ticket</button>
        <button class="btn btn-primary">Live chat</button>
      </div>
    </section>

    <section class="featured-grid">
      <article v-for="article in featuredArticles" :key="article.title" class="featured-card card">
        <span>{{ article.section }}</span>
        <strong>{{ article.title }}</strong>
        <p>{{ article.desc }}</p>
      </article>
    </section>

    <section class="help-layout">
      <aside class="help-sidebar card">
        <div class="sidebar-head">
          <span>Quick links</span>
          <h2>Knowledge navigation</h2>
        </div>

        <button
          v-for="section in sections"
          :key="section.id"
          class="quick-link-card"
          @click="expandedSection = section.id"
        >
          <div class="ql-icon">
            <svg v-if="iconFor(section) === 'rocket'" width="22" height="22" viewBox="0 0 24 24" fill="none">
              <path d="M12 2c-3 4-4 8-4 12l-3 3h14l-3-3c0-4-1-8-4-12z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/>
              <circle cx="12" cy="11" r="2" stroke="currentColor" stroke-width="1.5"/>
            </svg>
            <svg v-else-if="iconFor(section) === 'viewer'" width="22" height="22" viewBox="0 0 24 24" fill="none">
              <rect x="3" y="3" width="18" height="18" rx="3" stroke="currentColor" stroke-width="1.5"/>
              <path d="M3 12h18M12 3v18" stroke="currentColor" stroke-width="1.5"/>
            </svg>
            <svg v-else-if="iconFor(section) === 'report'" width="22" height="22" viewBox="0 0 24 24" fill="none">
              <rect x="4" y="2" width="16" height="20" rx="2" stroke="currentColor" stroke-width="1.5"/>
              <path d="M8 7h8M8 11h8M8 15h5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
            </svg>
            <svg v-else-if="iconFor(section) === 'ai'" width="22" height="22" viewBox="0 0 24 24" fill="none">
              <circle cx="12" cy="12" r="9" stroke="currentColor" stroke-width="1.5"/>
              <path d="M9 12l2 2 4-4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            <svg v-else-if="iconFor(section) === 'patients'" width="22" height="22" viewBox="0 0 24 24" fill="none">
              <circle cx="12" cy="7" r="4" stroke="currentColor" stroke-width="1.5"/>
              <path d="M4 21c0-4.4 3.6-8 8-8s8 3.6 8 8" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
            </svg>
            <svg v-else width="22" height="22" viewBox="0 0 24 24" fill="none">
              <circle cx="12" cy="12" r="9" stroke="currentColor" stroke-width="1.5"/>
              <path d="M12 16v.01M12 8a2.5 2.5 0 012 4c-.5.6-2 1.3-2 2.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
            </svg>
          </div>

          <div class="ql-text">
            <strong>{{ section.title }}</strong>
            <span>{{ section.desc }}</span>
          </div>

          <span class="ql-count">{{ section.articles.length }}</span>
        </button>

        <div class="support-panel">
          <span>Human support</span>
          <strong>Radiology IT support team</strong>
          <p>Monday to Friday, 08:00-20:00, with 24/7 response for critical incidents.</p>
        </div>
      </aside>

      <div class="docs-column">
        <article
          v-for="section in filteredSections"
          :key="section.id"
          :id="section.id"
          class="docs-section card"
        >
          <button class="section-header" @click="toggleSection(section.id)">
            <div>
              <span>{{ section.desc }}</span>
              <h2>{{ section.title }}</h2>
            </div>
            <div class="section-meta">
              <span>{{ section.articles.length }} articles</span>
              <svg class="section-chevron" :class="{ expanded: expandedSection === section.id }" width="20" height="20" viewBox="0 0 20 20" fill="none">
                <path d="M6 8l4 4 4-4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </div>
          </button>

          <Transition name="collapse">
            <div v-if="expandedSection === section.id" class="article-list">
              <button v-for="article in section.articles" :key="article.title" class="article-card">
                <div>
                  <strong>{{ article.title }}</strong>
                  <p>{{ article.desc }}</p>
                </div>
                <span>Open</span>
              </button>
            </div>
          </Transition>
        </article>

        <article class="contact-card card">
          <div>
            <span>Still need help?</span>
            <h3>Contact technical support</h3>
            <p>Submit a ticket, send an email, or open a live chat and we will help investigate image loading, PACS connectivity, or report save issues.</p>
          </div>

          <div class="contact-actions">
            <button class="btn btn-secondary">Send email</button>
            <button class="btn btn-primary">Start live chat</button>
          </div>
        </article>
      </div>
    </section>
  </div>
</template>

<style scoped>
.hero-badges,
.toolbar-actions,
.contact-actions {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
}

.help-toolbar,
.featured-card,
.help-sidebar,
.docs-section,
.contact-card {
  padding: 24px;
}

.help-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
}

.search-shell {
  display: flex;
  align-items: center;
  gap: 14px;
  flex: 1;
  min-height: 60px;
  padding: 0 18px;
  border-radius: 22px;
  background: rgba(245, 248, 255, 0.92);
  border: 1px solid var(--border-color);
  color: var(--text-muted);
}

.search-shell input {
  border: none;
  background: transparent;
  padding: 0;
  box-shadow: none;
}

.search-shell input:focus {
  box-shadow: none;
}

.featured-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 20px;
}

.featured-card {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.featured-card span,
.featured-card p,
.sidebar-head span,
.ql-text span,
.support-panel span,
.support-panel p,
.section-header span,
.article-card p,
.contact-card span,
.contact-card p {
  color: var(--text-secondary);
}

.featured-card strong {
  font-size: 26px;
  line-height: 1.2;
}

.help-layout {
  display: grid;
  grid-template-columns: 320px minmax(0, 1fr);
  gap: 24px;
  align-items: start;
}

.help-sidebar {
  position: sticky;
  top: 24px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.sidebar-head h2,
.section-header h2,
.contact-card h3 {
  margin-top: 8px;
  font-size: 28px;
}

.quick-link-card {
  display: grid;
  grid-template-columns: auto 1fr auto;
  align-items: center;
  gap: 14px;
  padding: 16px 18px;
  border-radius: 20px;
  background: rgba(248, 251, 255, 0.82);
  border: 1px solid var(--border-color);
  text-align: left;
  color: var(--text-primary);
}

.quick-link-card:hover {
  background: white;
}

.ql-icon {
  width: 46px;
  height: 46px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--bg-active);
  color: var(--color-primary);
}

.ql-text {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.ql-text strong,
.article-card strong {
  font-size: 16px;
}

.ql-count {
  min-width: 36px;
  min-height: 36px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 999px;
  background: rgba(36, 89, 211, 0.12);
  color: var(--color-primary);
  font-weight: var(--font-weight-bold);
}

.support-panel {
  margin-top: 6px;
  padding: 20px;
  border-radius: 22px;
  background: #162444;
  color: white;
}

.support-panel strong {
  display: block;
  margin: 10px 0 12px;
  font-size: 22px;
}

.support-panel p,
.support-panel span {
  color: rgba(255, 255, 255, 0.72);
}

.docs-column {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.section-header {
  width: 100%;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 18px;
  text-align: left;
}

.section-meta {
  display: flex;
  align-items: center;
  gap: 14px;
}

.section-chevron {
  transition: transform var(--transition-base);
}

.section-chevron.expanded {
  transform: rotate(180deg);
}

.article-list {
  display: flex;
  flex-direction: column;
  gap: 14px;
  margin-top: 18px;
}

.article-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  padding: 18px;
  border-radius: 18px;
  background: rgba(248, 251, 255, 0.82);
  border: 1px solid var(--border-color);
  text-align: left;
  color: var(--text-primary);
}

.article-card:hover {
  background: white;
}

.article-card span {
  color: var(--color-primary);
  font-weight: var(--font-weight-bold);
}

.contact-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.collapse-enter-active,
.collapse-leave-active {
  transition: opacity var(--transition-base), transform var(--transition-base);
}

.collapse-enter-from,
.collapse-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}

@media (max-width: 1320px) {
  .featured-grid,
  .help-layout {
    grid-template-columns: 1fr;
  }

  .help-sidebar {
    position: static;
  }

  .help-toolbar,
  .contact-card {
    flex-direction: column;
    align-items: stretch;
  }
}
</style>