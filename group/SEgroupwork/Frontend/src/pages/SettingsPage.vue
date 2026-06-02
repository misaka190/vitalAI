<script setup lang="ts">
import { computed, ref } from 'vue'
import { useTheme } from '@/composables/useTheme'

const { theme } = useTheme()

function setTheme(mode: 'light' | 'dark') {
  theme.value = mode
}

const language = ref('en-US')
const autoSaveInterval = ref(30)
const defaultModality = ref('CT')
const imageQuality = ref('high')
const fontSize = ref('medium')

const notifyCritical = ref(true)
const notifyNewCase = ref(true)
const notifyReport = ref(true)
const soundEnabled = ref(false)

const defaultLayout = ref('2x2')
const showOverlay = ref(true)
const scrollDirection = ref('natural')
const crosshair = ref(false)
const measureUnit = ref('mm')

const aiAutoAnalyze = ref(true)
const aiConfidenceThreshold = ref(75)
const aiHighlightFindings = ref(true)

const dicomServerHost = ref('192.168.1.100')
const dicomServerPort = ref('4242')
const dicomAeTitle = ref('MEDIMAGEDX')
const dicomAutoFetch = ref(true)

const saveToast = ref(false)

function handleSave() {
  saveToast.value = true
  window.clearTimeout((handleSave as typeof handleSave & { timer?: number }).timer)
  ;(handleSave as typeof handleSave & { timer?: number }).timer = window.setTimeout(() => {
    saveToast.value = false
  }, 2200)
}

function handleReset() {
  setTheme('light')
  language.value = 'en-US'
  autoSaveInterval.value = 30
  defaultModality.value = 'CT'
  imageQuality.value = 'high'
  fontSize.value = 'medium'
  notifyCritical.value = true
  notifyNewCase.value = true
  notifyReport.value = true
  soundEnabled.value = false
  defaultLayout.value = '2x2'
  showOverlay.value = true
  scrollDirection.value = 'natural'
  crosshair.value = false
  measureUnit.value = 'mm'
  aiAutoAnalyze.value = true
  aiConfidenceThreshold.value = 75
  aiHighlightFindings.value = true
  dicomServerHost.value = '192.168.1.100'
  dicomServerPort.value = '4242'
  dicomAeTitle.value = 'MEDIMAGEDX'
  dicomAutoFetch.value = true
  handleSave()
}

const navigationItems = [
  { id: 'general', label: 'General settings', helper: 'Language, modality, and font preferences' },
  { id: 'appearance', label: 'Appearance', helper: 'Theme and workspace presentation' },
  { id: 'viewer', label: 'Image viewer', helper: 'Layout, scrolling, and overlays' },
  { id: 'notifications', label: 'Notifications', helper: 'Critical alerts and review notices' },
  { id: 'ai', label: 'AI assistance', helper: 'Auto analysis and confidence threshold' },
  { id: 'dicom', label: 'DICOM connection', helper: 'PACS endpoint and AE settings' },
]

const summaryCards = computed(() => [
  {
    label: 'Current theme',
    value: theme.value === 'light' ? 'Light mode' : 'Dark mode',
    detail: 'Shares the same state source as the header theme toggle.',
  },
  {
    label: 'AI low-confidence threshold',
    value: `${aiConfidenceThreshold.value}%`,
    detail: 'Values below this threshold trigger manual review.',
  },
  {
    label: 'PACS host',
    value: `${dicomServerHost.value}:${dicomServerPort.value}`,
    detail: 'Used for imaging intake and auto-fetch configuration.',
  },
])

const syncBadges = computed(() => [
  `Layout ${defaultLayout.value}`,
  `Default modality ${defaultModality.value}`,
  dicomAutoFetch.value ? 'Auto-fetch enabled' : 'Auto-fetch disabled',
])

const layoutOptions = [
  { value: '1x1', label: '1x1 single panel' },
  { value: '2x2', label: '2x2 quad view' },
  { value: '1+2', label: '1+2 hybrid' },
]
</script>

