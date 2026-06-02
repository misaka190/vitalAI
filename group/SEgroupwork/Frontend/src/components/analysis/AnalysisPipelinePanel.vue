<script setup lang="ts">
import type { AnalysisPipelineStep } from '@/composables/useAnalysisWorkspace'

defineProps<{
  pipelineSteps: AnalysisPipelineStep[]
}>()
</script>

<template>
  <article class="pipeline-card card">
    <div class="panel-head">
      <div>
        <span class="panel-kicker">Process view</span>
        <h2>Clinical execution chain</h2>
      </div>
      <span class="pill-tag">4-layer pipeline</span>
    </div>

    <div class="pipeline-list">
      <div v-for="step in pipelineSteps" :key="step.title" class="pipeline-step" :data-status="step.status">
        <div class="step-dot"></div>
        <div>
          <strong>{{ step.title }}</strong>
          <p>{{ step.detail }}</p>
        </div>
      </div>
    </div>
  </article>
</template>

<style scoped>
.pipeline-card {
  padding: 24px;
}

.panel-kicker,
.pipeline-step p {
  color: var(--text-secondary);
}

.panel-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
  margin-bottom: 20px;
}

.panel-head h2 {
  margin-top: 6px;
  font-size: 28px;
}

.pipeline-list {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.pipeline-step {
  display: flex;
  justify-content: flex-start;
  gap: 16px;
  padding: 18px;
  border-radius: 20px;
  background: rgba(248, 251, 255, 0.82);
  border: 1px solid var(--border-color);
}

.pipeline-step strong {
  display: block;
  margin-bottom: 6px;
}

.pipeline-step[data-status='completed'] {
  box-shadow: inset 0 0 0 1px rgba(42, 182, 115, 0.16);
}

.pipeline-step[data-status='active'] {
  box-shadow: inset 0 0 0 1px rgba(36, 89, 211, 0.16);
}

.step-dot {
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: var(--color-primary);
  box-shadow: 0 0 0 6px rgba(36, 89, 211, 0.12);
  flex-shrink: 0;
  margin-top: 4px;
}

.pipeline-step[data-status='completed'] .step-dot {
  background: var(--color-success);
  box-shadow: 0 0 0 6px rgba(42, 182, 115, 0.12);
}

.pipeline-step[data-status='pending'] .step-dot {
  background: var(--text-muted);
  box-shadow: none;
}
</style>