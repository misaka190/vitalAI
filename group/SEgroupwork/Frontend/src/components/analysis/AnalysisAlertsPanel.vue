<script setup lang="ts">
defineProps<{
  alerts: string[]
  confidenceScore: string
  auditStatus: string
}>()
</script>

<template>
  <article class="alerts-card card">
    <div class="panel-head">
      <div>
        <span class="panel-kicker">Monitoring alerts</span>
        <h2>System insight</h2>
      </div>
    </div>

    <div class="alert-pill" v-for="alert in alerts" :key="alert">
      <span></span>
      <p>{{ alert }}</p>
    </div>

    <div class="confidence-panel">
      <div class="confidence-row">
        <span>Model confidence score</span>
        <strong>{{ confidenceScore }}</strong>
      </div>
      <div class="confidence-bar">
        <span></span>
      </div>
      <div class="confidence-row muted">
        <span>Audit status</span>
        <strong>{{ auditStatus }}</strong>
      </div>
    </div>
  </article>
</template>

<style scoped>
.alerts-card {
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.panel-kicker,
.alert-pill p,
.confidence-row span {
  color: var(--text-secondary);
}

.panel-head h2 {
  margin-top: 6px;
  font-size: 28px;
}

.alert-pill {
  display: flex;
  gap: 12px;
  padding: 16px 18px;
  border-radius: 18px;
  background: rgba(248, 251, 255, 0.82);
  border: 1px solid var(--border-color);
}

.alert-pill span {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--color-danger);
  margin-top: 7px;
  flex-shrink: 0;
}

.confidence-panel {
  margin-top: auto;
  padding: 20px;
  border-radius: 22px;
  background: #162444;
  color: white;
}

.confidence-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.confidence-row strong {
  font-size: 24px;
}

.confidence-row.muted {
  margin-top: 16px;
}

.confidence-row.muted strong,
.confidence-row.muted span {
  color: rgba(255, 255, 255, 0.78);
}

.confidence-bar {
  margin-top: 14px;
  height: 10px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.12);
  overflow: hidden;
}

.confidence-bar span {
  display: block;
  width: 94%;
  height: 100%;
  background: linear-gradient(90deg, #4ea2ff, #78e0ff);
}
</style>