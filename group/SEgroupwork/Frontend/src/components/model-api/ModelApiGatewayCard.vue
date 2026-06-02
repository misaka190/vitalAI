<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  apiUrl: string
  protocol: string
  region: string
  apiKey: string
}>()

const emit = defineEmits<{
  'update:apiUrl': [value: string]
  'update:protocol': [value: string]
  'update:region': [value: string]
  'update:apiKey': [value: string]
  save: []
  reset: []
}>()

const apiUrlModel = computed({
  get: () => props.apiUrl,
  set: (value: string) => emit('update:apiUrl', value),
})

const protocolModel = computed({
  get: () => props.protocol,
  set: (value: string) => emit('update:protocol', value),
})

const regionModel = computed({
  get: () => props.region,
  set: (value: string) => emit('update:region', value),
})

const apiKeyModel = computed({
  get: () => props.apiKey,
  set: (value: string) => emit('update:apiKey', value),
})
</script>

<template>
  <article class="config-card card">
    <div class="panel-title">
      <span>Interface configuration</span>
      <h2>Production gateway</h2>
    </div>

    <label class="field-label">Production gateway URL</label>
    <div class="endpoint-row">
      <span class="method-chip">POST</span>
      <input v-model="apiUrlModel" type="text" />
      <button class="btn btn-icon btn-ghost" aria-label="Copy address">
        <svg width="18" height="18" viewBox="0 0 18 18" fill="none">
          <rect x="6" y="6" width="8" height="8" rx="1.5" stroke="currentColor" stroke-width="1.5"/>
          <path d="M4 11V4.5A1.5 1.5 0 015.5 3H12" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
        </svg>
      </button>
    </div>

    <div class="config-split">
      <div>
        <label class="field-label">Access protocol</label>
        <select v-model="protocolModel">
          <option>Bearer token (JWT)</option>
          <option>mTLS</option>
          <option>Private network allowlist</option>
        </select>
      </div>
      <div>
        <label class="field-label">Deployment region</label>
        <select v-model="regionModel">
          <option>US East 1 (high availability)</option>
          <option>East China 2 availability zone</option>
          <option>On-premises GPU cluster</option>
        </select>
      </div>
    </div>

    <div class="key-row">
      <div>
        <label class="field-label">Current API key</label>
        <input v-model="apiKeyModel" type="password" />
      </div>
      <button class="link-button">Rotate key</button>
    </div>

    <div class="action-row">
      <button class="btn btn-secondary" @click="emit('reset')">Revert changes</button>
      <button class="btn btn-primary" @click="emit('save')">Save configuration</button>
    </div>
  </article>
</template>

<style scoped>
.config-card {
  padding: 24px;
}

.panel-title span,
.field-label {
  color: var(--text-secondary);
}

.panel-title h2 {
  margin-top: 8px;
  font-size: 30px;
}

.field-label {
  display: block;
  margin: 18px 0 10px;
  font-size: 14px;
  font-weight: var(--font-weight-semibold);
}

.endpoint-row {
  display: grid;
  grid-template-columns: auto 1fr auto;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  border-radius: 20px;
  background: rgba(245, 248, 255, 0.9);
  border: 1px solid var(--border-color);
}

.endpoint-row input {
  border: none;
  background: transparent;
  padding: 0;
  box-shadow: none;
}

.method-chip {
  min-width: 68px;
  min-height: 42px;
  padding: 0 14px;
  border-radius: 14px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: var(--bg-active);
  color: var(--text-secondary);
  font-weight: var(--font-weight-bold);
}

.config-split {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.key-row {
  display: grid;
  grid-template-columns: 1fr auto;
  align-items: end;
  gap: 18px;
}

.link-button {
  color: var(--color-primary);
  font-weight: var(--font-weight-bold);
  min-height: 52px;
}

.action-row {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 24px;
}

@media (max-width: 920px) {
  .config-split,
  .key-row {
    grid-template-columns: 1fr;
  }

  .action-row {
    flex-direction: column;
  }
}
</style>