<template>
  <div class="settings-page page-shell">
    <Transition name="toast-fade">
      <div v-if="saveToast" class="settings-toast">Configuration saved and synced to the current workspace</div>
    </Transition>

    <section class="page-hero">
      <div>
        <p class="page-kicker">Control center</p>
        <h1 class="page-title">System settings</h1>
        <p class="page-subtitle">Configure the image viewer, AI analysis, PACS integration, and clinical notification policy in one place.</p>
      </div>

      <div class="hero-actions">
        <button class="btn btn-secondary" @click="handleReset">Restore defaults</button>
        <button class="btn btn-primary" @click="handleSave">Save settings</button>
      </div>
    </section>

    <section class="summary-grid">
      <article v-for="card in summaryCards" :key="card.label" class="summary-card card">
        <span>{{ card.label }}</span>
        <strong>{{ card.value }}</strong>
        <p>{{ card.detail }}</p>
      </article>
    </section>

    <section class="settings-layout">
      <aside class="settings-rail card">
        <div class="rail-head">
          <span>Configuration map</span>
          <h2>Deployment overview</h2>
        </div>

        <nav class="settings-nav" aria-label="Settings navigation">
          <a
            v-for="item in navigationItems"
            :key="item.id"
            :href="`#${item.id}`"
            class="nav-link"
          >
            <strong>{{ item.label }}</strong>
            <span>{{ item.helper }}</span>
          </a>
        </nav>

        <div class="rail-status">
          <span class="status-title">Currently synced</span>
          <div class="status-badges">
            <span v-for="badge in syncBadges" :key="badge" class="status-badge">{{ badge }}</span>
          </div>
          <p>Saved changes sync to local browser preferences and the current clinical workspace configuration.</p>
        </div>
      </aside>

      <div class="settings-main">
        <section id="general" class="settings-section card">
          <div class="section-head">
            <div>
              <span>Core preferences</span>
              <h2>General settings</h2>
            </div>
            <span class="pill-tag">Workstation scope</span>
          </div>

          <div class="field-grid field-grid-dual">
            <label class="field-card">
              <span class="field-label">Interface language</span>
              <span class="field-hint">Choose the display language for the system</span>
              <select v-model="language">
                <option value="en-US">English (US)</option>
                <option value="zh-CN">Simplified Chinese</option>
              </select>
            </label>

            <label class="field-card">
              <span class="field-label">Auto-save interval</span>
              <span class="field-hint">Set the report auto-save interval in seconds</span>
              <select v-model="autoSaveInterval">
                <option :value="15">15 seconds</option>
                <option :value="30">30 seconds</option>
                <option :value="60">60 seconds</option>
                <option :value="120">2 minutes</option>
              </select>
            </label>

            <label class="field-card">
              <span class="field-label">Default exam type</span>
              <span class="field-hint">Choose the default modality for new studies</span>
              <select v-model="defaultModality">
                <option value="CT">CT</option>
                <option value="MRI">MRI</option>
                <option value="X-Ray">X-Ray</option>
                <option value="Ultrasound">Ultrasound</option>
                <option value="PET">PET</option>
              </select>
            </label>

            <label class="field-card">
              <span class="field-label">Font size</span>
              <span class="field-hint">Adjust readability for different workstation displays</span>
              <select v-model="fontSize">
                <option value="small">Small (14px)</option>
                <option value="medium">Medium (16px)</option>
                <option value="large">Large (18px)</option>
              </select>
            </label>
          </div>
        </section>

        <section id="appearance" class="settings-section card">
          <div class="section-head">
            <div>
              <span>Visual system</span>
              <h2>Appearance</h2>
            </div>
            <span class="pill-tag">Synced with the header</span>
          </div>

          <div class="theme-grid">
            <button class="theme-option" :class="{ active: theme === 'light' }" @click="setTheme('light')">
              <div class="theme-preview theme-light">
                <div class="theme-sidebar"></div>
                <div class="theme-main">
                  <div class="theme-header"></div>
                  <div class="theme-panel"></div>
                  <div class="theme-row"></div>
                </div>
              </div>
              <div class="theme-copy">
                <strong>Light mode</strong>
                <span>Best for daytime review rooms and large displays</span>
              </div>
            </button>

            <button class="theme-option" :class="{ active: theme === 'dark' }" @click="setTheme('dark')">
              <div class="theme-preview theme-dark">
                <div class="theme-sidebar"></div>
                <div class="theme-main">
                  <div class="theme-header"></div>
                  <div class="theme-panel"></div>
                  <div class="theme-row"></div>
                </div>
              </div>
              <div class="theme-copy">
                <strong>Dark mode</strong>
                <span>Best for low-light environments and late-hour reading</span>
              </div>
            </button>
          </div>
        </section>

        <section id="viewer" class="settings-section card">
          <div class="section-head">
            <div>
              <span>Reading workflow</span>
              <h2>Image viewer</h2>
            </div>
            <span class="pill-tag">Synced to the diagnosis workspace</span>
          </div>

          <div class="field-grid field-grid-dual">
            <label class="field-card">
              <span class="field-label">Default layout</span>
              <span class="field-hint">Default panel layout when a study opens</span>
              <select v-model="defaultLayout">
                <option v-for="opt in layoutOptions" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
              </select>
            </label>

            <label class="field-card">
              <span class="field-label">Image quality</span>
              <span class="field-hint">Higher quality requires more bandwidth</span>
              <select v-model="imageQuality">
                <option value="low">Low quality (fast load)</option>
                <option value="medium">Medium quality</option>
                <option value="high">High quality</option>
              </select>
            </label>

            <label class="field-card">
              <span class="field-label">Scroll direction</span>
              <span class="field-hint">Choose how the mouse wheel moves through slices</span>
              <select v-model="scrollDirection">
                <option value="natural">Natural</option>
                <option value="reverse">Reverse</option>
              </select>
            </label>

            <label class="field-card">
              <span class="field-label">Measurement unit</span>
              <span class="field-hint">Default unit for length and area measurements</span>
              <select v-model="measureUnit">
                <option value="mm">Millimeters (mm)</option>
                <option value="cm">Centimeters (cm)</option>
              </select>
            </label>
          </div>

          <div class="toggle-grid">
            <label class="toggle-card">
              <div>
                <strong>Show overlay details</strong>
                <span>Display patient and technical metadata on the image</span>
              </div>
              <span class="toggle-switch">
                <input type="checkbox" v-model="showOverlay" />
                <span class="toggle-slider"></span>
              </span>
            </label>

            <label class="toggle-card">
              <div>
                <strong>Show crosshair</strong>
                <span>Display crosshair lines during multi-planar review</span>
              </div>
              <span class="toggle-switch">
                <input type="checkbox" v-model="crosshair" />
                <span class="toggle-slider"></span>
              </span>
            </label>
          </div>
        </section>

        <section id="notifications" class="settings-section card">
          <div class="section-head">
            <div>
              <span>Audit and notifications</span>
              <h2>Notification settings</h2>
            </div>
            <span class="pill-tag">Critical workflow audit</span>
          </div>

          <div class="toggle-grid">
            <label class="toggle-card">
              <div>
                <strong>Critical value alerts</strong>
                <span>Notify immediately when a critical value is detected</span>
              </div>
              <span class="toggle-switch">
                <input type="checkbox" v-model="notifyCritical" />
                <span class="toggle-slider"></span>
              </span>
            </label>

            <label class="toggle-card">
              <div>
                <strong>New case notifications</strong>
                <span>Notify when a new case is assigned</span>
              </div>
              <span class="toggle-switch">
                <input type="checkbox" v-model="notifyNewCase" />
                <span class="toggle-slider"></span>
              </span>
            </label>

            <label class="toggle-card">
              <div>
                <strong>Report review notifications</strong>
                <span>Notify when a report is reviewed or returned</span>
              </div>
              <span class="toggle-switch">
                <input type="checkbox" v-model="notifyReport" />
                <span class="toggle-slider"></span>
              </span>
            </label>

            <label class="toggle-card">
              <div>
                <strong>Audio cue</strong>
                <span>Play a sound when an important event occurs</span>
              </div>
              <span class="toggle-switch">
                <input type="checkbox" v-model="soundEnabled" />
                <span class="toggle-slider"></span>
              </span>
            </label>
          </div>
        </section>

        <section id="ai" class="settings-section card">
          <div class="section-head">
            <div>
              <span>Intelligent analysis</span>
              <h2>AI assistance settings</h2>
            </div>
            <span class="pill-tag">LLM + segmentation engine</span>
          </div>

          <div class="toggle-grid single-column">
            <label class="toggle-card">
              <div>
                <strong>Auto analyze</strong>
                <span>Automatically launch AI analysis when a study opens</span>
              </div>
              <span class="toggle-switch">
                <input type="checkbox" v-model="aiAutoAnalyze" />
                <span class="toggle-slider"></span>
              </span>
            </label>

            <label class="toggle-card">
              <div>
                <strong>Highlight detected findings</strong>
                <span>Highlight regions flagged by AI on the image</span>
              </div>
              <span class="toggle-switch">
                <input type="checkbox" v-model="aiHighlightFindings" />
                <span class="toggle-slider"></span>
              </span>
            </label>
          </div>

          <div class="slider-card">
            <div class="slider-copy">
              <strong>Confidence threshold</strong>
              <span>AI suggestions below this value are marked low confidence and require manual review</span>
            </div>
            <div class="slider-group">
              <input v-model.number="aiConfidenceThreshold" min="50" max="99" type="range" />
              <strong>{{ aiConfidenceThreshold }}%</strong>
            </div>
          </div>
        </section>

        <section id="dicom" class="settings-section card">
          <div class="section-head">
            <div>
              <span>Clinical connectivity</span>
              <h2>DICOM server connection</h2>
            </div>
            <button class="btn btn-secondary">Test connection</button>
          </div>

          <div class="field-grid field-grid-triple">
            <label class="field-card field-card-wide">
              <span class="field-label">Server address</span>
              <span class="field-hint">DICOM server IP address or hostname</span>
              <input v-model="dicomServerHost" type="text" placeholder="192.168.1.100" />
            </label>

            <label class="field-card">
              <span class="field-label">Port</span>
              <span class="field-hint">DICOM service port number</span>
              <input v-model="dicomServerPort" type="text" placeholder="4242" />
            </label>

            <label class="field-card">
              <span class="field-label">AE Title</span>
              <span class="field-hint">Application Entity identifier for this system</span>
              <input v-model="dicomAeTitle" type="text" placeholder="MEDIMAGEDX" />
            </label>
          </div>

          <label class="toggle-card dicom-toggle">
            <div>
              <strong>Auto-fetch studies</strong>
              <span>Automatically pull images from PACS when a study arrives</span>
            </div>
            <span class="toggle-switch">
              <input type="checkbox" v-model="dicomAutoFetch" />
              <span class="toggle-slider"></span>
            </span>
          </label>
        </section>
      </div>
    </section>
  </div>
