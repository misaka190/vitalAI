<script setup lang="ts">
import { computed } from 'vue'
import type { ReportTemplateGroup } from '@/composables/useReportsComposer'

const props = defineProps<{
  groupedTemplates: ReportTemplateGroup[]
  templateSearch: string
  selectedTemplateId: string
}>()

const emit = defineEmits<{
  'update:templateSearch': [value: string]
  'select-template': [templateId: string]
}>()

const templateSearchModel = computed({
  get: () => props.templateSearch,
  set: (value: string) => emit('update:templateSearch', value),
})
</script>

<template>
  <aside class="template-sidebar">
    <div class="sidebar-title">
      <span>Report templates</span>
      <h2>Chest X-ray drafts</h2>
    </div>

    <div class="template-search">
      <svg width="18" height="18" viewBox="0 0 16 16" fill="none">
        <circle cx="7" cy="7" r="5" stroke="currentColor" stroke-width="1.5"/>
        <path d="M11 11l3 3" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
      </svg>
      <input v-model="templateSearchModel" type="text" placeholder="Search chest X-ray templates..." />
    </div>

    <div class="template-groups">
      <div v-for="group in props.groupedTemplates" :key="group.group" class="template-group">
        <span class="group-label">{{ group.group }}</span>
        <button
          v-for="template in group.items"
          :key="template.id"
          class="template-item"
          :class="{ active: template.id === props.selectedTemplateId }"
          @click="emit('select-template', template.id)"
        >
          <span>{{ template.label }}</span>
          <span>›</span>
        </button>
      </div>
    </div>
  </aside>
</template>

<style scoped>
.template-sidebar {
  padding: 24px;
  border-right: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.sidebar-title span,
.group-label {
  color: var(--text-secondary);
}

.sidebar-title h2 {
  margin-top: 8px;
  font-size: 30px;
}

.template-search {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 16px;
  min-height: 56px;
  border-radius: 20px;
  background: rgba(245, 248, 255, 0.92);
  border: 1px solid var(--border-color);
  color: var(--text-muted);
}

.template-search input {
  border: none;
  background: transparent;
  padding: 0;
  box-shadow: none;
}

.template-search input:focus {
  box-shadow: none;
}

.template-groups {
  display: flex;
  flex-direction: column;
  gap: 22px;
}

.template-group {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.group-label {
  font-weight: var(--font-weight-bold);
}

.template-item {
  min-height: 60px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 0 18px;
  border-radius: 18px;
  color: var(--text-primary);
  border: 1px solid transparent;
}

.template-item:hover {
  background: var(--bg-hover);
}

.template-item.active {
  background: white;
  border-color: rgba(36, 89, 211, 0.2);
  box-shadow: inset 4px 0 0 var(--color-primary);
  color: var(--color-primary);
}
</style>