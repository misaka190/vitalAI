<script setup lang="ts">
defineProps<{
  statusLabel: string
  runtimeStats: Array<{
    tone: string
    text: string
  }>
}>()

defineEmits<{
  run: []
}>()
</script>

<template>
  <article class="sandbox-card card">
    <div class="panel-title">
      <span>Test runner</span>
      <h2>Inference sandbox</h2>
    </div>

    <div class="sandbox-body">
      <p>Current status: {{ statusLabel }}</p>
      <div class="runtime-stats">
        <span v-for="item in runtimeStats" :key="item.text">
          <i class="dot" :class="item.tone"></i>
          {{ item.text }}
        </span>
      </div>
    </div>

    <button class="btn btn-primary run-button" @click="$emit('run')">Run inference</button>
  </article>
</template>

<style scoped>
.sandbox-card {
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.panel-title span,
.sandbox-body p,
.runtime-stats {
  color: var(--text-secondary);
}

.panel-title h2 {
  margin-top: 8px;
  font-size: 30px;
}

.sandbox-body {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.runtime-stats {
  display: flex;
  gap: 24px;
  flex-wrap: wrap;
}

.dot {
  display: inline-block;
  width: 10px;
  height: 10px;
  border-radius: 50%;
  margin-right: 8px;
}

.dot.online {
  background: #22c55e;
}

.dot.blue {
  background: #5f96ff;
}

.dot.gray {
  background: #7f8aa3;
}

.run-button {
  align-self: flex-start;
}
</style>