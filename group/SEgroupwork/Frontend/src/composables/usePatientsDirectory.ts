import { computed, ref } from 'vue'

export type PatientStatus = 'completed' | 'review' | 'priority'
export type StatusFilter = 'all' | PatientStatus
export type DateFilter = 'all' | 'week' | 'month'

export type PatientRecord = {
  id: string
  patientNo: string
  name: string
  gender: string
  age: number
  recentDate: string
  examCount: number
  status: PatientStatus
  color: string
  condition: string
}

export function usePatientsDirectory() {
  const searchQuery = ref('')
  const statusFilter = ref<StatusFilter>('all')
  const dateFilter = ref<DateFilter>('all')

  const patients: PatientRecord[] = [
    { id: '1', patientNo: 'PX-8821', name: 'Olivia Li', gender: 'Female', age: 42, recentDate: '2026-10-24', examCount: 12, status: 'completed', color: 'linear-gradient(180deg, #8c755c, #5c4634)', condition: 'Gastroscopy follow-up' },
    { id: '2', patientNo: 'PX-9042', name: 'Daniel Zhou', gender: 'Male', age: 58, recentDate: '2026-10-26', examCount: 3, status: 'review', color: 'linear-gradient(180deg, #264d68, #23465b)', condition: 'Contrast-enhanced brain MRI' },
    { id: '3', patientNo: 'PX-7119', name: 'Grace Chen', gender: 'Female', age: 31, recentDate: '2026-10-27', examCount: 1, status: 'priority', color: 'linear-gradient(180deg, #f24a7f, #8f4ae8)', condition: 'Lung nodule screening' },
    { id: '4', patientNo: 'PX-6632', name: 'James Wang', gender: 'Male', age: 74, recentDate: '2026-10-28', examCount: 24, status: 'completed', color: 'linear-gradient(180deg, #8f7b55, #6d5934)', condition: 'Stroke review' },
    { id: '5', patientNo: 'PX-6604', name: 'Sophia Zhao', gender: 'Female', age: 47, recentDate: '2026-10-29', examCount: 8, status: 'review', color: 'linear-gradient(180deg, #1f9fb2, #1f7cd0)', condition: 'Gastric body lesion follow-up' },
    { id: '6', patientNo: 'PX-6521', name: 'Victor Liu', gender: 'Male', age: 53, recentDate: '2026-10-30', examCount: 17, status: 'completed', color: 'linear-gradient(180deg, #5248ff, #2459d3)', condition: 'Chest CT' },
  ]

  const filteredPatients = computed(() => {
    return patients.filter((patient) => {
      const matchesSearch =
        !searchQuery.value ||
        patient.name.includes(searchQuery.value) ||
        patient.patientNo.toLowerCase().includes(searchQuery.value.toLowerCase()) ||
        patient.condition.includes(searchQuery.value)

      const matchesStatus = statusFilter.value === 'all' || patient.status === statusFilter.value
      const matchesDate =
        dateFilter.value === 'all' ||
        (dateFilter.value === 'week' && ['2026-10-24', '2026-10-26', '2026-10-27'].includes(patient.recentDate)) ||
        (dateFilter.value === 'month' && patient.recentDate.startsWith('2026-10'))

      return matchesSearch && matchesStatus && matchesDate
    })
  })

  const resultCountLabel = computed(() => `Showing ${filteredPatients.value.length} of 1,280 patients`)

  function setSearchQuery(value: string) {
    searchQuery.value = value
  }

  function setStatusFilter(value: StatusFilter) {
    statusFilter.value = value
  }

  function setDateFilter(value: DateFilter) {
    dateFilter.value = value
  }

  function statusText(status: PatientStatus) {
    switch (status) {
      case 'completed':
        return 'Completed'
      case 'review':
        return 'Needs review'
      default:
        return 'High priority'
    }
  }

  function statusClass(status: PatientStatus) {
    switch (status) {
      case 'completed':
        return 'badge-primary'
      case 'review':
        return 'badge-warning'
      default:
        return 'badge-danger'
    }
  }

  return {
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
  }
}