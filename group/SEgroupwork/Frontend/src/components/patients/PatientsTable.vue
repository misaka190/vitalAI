<script setup lang="ts">
import type { PatientRecord, PatientStatus } from '@/composables/usePatientsDirectory'

defineProps<{
  patients: PatientRecord[]
  statusText: (status: PatientStatus) => string
  statusClass: (status: PatientStatus) => string
}>()
</script>

<template>
  <section class="table-card card">
    <table class="patients-table">
      <thead>
        <tr>
          <th>Patient ID</th>
          <th>Patient details</th>
          <th>Latest exam date</th>
          <th>Total exams</th>
          <th>Diagnostic status</th>
          <th>Actions</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="patient in patients" :key="patient.id">
          <td>
            <span class="record-chip">#{{ patient.patientNo }}</span>
          </td>
          <td>
            <div class="patient-cell">
              <div class="patient-avatar" :style="{ background: patient.color }">{{ patient.name[0] }}</div>
              <div>
                <strong>{{ patient.name }}</strong>
                <p>{{ patient.gender }} | {{ patient.age }} years | {{ patient.condition }}</p>
              </div>
            </div>
          </td>
          <td class="muted">{{ patient.recentDate }}</td>
          <td>
            <div class="exam-count">
              <strong>{{ patient.examCount }}</strong>
              <span></span>
              <span></span>
              <span></span>
            </div>
          </td>
          <td>
            <span class="badge" :class="statusClass(patient.status)">{{ statusText(patient.status) }}</span>
          </td>
          <td>
            <div class="table-actions">
              <router-link to="/dashboard" class="btn btn-sm btn-secondary">Review</router-link>
              <router-link to="/reports" class="btn btn-sm btn-ghost">Report</router-link>
            </div>
          </td>
        </tr>
      </tbody>
    </table>

    <div class="table-footer">
      <span>Rows per page: 10</span>
      <span>1-10 / 1,280</span>
    </div>
  </section>
</template>

<style scoped>
.table-card {
  padding: 24px;
}

.patients-table {
  width: 100%;
  border-collapse: collapse;
}

.patients-table th,
.patients-table td {
  padding: 22px 14px;
  text-align: left;
  border-bottom: 1px solid var(--border-color);
}

.patients-table th {
  color: var(--text-secondary);
  font-size: 14px;
  font-weight: var(--font-weight-semibold);
}

.record-chip {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 96px;
  min-height: 50px;
  border-radius: 16px;
  background: var(--color-primary-light);
  color: var(--color-primary);
  font-weight: var(--font-weight-bold);
}

.patient-cell {
  display: flex;
  align-items: center;
  gap: 16px;
}

.patient-avatar {
  width: 50px;
  height: 50px;
  border-radius: 18px;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 22px;
  font-weight: var(--font-weight-bold);
}

.patient-cell strong {
  display: block;
  margin-bottom: 6px;
  font-size: 18px;
}

.patient-cell p,
.muted {
  color: var(--text-secondary);
}

.exam-count {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.exam-count strong {
  font-size: 18px;
}

.exam-count span {
  width: 4px;
  height: 18px;
  border-radius: 999px;
  background: var(--color-primary);
}

.table-actions {
  display: flex;
  gap: 10px;
}

.table-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 18px;
  color: var(--text-secondary);
}

@media (max-width: 1320px) {
  .patients-table {
    display: block;
    overflow-x: auto;
  }
}
</style>