<script setup lang="ts">
import AnalysisAlertsPanel from '@/components/analysis/AnalysisAlertsPanel.vue'
import AnalysisPipelinePanel from '@/components/analysis/AnalysisPipelinePanel.vue'
import AnalysisQueuePanel from '@/components/analysis/AnalysisQueuePanel.vue'
import AnalysisSummaryGrid from '@/components/analysis/AnalysisSummaryGrid.vue'
import { useAnalysisWorkspace } from '@/composables/useAnalysisWorkspace'

const { queue, pipelineSteps, alerts, summaryCards, confidenceScore, auditStatus } = useAnalysisWorkspace()
</script>

<template>
  <div class="analysis-page page-shell">
    <section class="page-hero">
      <div>
        <p class="page-kicker">Analysis orchestration</p>
        <h1 class="page-title">AI analysis operations center</h1>
        <p class="page-subtitle">A monitoring workspace for imaging intake, lesion segmentation, structured reporting, and audit traceability.</p>
      </div>

      <div class="analysis-actions">
        <button class="btn btn-secondary">Run batch jobs</button>
        <router-link to="/reports" class="btn btn-primary">View draft reports</router-link>
      </div>
    </section>

    <AnalysisSummaryGrid :cards="summaryCards" />

    <section class="analysis-grid">
      <AnalysisQueuePanel :queue="queue" />
      <AnalysisPipelinePanel :pipeline-steps="pipelineSteps" />
      <AnalysisAlertsPanel :alerts="alerts" :confidence-score="confidenceScore" :audit-status="auditStatus" />
    </section>
  </div>
</template>

<style scoped>
.analysis-actions {
  display: flex;
  gap: 16px;
}

.analysis-grid {
  display: grid;
  grid-template-columns: 0.95fr 1.15fr 0.9fr;
  gap: 20px;
}

@media (max-width: 1320px) {
  .analysis-grid {
    grid-template-columns: 1fr;
  }
}
</style>