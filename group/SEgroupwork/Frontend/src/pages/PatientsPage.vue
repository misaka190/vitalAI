<script setup lang="ts">
import PatientsFiltersBar from '@/components/patients/PatientsFiltersBar.vue'
import PatientsTable from '@/components/patients/PatientsTable.vue'
import { usePatientsDirectory } from '@/composables/usePatientsDirectory'

const {
  searchQuery,
  statusFilter,
  dateFilter,
  filteredPatients,
  resultCountLabel,
  setSearchQuery,
  setStatusFilter,
  setDateFilter,
  statusText,
  statusClass,
} = usePatientsDirectory()
</script>

<template>
  <div class="patients-page page-shell">
    <section class="page-hero">
      <div>
        <p class="page-kicker">Clinical directory</p>
        <h1 class="page-title">Patient archive</h1>
        <p class="page-subtitle">Manage the full archive of active clinical cases and historical diagnostic records.</p>
      </div>

      <div class="page-actions">
        <button class="btn btn-secondary">Export CSV</button>
        <button class="btn btn-primary">Add patient</button>
      </div>
    </section>

    <PatientsFiltersBar
      :search-query="searchQuery"
      :status-filter="statusFilter"
      :date-filter="dateFilter"
      :result-count-label="resultCountLabel"
      @update:search-query="setSearchQuery"
      @update:status-filter="setStatusFilter"
      @update:date-filter="setDateFilter"
    />

    <PatientsTable :patients="filteredPatients" :status-text="statusText" :status-class="statusClass" />
  </div>
</template>

<style scoped>
.page-actions {
  display: flex;
  gap: 16px;
}
</style>