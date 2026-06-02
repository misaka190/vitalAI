<script setup lang="ts">
import { computed } from 'vue'
import type { ReportSection } from '@/composables/useReportsComposer'

const props = defineProps<{
  patientSummary: {
    name: string
    patientId: string
    ageGender: string
    examDate: string
    department: string
  }
  activeTab: ReportSection
  statusText: string
  currentSectionLabel: string
  currentStudyBadge: string
  currentSectionContent: string
}>()

const emit = defineEmits<{
  'update:activeTab': [tab: ReportSection]
  'update:currentSectionContent': [value: string]
  'insert-keyword': []
  'insert-measurement': []
  save: []
  preview: []
  submit: []
}>()

const currentSectionContentModel = computed({
  get: () => props.currentSectionContent,
  set: (value: string) => emit('update:currentSectionContent', value),
})
</script>

<template>
  <div class="editor-main">
    <header class="editor-topbar">
      <div class="patient-summary">
        <div class="summary-avatar">
          <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
            <circle cx="10" cy="6" r="3" fill="currentColor" />
            <path d="M4 17c0-3.3 2.7-6 6-6s6 2.7 6 6" fill="currentColor" />
          </svg>
        </div>

        <div class="summary-identity">
          <div class="summary-name">
            <h2>{{ props.patientSummary.name }}</h2>
            <span class="patient-badge">{{ props.patientSummary.patientId }}</span>
          </div>
          <span class="summary-caption">Chest X-ray reporting workspace</span>
        </div>

        <div class="summary-meta">
          <div>
            <span>Age / gender</span>
            <strong>{{ props.patientSummary.ageGender }}</strong>
          </div>
          <div>
            <span>Exam date</span>
            <strong>{{ props.patientSummary.examDate }}</strong>
          </div>
          <div>
            <span>Department</span>
            <strong>{{ props.patientSummary.department }}</strong>
          </div>
        </div>
      </div>

      <div class="editor-icons">
        <button class="btn btn-icon btn-ghost" aria-label="Refresh">
          <svg width="18" height="18" viewBox="0 0 18 18" fill="none">
            <path d="M15 9a6 6 0 10-1.8 4.3M15 4.5V9h-4.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </button>
        <button class="btn btn-icon btn-ghost" aria-label="Share">
          <svg width="18" height="18" viewBox="0 0 18 18" fill="none">
            <path d="M9 11.5V3M9 3l-3 3M9 3l3 3M4 11.5V14a1 1 0 001 1h8a1 1 0 001-1v-2.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </button>
      </div>
    </header>

    <div class="editor-tabs">
      <button class="tab-button" :class="{ active: props.activeTab === 'findings' }" @click="emit('update:activeTab', 'findings')">
        Findings
      </button>
      <button class="tab-button" :class="{ active: props.activeTab === 'impression' }" @click="emit('update:activeTab', 'impression')">
        Impression
      </button>
      <button class="tab-button" :class="{ active: props.activeTab === 'recommendation' }" @click="emit('update:activeTab', 'recommendation')">
        Recommendation
      </button>
    </div>

    <div class="editor-toolbar">
      <div class="toolbar-actions">
        <button class="btn btn-icon btn-secondary" aria-label="Bold"><strong>B</strong></button>
        <button class="btn btn-icon btn-secondary" aria-label="Italic"><em>I</em></button>
        <button class="btn btn-icon btn-secondary" aria-label="List">≣</button>
        <button class="btn btn-icon btn-secondary" aria-label="Alignment">☰</button>
      </div>

      <div class="toolbar-actions">
        <button class="btn btn-secondary" @click="emit('insert-keyword')">Insert keyword</button>
        <button class="btn btn-secondary" @click="emit('insert-measurement')">Insert measurement</button>
      </div>
    </div>

    <div class="editor-surface">
      <div class="editor-heading">
        <div>
          <span>{{ props.currentSectionLabel }}</span>
          <strong>{{ props.statusText }}</strong>
        </div>
        <span class="study-chip">{{ props.currentStudyBadge }}</span>
      </div>

      <textarea v-model="currentSectionContentModel" class="editor-textarea"></textarea>
    </div>

    <footer class="editor-footer">
      <div class="signature-grid">
        <div>
          <span>Reporting clinician</span>
          <strong>Dr. Carter</strong>
        </div>
        <div>
          <span>Reviewing clinician</span>
          <strong>Awaiting signature...</strong>
        </div>
      </div>

      <div class="footer-actions">
        <button class="btn btn-secondary" @click="emit('save')">Save draft</button>
        <button class="btn btn-secondary" @click="emit('preview')">Preview</button>
        <button class="btn btn-primary" @click="emit('submit')">Submit report</button>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.editor-main {
  display: flex;
  flex-direction: column;
}

