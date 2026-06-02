export type AnalysisSeverity = 'high' | 'medium' | 'low'
export type PipelineStatus = 'completed' | 'active' | 'pending'

export type AnalysisQueueItem = {
  id: string
  patient: string
  status: string
  eta: string
  severity: AnalysisSeverity
}

export type AnalysisPipelineStep = {
  title: string
  detail: string
  status: PipelineStatus
}

export type AnalysisSummaryCard = {
  label: string
  value: string
  hint: string
}

export function useAnalysisWorkspace() {
  const queue: AnalysisQueueItem[] = [
    { id: 'AI-2048', patient: 'James Wang / Head CT', status: 'Segmentation complete', eta: '1.2s', severity: 'high' },
    { id: 'AI-2049', patient: 'Fiona Liu / Brain MRI', status: 'Inference running', eta: '2.8s', severity: 'medium' },
    { id: 'AI-2050', patient: 'Michael Chen / Chest CT', status: 'Queued', eta: '5.1s', severity: 'low' },
  ]

  const pipelineSteps: AnalysisPipelineStep[] = [
    { title: 'Imaging intake and parsing', detail: 'DICOM receipt, indexing, and patient association', status: 'completed' },
    { title: 'AI lesion segmentation', detail: 'Masks, heatmaps, and geometry metrics generated together', status: 'completed' },
    { title: 'Structured report drafting', detail: 'An editable draft is generated with the LLM template set', status: 'active' },
    { title: 'Review and sign-off', detail: 'Manual review comments and status tracking remain available', status: 'pending' },
  ]

  const alerts = [
    '2 low-confidence results are waiting for manual review.',
    'Research export passed anonymization validation.',
    'Redis hot-case cache hit rate is 96.2%.',
  ]

  const summaryCards: AnalysisSummaryCard[] = [
    { label: 'Studies analyzed today', value: '84', hint: '+12% versus yesterday' },
    { label: 'Clinician acceptance rate', value: '92%', hint: 'LLM suggestions accepted 31 times' },
    { label: 'Average response latency', value: '1.9s', hint: 'FastAPI gateway remains stable' },
  ]

  const confidenceScore = '0.94'
  const auditStatus = 'Online'

  return {
    queue,
    pipelineSteps,
    alerts,
    summaryCards,
    confidenceScore,
    auditStatus,
  }
}