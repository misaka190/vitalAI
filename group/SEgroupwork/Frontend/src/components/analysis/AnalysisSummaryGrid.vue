<script setup lang="ts">
import type { AnalysisSummaryCard } from '@/composables/useAnalysisWorkspace'

defineProps<{
  cards: AnalysisSummaryCard[]
}>()
</script>

<template>
  <section class="summary-grid">
    <article v-for="card in cards" :key="card.label" class="summary-card card">
      <span>{{ card.label }}</span>
      <strong>{{ card.value }}</strong>
      <p>{{ card.hint }}</p>
    </article>
  </section>
</template>

<style scoped>
.summary-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 20px;
}

.summary-card {
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.summary-card span,
.summary-card p {
  color: var(--text-secondary);
}

.summary-card strong {
  font-size: 34px;
}

@media (max-width: 1320px) {
  .summary-grid {
    grid-template-columns: 1fr;
  }
}
</style>