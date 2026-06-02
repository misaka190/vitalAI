<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  statusLabel: string
  payload: string
  payloadLines: string[]
  isPayloadValid: boolean
  payloadSizeLabel: string
}>()

const emit = defineEmits<{
  'update:payload': [value: string]
}>()

const payloadModel = computed({
  get: () => props.payload,
  set: (value: string) => emit('update:payload', value),
})
</script>

<template>
  <article class="payload-card card">
    <div class="payload-head">
      <div>
        <span>Request payload (JSON)</span>
        <h2>{{ props.statusLabel }}</h2>
      </div>
      <strong>UTF-8</strong>
    </div>

    <div class="payload-editor">
      <div class="line-numbers">
        <span v-for="(_, index) in props.payloadLines" :key="index">{{ index + 1 }}</span>
      </div>
      <textarea v-model="payloadModel"></textarea>
    </div>

    <div class="payload-foot">
      <span :class="{ invalid: !props.isPayloadValid }">{{ props.isPayloadValid ? 'JSON valid' : 'JSON invalid' }}</span>
      <span>Size: {{ props.payloadSizeLabel }}</span>
    </div>
  </article>
</template>

<style scoped>
.payload-card {
  padding: 24px;
  background: #1a2338;
  color: white;
}

.payload-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
  padding-bottom: 20px;
}

.payload-head span,
.payload-head strong,
.payload-foot {
  color: rgba(255, 255, 255, 0.72);
}

.payload-head h2 {
  margin-top: 8px;
  font-size: 30px;
}

.payload-editor {
  display: grid;
  grid-template-columns: 44px 1fr;
  min-height: 560px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.line-numbers {
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 22px 0 22px 8px;
  color: rgba(143, 160, 186, 0.7);
  font-family: Consolas, 'Courier New', monospace;
}

.payload-editor textarea {
  min-height: 560px;
  resize: none;
  border: none;
  background: transparent;
  color: white;
  padding: 22px 0 22px 8px;
  font-family: Consolas, 'Courier New', monospace;
  line-height: 1.9;
}

.payload-editor textarea:focus {
  box-shadow: none;
}

.payload-foot {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 18px;
}

.payload-foot .invalid {
  color: #ff858d;
}

@media (max-width: 920px) {
  .payload-editor {
    grid-template-columns: 34px 1fr;
  }
}
</style>