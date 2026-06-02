import { computed, ref, watch } from 'vue'

export type ReportSection = 'findings' | 'impression' | 'recommendation'

export type ReportTemplate = {
  id: string
  label: string
  group: string
  studyBadge: string
  findings: string
  impression: string
  recommendation: string
}

export type ReportTemplateGroup = {
  group: string
  items: ReportTemplate[]
}

export function useReportsComposer() {
  const templates: ReportTemplate[] = [
    {
      id: 'cxr-normal-pa',
      label: 'Chest X-ray - Normal PA',
      group: 'Chest X-ray templates',
      studyBadge: 'VIEW: PA',
      findings: 'Single frontal chest radiograph obtained in the posteroanterior projection. Cardiomediastinal silhouette is within normal size limits. No focal air-space opacity, pleural effusion, or pneumothorax is identified.',
      impression: 'No acute cardiopulmonary abnormality is seen on this chest radiograph.',
      recommendation: 'Recommend routine clinical follow-up. Consider additional imaging only if symptoms persist or worsen.',
    },
    {
      id: 'cxr-right-lower-lobe-pneumonia',
      label: 'Chest X-ray - Right lower lobe pneumonia',
      group: 'Chest X-ray templates',
      studyBadge: 'VIEW: PA',
      findings: 'Frontal chest radiograph demonstrates patchy to confluent air-space opacity in the right lower lung zone, greatest at the infrahilar and basilar segments. Mild peribronchial interstitial prominence is present. No pleural effusion or pneumothorax is identified.',
      impression: 'Right lower lobe predominant air-space consolidation, most compatible with pneumonia.',
      recommendation: 'Recommend correlation with infectious symptoms and short-interval follow-up chest radiograph after treatment to document resolution.',
    },
    {
      id: 'cxr-bilateral-interstitial-opacity',
      label: 'Chest X-ray - Bilateral interstitial opacity',
      group: 'Chest X-ray templates',
      studyBadge: 'VIEW: AP PORTABLE',
      findings: 'Portable frontal chest radiograph shows diffuse bilateral interstitial and hazy mid-to-lower lung opacities without dense focal lobar consolidation. Cardiomediastinal silhouette is mildly enlarged. No pleural effusion or pneumothorax is evident on this single view.',
      impression: 'Bilateral interstitial-predominant pulmonary opacity pattern, which may reflect atypical infection or edema in the appropriate clinical setting.',
      recommendation: 'Recommend correlation with oxygenation status and laboratory markers. Consider follow-up chest radiograph or CT if clinically indicated.',
    },
    {
      id: 'cxr-left-pleural-effusion',
      label: 'Chest X-ray - Left pleural effusion',
      group: 'Chest X-ray templates',
      studyBadge: 'VIEW: AP',
      findings: 'Frontal chest radiograph demonstrates blunting of the left costophrenic angle with a veiling left basilar opacity, compatible with a small to moderate pleural effusion and adjacent compressive atelectatic change. The right lung remains clear. No pneumothorax is identified.',
      impression: 'Small to moderate left pleural effusion with adjacent left basilar atelectatic opacity.',
      recommendation: 'Recommend correlation with fluid status and consideration of decubitus imaging or ultrasound if thoracentesis planning is required.',
    },
    {
      id: 'cxr-follow-up-improving',
      label: 'Chest X-ray - Follow-up improvement',
      group: 'Chest X-ray templates',
      studyBadge: 'VIEW: PA',
      findings: 'Compared with the prior chest radiograph, previously noted bilateral patchy basilar opacities have decreased in conspicuity. No new focal consolidation is identified. Cardiomediastinal silhouette is stable, and no pleural effusion or pneumothorax is seen.',
      impression: 'Interval improvement in previously described bibasilar pulmonary opacities. No new acute cardiopulmonary finding.',
      recommendation: 'Continue current management and correlate with the patient\'s respiratory recovery. Additional follow-up imaging can be obtained based on clinical course.',
    },
  ]

  const patientSummary = {
    name: 'James Wang',
    patientId: 'P20260045',
    ageGender: '58 / Male',
    examDate: '2026-10-24',
    department: 'Thoracic Radiology',
  }

  const insightMetrics = {
    templateMatch: '98.8%',
    confidence: 'High',
    duration: '1.2 s',
    projection: 'PA view',
  }

  const defaultTemplate = templates[0]!
  const selectedTemplateId = ref('cxr-right-lower-lobe-pneumonia')
  const templateSearch = ref('')
  const activeTab = ref<ReportSection>('findings')
  const statusText = ref('Draft synced')
  const toastMessage = ref('')
  const showToast = ref(false)

  const sections = ref<Record<ReportSection, string>>({
    findings: '',
    impression: '',
    recommendation: '',
  })

  const activeTemplate = computed(() => {
    return templates.find((template) => template.id === selectedTemplateId.value) ?? defaultTemplate
  })

  const groupedTemplates = computed<ReportTemplateGroup[]>(() => {
    const keyword = templateSearch.value.trim()
    const filtered = templates.filter((template) => {
      if (!keyword) {
        return true
      }

      return template.label.includes(keyword) || template.group.includes(keyword)
    })

    return filtered.reduce<ReportTemplateGroup[]>((groups, template) => {
      const currentGroup = groups.find((group) => group.group === template.group)
      if (currentGroup) {
        currentGroup.items.push(template)
        return groups
      }

      groups.push({ group: template.group, items: [template] })
      return groups
    }, [])
  })

  watch(
    activeTemplate,
    (template) => {
      sections.value = {
        findings: template.findings,
        impression: template.impression,
        recommendation: template.recommendation,
      }
      statusText.value = 'Chest X-ray template loaded'
    },
    { immediate: true },
  )

  const currentStudyBadge = computed(() => activeTemplate.value.studyBadge)

  const currentSectionLabel = computed(() => {
    switch (activeTab.value) {
      case 'findings':
        return 'Findings'
      case 'impression':
        return 'Impression'
      default:
        return 'Recommendation'
    }
  })

  const currentSectionContent = computed({
    get: () => sections.value[activeTab.value],
    set: (value: string) => {
      sections.value = { ...sections.value, [activeTab.value]: value }
      statusText.value = 'Unsaved changes'
    },
  })

  function pushToast(message: string) {
    toastMessage.value = message
    showToast.value = true
    window.clearTimeout((pushToast as typeof pushToast & { timer?: number }).timer)
    ;(pushToast as typeof pushToast & { timer?: number }).timer = window.setTimeout(() => {
      showToast.value = false
    }, 2200)
  }

  function appendToActive(text: string) {
    currentSectionContent.value = currentSectionContent.value
      ? `${currentSectionContent.value}\n\n${text}`
      : text
  }

  function setTemplateSearch(value: string) {
    templateSearch.value = value
  }

  function selectTemplate(templateId: string) {
    selectedTemplateId.value = templateId
  }

  function setActiveTab(tab: ReportSection) {
    activeTab.value = tab
  }

  function setCurrentSectionContent(value: string) {
    currentSectionContent.value = value
  }

  function insertKeyword() {
    appendToActive('Correlation with prior chest radiographs and current respiratory symptoms is recommended.')
    pushToast('Keyword inserted')
  }

  function insertMeasurement() {
    appendToActive('Opacity spans approximately 3.1 cm in the craniocaudal dimension on the frontal projection.')
    pushToast('Measurement inserted')
  }

  function handleSave() {
    statusText.value = 'Draft synced'
    pushToast('Draft saved')
  }

  function handlePreview() {
    statusText.value = 'Preview refreshed'
    pushToast('Preview updated')
  }

  function handleSubmit() {
    statusText.value = 'Submitted for review'
    pushToast('Report submitted for review')
  }

  return {
    patientSummary,
    insightMetrics,
    selectedTemplateId,
    templateSearch,
    activeTab,
    statusText,
    toastMessage,
    showToast,
    groupedTemplates,
    currentSectionLabel,
    currentStudyBadge,
    currentSectionContent,
    setTemplateSearch,
    selectTemplate,
    setActiveTab,
    setCurrentSectionContent,
    insertKeyword,
    insertMeasurement,
    handleSave,
    handlePreview,
    handleSubmit,
  }
}