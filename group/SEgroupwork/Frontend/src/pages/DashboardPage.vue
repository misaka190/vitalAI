<script setup lang="ts">
import { computed, onMounted } from 'vue'
import PatientArchivePanel from '@/components/dashboard/PatientArchivePanel.vue'
import VideoDiagnosisPanel from '@/components/dashboard/VideoDiagnosisPanel.vue'
import WorkflowSummaryGrid from '@/components/dashboard/WorkflowSummaryGrid.vue'
import { useVideoDiagnosis } from '@/composables/useVideoDiagnosis'

const {
  patient,
  studyImageUrl,
  studyImageName,
  studyImageMeta,
  requestState,
  diagnosticImages,
  selectedImage,
  diagnosisResult,
  apiResponsePreview,
  requestLogs,
  apiUrl,
  apiKey,
  modelName,
  selectedModelFile,
  modelFileName,
  modelStatusLabel,
  isModelLoading,
  health,
  hasModelFile,
  hasModelLoaded,
  confidenceThreshold,
  uploadStateLabel,
  requestStateLabel,
  payloadPreview,
  workflowCards,
  selectImage,
  onImageUpload,
  setServiceBaseUrl,
  setModelFile,
  checkModelHealth,
  loadSelectedModel,
  loadDefaultModel,
  runApiDiagnosis,
  runSampleDiagnosis,
} = useVideoDiagnosis()

const isRunning = computed(() => requestState.value === 'running')
const canRunApi = computed(() => Boolean(studyImageUrl.value) && requestState.value !== 'running')
const canRunSample = computed(() => diagnosticImages.value.length > 0)

onMounted(() => {
  void checkModelHealth()
})
</script>

<template>
  <div class="dashboard-page page-shell">
    <section class="dashboard-hero">
      <div>
        <p class="page-kicker">Radiology workspace</p>
        <h1 class="dashboard-title">Chest X-ray AI diagnosis console</h1>
        <p class="page-subtitle">Load the local model, upload a frontal chest X-ray, and review the combined diagnostic output without leaving the dashboard.</p>
      </div>

      <div class="hero-actions">
        <button class="btn btn-secondary" type="button" @click="checkModelHealth">Check model</button>
        <router-link to="/reports" class="btn btn-primary">Open chest X-ray reports</router-link>
      </div>
    </section>

    <WorkflowSummaryGrid :cards="workflowCards" />

    <section class="dashboard-main">
      <PatientArchivePanel
        :patient="patient"
        :upload-state-label="uploadStateLabel"
        :study-image-name="studyImageName"
        :study-image-meta="studyImageMeta"
        :diagnostic-images="diagnosticImages"
        :selected-image-id="selectedImage?.id ?? null"
        @select-image="selectImage"
      />

      <VideoDiagnosisPanel
        :study-image-name="studyImageName"
        :upload-state-label="uploadStateLabel"
        :request-state-label="requestStateLabel"
        :study-image-url="studyImageUrl"
        :selected-image="selectedImage"
        :diagnosis-result="diagnosisResult"
        :diagnostic-images-count="diagnosticImages.length"
        :is-running="isRunning"
        :can-run-api="canRunApi"
        :can-run-sample="canRunSample"
        :api-url="apiUrl"
        :api-key="apiKey"
        :model-name="modelName"
        :selected-model-file="selectedModelFile"
        :model-file-name="modelFileName"
        :model-status-label="modelStatusLabel"
        :is-model-loading="isModelLoading"
        :health="health"
        :has-model-file="hasModelFile"
        :has-model-loaded="hasModelLoaded"
        :confidence-threshold="confidenceThreshold"
        :payload-preview="payloadPreview"
        :api-response-preview="apiResponsePreview"
        :request-logs="requestLogs"
        @upload="onImageUpload"
        @select-model-file="setModelFile"
        @check-model-health="checkModelHealth"
        @load-model="loadSelectedModel"
        @load-default-model="loadDefaultModel"
        @run-api="runApiDiagnosis"
        @run-sample="runSampleDiagnosis"
        @update:api-url="setServiceBaseUrl"
        @update:api-key="apiKey = $event"
        @update:model-name="modelName = $event"
        @update:confidence-threshold="confidenceThreshold = $event"
      />
    </section>
  </div>
</template>

<style scoped>
.dashboard-page {
  gap: 20px;
  padding: 24px;
}

.dashboard-hero {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  align-items: end;
  gap: 24px;
  padding: 24px;
  border-radius: 28px;
  background:
    linear-gradient(135deg, rgba(255, 255, 255, 0.92), rgba(236, 247, 255, 0.86)),
    var(--bg-card);
  border: 1px solid var(--border-color);
  box-shadow: var(--shadow-sm);
}

.dashboard-title {
  max-width: 820px;
  font-size: clamp(34px, 3.4vw, 48px);
  line-height: 1.05;
  font-weight: 800;
}

.hero-actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
  justify-content: flex-end;
}

.dashboard-main {
  display: grid;
  grid-template-columns: minmax(320px, 360px) minmax(0, 1fr);
  gap: 20px;
  align-items: start;
  min-height: 0;
}

@media (max-width: 1480px) {
  .dashboard-main {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .dashboard-page {
    padding: 16px;
  }

  .dashboard-hero {
    grid-template-columns: 1fr;
    padding: 20px;
  }

  .hero-actions {
    flex-direction: column;
  }
}
</style>
