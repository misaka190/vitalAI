<script setup lang="ts">
defineProps<{
  logs: string[]
}>()
</script>

<template>
  <article class="logs-card card">
    <div class="logs-head">
      <div class="tabs">
        <span class="tab active">Live logs</span>
        <span class="tab">History</span>
      </div>
    </div>

    <div class="logs-body">
      <p v-for="entry in logs" :key="entry">{{ entry }}</p>
    </div>
  </article>
</template>

<style scoped>
.logs-card {
  padding: 24px;
}

.logs-head {
  padding-bottom: 14px;
  border-bottom: 1px solid var(--border-color);
}

.tabs {
  display: flex;
  gap: 20px;
}

.tab,
.logs-body p {
  color: var(--text-secondary);
}

.tabs .active {
  color: var(--text-primary);
  font-weight: var(--font-weight-bold);
}

.logs-body {
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding-top: 18px;
  font-family: Consolas, 'Courier New', monospace;
}
</style>