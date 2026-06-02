<script setup lang="ts">
import ReportsEditorWorkspace from '@/components/reports/ReportsEditorWorkspace.vue'
import ReportsInsightsPanel from '@/components/reports/ReportsInsightsPanel.vue'
import ReportsTemplateSidebar from '@/components/reports/ReportsTemplateSidebar.vue'
import { useReportsComposer } from '@/composables/useReportsComposer'

const {
  patientSummary,
  insightMetrics,
  selectedTemplateId,
  templateSearch,
  activeTab,
  statusText,
  toastMessage,
  showToast,
  groupedTemplates,
  currentSectionLabel,
  currentStudyBadge,
  currentSectionContent,
  setTemplateSearch,
  selectTemplate,
  setActiveTab,
  setCurrentSectionContent,
  insertKeyword,
  insertMeasurement,
  handleSave,
  handlePreview,
  handleSubmit,
} = useReportsComposer()
</script>

<template>
  <div class="report-page page-shell">
    <Transition name="toast-fade">
      <div v-if="showToast" class="toast-bubble">{{ toastMessage }}</div>
    </Transition>

    <section class="report-shell card">
      <ReportsTemplateSidebar
        :grouped-templates="groupedTemplates"
        :template-search="templateSearch"
        :selected-template-id="selectedTemplateId"
        @update:template-search="setTemplateSearch"
        @select-template="selectTemplate"
      />

      <ReportsEditorWorkspace
        :patient-summary="patientSummary"
        :active-tab="activeTab"
        :status-text="statusText"
        :current-section-label="currentSectionLabel"
        :current-study-badge="currentStudyBadge"
        :current-section-content="currentSectionContent"
        @update:active-tab="setActiveTab"
        @update:current-section-content="setCurrentSectionContent"
        @insert-keyword="insertKeyword"
        @insert-measurement="insertMeasurement"
        @save="handleSave"
        @preview="handlePreview"
        @submit="handleSubmit"
      />

      <ReportsInsightsPanel :insight-metrics="insightMetrics" />
    </section>
  </div>
</template>

<style scoped>
.report-page {
  position: relative;
}

.toast-bubble {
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

.report-shell {
  display: grid;
  grid-template-columns: 300px minmax(0, 1fr) 300px;
  min-height: calc(100vh - var(--header-height) - 60px);
  overflow: hidden;
}

@media (max-width: 1720px) {
  .report-shell {
    grid-template-columns: 280px minmax(0, 1fr);
  }
}

@media (max-width: 1560px) {
  .report-shell {
    grid-template-columns: 280px minmax(0, 1fr);
  }
}

@media (max-width: 1320px) {
  .report-shell {
    grid-template-columns: 1fr;
  }
}
</style>