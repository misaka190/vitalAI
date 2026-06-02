<script setup lang="ts">
import { computed } from 'vue'
import type { DateFilter, StatusFilter } from '@/composables/usePatientsDirectory'

const props = defineProps<{
  searchQuery: string
  statusFilter: StatusFilter
  dateFilter: DateFilter
  resultCountLabel: string
}>()

const emit = defineEmits<{
  'update:searchQuery': [value: string]
  'update:statusFilter': [value: StatusFilter]
  'update:dateFilter': [value: DateFilter]
}>()

const searchModel = computed({
  get: () => props.searchQuery,
  set: (value: string) => emit('update:searchQuery', value),
})

const statusModel = computed({
  get: () => props.statusFilter,
  set: (value: StatusFilter) => emit('update:statusFilter', value),
})

const dateModel = computed({
  get: () => props.dateFilter,
  set: (value: DateFilter) => emit('update:dateFilter', value),
})
</script>

<template>
  <section class="filters card">
    <div class="filter-row">
      <div class="search-wrap">
        <svg width="18" height="18" viewBox="0 0 16 16" fill="none">
          <circle cx="7" cy="7" r="5" stroke="currentColor" stroke-width="1.5"/>
          <path d="M11 11l3 3" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
        </svg>
        <input v-model="searchModel" type="text" placeholder="Filter by name, ID, or condition..." />
      </div>

      <select v-model="statusModel">
        <option value="all">Status</option>
        <option value="completed">Completed</option>
        <option value="review">Needs review</option>
        <option value="priority">High priority</option>
      </select>

      <select v-model="dateModel">
        <option value="all">Exam date</option>
        <option value="week">Last 7 days</option>
        <option value="month">This month</option>
      </select>

      <span class="filter-count">{{ resultCountLabel }}</span>
    </div>
  </section>
</template>

<style scoped>
.filters {
  padding: 24px;
}

.filter-row {
  display: grid;
  grid-template-columns: minmax(320px, 1.6fr) 180px 180px auto;
  gap: 16px;
  align-items: center;
}

.search-wrap {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 18px;
  min-height: 56px;
  border-radius: 20px;
  background: rgba(245, 248, 255, 0.92);
  border: 1px solid var(--border-color);
  color: var(--text-muted);
}

.search-wrap input {
  border: none;
  background: transparent;
  padding: 0;
  box-shadow: none;
}

.search-wrap input:focus {
  box-shadow: none;
}

.filter-row select {
  min-height: 56px;
}

.filter-count {
  justify-self: end;
  color: var(--text-secondary);
  font-weight: var(--font-weight-medium);
}

@media (max-width: 1320px) {
  .filter-row {
    grid-template-columns: 1fr;
  }

  .filter-count {
    justify-self: start;
  }
}
</style>