.editor-topbar {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 24px;
  flex-wrap: wrap;
  padding: 24px;
  border-bottom: 1px solid var(--border-color);
}

.patient-summary {
  display: grid;
  grid-template-columns: auto minmax(220px, 300px) minmax(320px, 1fr);
  align-items: center;
  gap: 20px;
  flex: 1;
  min-width: 0;
}

.summary-avatar {
  width: 68px;
  height: 68px;
  border-radius: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--color-primary-light);
  color: var(--color-primary);
}

.summary-identity {
  display: flex;
  flex-direction: column;
  gap: 10px;
  min-width: 0;
}

.summary-name {
  display: flex;
  align-items: flex-end;
  flex-wrap: wrap;
  gap: 16px;
  min-width: 0;
}

.summary-name h2 {
  font-size: clamp(28px, 3vw, 40px);
  line-height: 1.1;
}

.summary-caption {
  color: var(--text-secondary);
  font-size: 14px;
}

.patient-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 38px;
  padding: 0 16px;
  border-radius: 999px;
  background: var(--bg-active);
  color: var(--text-secondary);
  font-weight: var(--font-weight-bold);
}

.summary-meta {
  display: grid;
  grid-template-columns: repeat(3, minmax(120px, 1fr));
  gap: 18px;
  min-width: 0;
}

.summary-meta div {
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-width: 0;
}

.summary-meta span,
.editor-heading span,
.signature-grid span {
  color: var(--text-secondary);
}

.summary-meta strong,
.editor-heading strong,
.signature-grid strong {
  font-size: 18px;
}

.editor-icons {
  display: flex;
  gap: 12px;
  flex-shrink: 0;
}

.editor-tabs {
  display: flex;
  gap: 8px;
  padding: 0 24px;
  border-bottom: 1px solid var(--border-color);
}

.tab-button {
  min-height: 64px;
  padding: 0 8px;
  border-bottom: 3px solid transparent;
  color: var(--text-secondary);
  font-size: 18px;
  font-weight: var(--font-weight-bold);
}

.tab-button.active {
  color: var(--color-primary);
  border-bottom-color: var(--color-primary);
}

.editor-toolbar {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  padding: 22px 24px;
  border-bottom: 1px solid var(--border-color);
}

.toolbar-actions {
  display: flex;
  gap: 12px;
}

.editor-surface {
  display: flex;
  flex-direction: column;
  gap: 18px;
  padding: 24px;
  flex: 1;
}

.editor-heading {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.editor-heading div {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.study-chip {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 44px;
  padding: 0 18px;
  border-radius: 18px;
  color: var(--color-primary);
  border: 1px solid rgba(36, 89, 211, 0.18);
  background: rgba(255, 255, 255, 0.82);
  font-weight: var(--font-weight-bold);
}

.editor-textarea {
  flex: 1;
  min-height: 420px;
  resize: none;
  border: none;
  background: transparent;
  padding: 0;
  font-size: 18px;
  line-height: 1.95;
}

.editor-textarea:focus {
  box-shadow: none;
}

.editor-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
  padding: 20px 24px 24px;
  border-top: 1px solid var(--border-color);
}

.signature-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(140px, 1fr));
  gap: 32px;
}

.signature-grid div {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.footer-actions {
  display: flex;
  gap: 12px;
}

@media (max-width: 1780px) {
  .patient-summary {
    grid-template-columns: auto minmax(0, 1fr);
  }

  .summary-meta {
    grid-column: 1 / -1;
    padding-top: 4px;
  }
}

@media (max-width: 1320px) {
  .patient-summary,
  .editor-toolbar,
  .editor-footer {
    flex-direction: column;
    align-items: stretch;
  }

  .patient-summary {
    display: flex;
  }

  .editor-icons {
    width: 100%;
    justify-content: flex-end;
  }
}

@media (max-width: 920px) {
  .summary-meta,
  .signature-grid {
    grid-template-columns: 1fr;
  }
}
</style>