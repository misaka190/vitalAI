<script setup lang="ts">
import type { WorkflowSummaryCard } from '@/composables/useVideoDiagnosis'

defineProps<{
  cards: WorkflowSummaryCard[]
}>()
</script>

<template>
  <section class="workflow-grid">
    <article v-for="card in cards" :key="card.title" class="workflow-card card" :data-accent="card.accent">
      <div class="workflow-icon" aria-hidden="true"></div>
      <div>
        <span class="workflow-label">{{ card.title }}</span>
        <strong>{{ card.value }}</strong>
        <p>{{ card.description }}</p>
      </div>
    </article>
  </section>
</template>

<style scoped>
.workflow-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}

.workflow-card {
  min-height: 118px;
  padding: 18px;
  display: grid;
  grid-template-columns: 48px minmax(0, 1fr);
  gap: 14px;
  align-items: center;
}

.workflow-label {
  color: var(--text-secondary);
  font-size: 14px;
  font-weight: var(--font-weight-semibold);
}

.workflow-card strong {
  display: block;
  margin-top: 4px;
  font-size: 26px;
}

.workflow-card p {
  margin-top: 4px;
  color: var(--text-secondary);
  line-height: 1.45;
}

.workflow-icon {
  width: 48px;
  height: 48px;
  border-radius: 16px;
  position: relative;
}

.workflow-icon::after {
  content: '';
  position: absolute;
  inset: 14px;
  border-radius: 999px;
  background: currentColor;
}

.workflow-card[data-accent='primary'] .workflow-icon {
  color: #2459d3;
  background: #deebff;
}

.workflow-card[data-accent='warning'] .workflow-icon {
  color: #f49a3d;
  background: #fff2e3;
}

.workflow-card[data-accent='success'] .workflow-icon {
  color: #2ab673;
  background: #dff9eb;
}

@media (max-width: 1480px) {
  .workflow-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@media (max-width: 980px) {
  .workflow-grid {
    grid-template-columns: 1fr;
  }
}
</style>