</template>

<style scoped>
.settings-page {
  position: relative;
}

.settings-toast {
  position: fixed;
  right: 32px;
  bottom: 32px;
  z-index: 20;
  padding: 14px 18px;
  border-radius: 18px;
  background: #162444;
  color: white;
  box-shadow: var(--shadow-lg);
}

.toast-fade-enter-active,
.toast-fade-leave-active {
  transition: opacity var(--transition-base), transform var(--transition-base);
}

.toast-fade-enter-from,
.toast-fade-leave-to {
  opacity: 0;
  transform: translateY(10px);
}

.hero-actions {
  display: flex;
  gap: 16px;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 20px;
}

.summary-card,
.settings-rail,
.settings-section {
  padding: 24px;
}

.summary-card {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.summary-card span,
.summary-card p,
.rail-head span,
.nav-link span,
.status-title,
.rail-status p,
.section-head span,
.field-label,
.field-hint,
.toggle-card span,
.slider-copy span {
  color: var(--text-secondary);
}

.summary-card strong {
  font-size: 30px;
}

.settings-layout {
  display: grid;
  grid-template-columns: 300px minmax(0, 1fr);
  gap: 24px;
  align-items: start;
}

.settings-rail {
  position: sticky;
  top: 24px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.rail-head h2,
.section-head h2 {
  margin-top: 8px;
  font-size: 28px;
}

.settings-nav {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.nav-link {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 16px 18px;
  border-radius: 18px;
  background: rgba(248, 251, 255, 0.82);
  border: 1px solid var(--border-color);
  color: var(--text-primary);
}

.nav-link:hover {
  background: white;
}

.nav-link strong,
.toggle-card strong,
.slider-copy strong {
  font-size: 16px;
}

.rail-status {
  padding: 20px;
  border-radius: 22px;
  background: #162444;
  color: white;
}

.status-title {
  display: block;
  color: rgba(255, 255, 255, 0.72);
  margin-bottom: 14px;
}

.status-badges {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 14px;
}

.status-badge {
  min-height: 34px;
  padding: 0 14px;
  display: inline-flex;
  align-items: center;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.1);
  color: white;
  font-size: 13px;
}

.rail-status p {
  color: rgba(255, 255, 255, 0.72);
  line-height: 1.7;
}

.settings-main {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.section-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
  margin-bottom: 20px;
}

.field-grid {
  display: grid;
  gap: 18px;
}

.field-grid-dual {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.field-grid-triple {
  grid-template-columns: 1.5fr 0.7fr 0.8fr;
}

.field-card,
.toggle-card,
.slider-card {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 18px;
  border-radius: 20px;
  background: rgba(248, 251, 255, 0.82);
  border: 1px solid var(--border-color);
}

.field-card-wide {
  grid-column: span 1;
}

.field-card input,
.field-card select {
  margin-top: 4px;
}

.toggle-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
}

.single-column {
  grid-template-columns: 1fr;
}

.toggle-card {
  flex-direction: row;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
}

.toggle-card div {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.toggle-switch {
  position: relative;
  width: 58px;
  height: 34px;
  flex-shrink: 0;
}

.toggle-switch input {
  opacity: 0;
  width: 0;
  height: 0;
  position: absolute;
}

.toggle-slider {
  position: absolute;
  inset: 0;
  border-radius: 999px;
  background: rgba(145, 164, 194, 0.35);
  transition: all var(--transition-base);
}

.toggle-slider::before {
  content: '';
  position: absolute;
  width: 26px;
  height: 26px;
  left: 4px;
  top: 4px;
  border-radius: 50%;
  background: white;
  box-shadow: var(--shadow-sm);
  transition: transform var(--transition-base);
}

.toggle-switch input:checked + .toggle-slider {
  background: var(--color-primary);
}

.toggle-switch input:checked + .toggle-slider::before {
  transform: translateX(24px);
}

.slider-card {
  margin-top: 18px;
  flex-direction: row;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
}

.slider-copy {
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-width: 60%;
}

.slider-group {
  display: flex;
  align-items: center;
  gap: 18px;
  min-width: 280px;
}

.slider-group input[type='range'] {
  width: 100%;
  padding: 0;
  border: none;
  background: transparent;
  box-shadow: none;
}

.slider-group strong {
  min-width: 60px;
  text-align: right;
  font-size: 22px;
}

.dicom-toggle {
  margin-top: 18px;
}

@media (max-width: 1320px) {
  .summary-grid,
  .settings-layout,
  .field-grid-dual,
  .field-grid-triple,
  .toggle-grid {
    grid-template-columns: 1fr;
  }

  .settings-rail {
    position: static;
  }

  .slider-card,
  .toggle-card,
  .section-head {
    flex-direction: column;
    align-items: flex-start;
  }

  .slider-copy,
  .slider-group {
    max-width: none;
    width: 100%;
    min-width: 0;
  }
}
</style>