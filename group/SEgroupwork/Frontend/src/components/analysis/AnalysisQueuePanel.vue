<script setup lang="ts">
import type { AnalysisQueueItem } from '@/composables/useAnalysisWorkspace'

defineProps<{
  queue: AnalysisQueueItem[]
}>()
</script>

<template>
  <article class="queue-card card">
    <div class="panel-head">
      <div>
        <span class="panel-kicker">Live workload</span>
        <h2>Analysis queue</h2>
      </div>
      <span class="pill-tag">GPU ready</span>
    </div>

    <div class="queue-list">
      <div v-for="item in queue" :key="item.id" class="queue-item">
        <div>
          <strong>{{ item.patient }}</strong>
          <p>{{ item.id }} · {{ item.status }}</p>
        </div>
        <div class="queue-meta" :data-severity="item.severity">
          <span>{{ item.eta }}</span>
        </div>
      </div>
    </div>
  </article>
</template>

<style scoped>
.queue-card {
  padding: 24px;
}

.panel-kicker,
.queue-item p {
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

.queue-list {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.queue-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 18px;
  border-radius: 20px;
  background: rgba(248, 251, 255, 0.82);
  border: 1px solid var(--border-color);
}

.queue-item strong {
  display: block;
  margin-bottom: 6px;
}

.queue-meta {
  min-width: 72px;
  min-height: 38px;
  padding: 0 14px;
  border-radius: 999px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-weight: var(--font-weight-bold);
}

.queue-meta[data-severity='high'] {
  background: var(--color-danger-light);
  color: var(--color-danger);
}

.queue-meta[data-severity='medium'] {
  background: var(--color-warning-light);
  color: var(--color-warning);
}

.queue-meta[data-severity='low'] {
  background: var(--color-success-light);
  color: var(--color-success);
}
</style>