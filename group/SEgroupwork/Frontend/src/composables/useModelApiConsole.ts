import { computed, ref } from 'vue'

type HealthPayload = {
  ok: boolean
  loaded: boolean
  modelPath: string | null
  defaultModelPath?: string
  device: string | null
  loadedAt: string | null
  geminiConfigured?: boolean
  geminiModel?: string
  geminiReviewMode?: string
  geminiMaxWorkers?: number
  localBatchSize?: number
  diagnosisCacheSize?: number
  geminiCacheSize?: number
  error?: string
}

type LoadModelPayload = {
  ok?: boolean
  modelName: string
  modelPath: string
  device: string
  loadedAt: string
  error?: string
}

export type DiagnosisResult = {
  diagnosis: string
  isPneumoniaSuspected: boolean
  riskLevel: string
  riskInterpretation: string
  probability: number
  normalProbability: number
  confidence: number
  infectionProbabilityText: string
  findings: string[]
  impression: string[]
  recommendation: string
  timestamp: string
  elapsedMs: number
  report: string
  heatmap: string
  modelDevice: string
  modelLoadedAt: string | null
  modelPath?: string | null
  localModel?: {
    diagnosis: string
    probability: number
    normalProbability: number
    confidence: number
    riskLevel: string
    elapsedMs: number
    device: string
    modelPath?: string | null
  }
  geminiModel?: {
    available: boolean
    status: string
    model: string
    elapsedMs: number
    diagnosis?: string
    pneumoniaLikelihood?: number | null
    riskLevel?: string
    quality?: string
    findings?: string[]
    impression?: string[]
    recommendation?: string
    error?: string
  }
  consensus?: {
    diagnosis: string
    probability: number
    confidence: number
    riskLevel: string
    agreement: string
  }
  error?: string
}

export type BatchDiagnosisPayload = {
  ok: boolean
  count: number
  successful: number
  failed: number
  elapsedMs: number
  results: Array<DiagnosisResult & { ok?: boolean; filename?: string; error?: string }>
  error?: string
}

export function useModelApiConsole() {
  const defaultServiceUrl = import.meta.env.VITE_MODEL_SERVICE_URL ?? 'http://127.0.0.1:7891'
  const serviceBaseUrl = ref(localStorage.getItem('vitalai-model-service') ?? defaultServiceUrl)
  const selectedModelFile = ref<File | null>(null)
  const modelFileName = ref('')
  const selectedFile = ref<File | null>(null)
  const selectedBatchFiles = ref<File[]>([])
  const previewUrl = ref('')
  const result = ref<DiagnosisResult | null>(null)
  const batchResults = ref<BatchDiagnosisPayload | null>(null)
  const statusLabel = ref('等待选择模型')
  const isModelLoading = ref(false)
  const isRunning = ref(false)
  const isBatchRunning = ref(false)
  const health = ref<HealthPayload | null>(null)
  const logs = ref([
    '[系统] 请先选择 .pth/.pt 模型文件并接入前端。',
    '[系统] 模型加载成功后，再上传胸部X光片生成报告。',
  ])

  let currentObjectUrl = ''

  const normalizedBaseUrl = computed(() => serviceBaseUrl.value.replace(/\/+$/, ''))
  const healthEndpoint = computed(() => `${normalizedBaseUrl.value}/api/health`)
  const loadModelEndpoint = computed(() => `${normalizedBaseUrl.value}/api/load-model`)
  const diagnoseEndpoint = computed(() => `${normalizedBaseUrl.value}/api/diagnose`)
  const diagnoseBatchEndpoint = computed(() => `${normalizedBaseUrl.value}/api/diagnose-batch`)
  const hasModelFile = computed(() => selectedModelFile.value !== null)
  const hasModelLoaded = computed(() => health.value?.loaded === true)
  const hasImage = computed(() => selectedFile.value !== null)
  const hasBatchImages = computed(() => selectedBatchFiles.value.length > 0)
  const reportLines = computed(() => result.value?.report.split('\n') ?? [])
  const confidenceLabel = computed(() => (result.value ? `${(result.value.confidence * 100).toFixed(2)}%` : '--'))
  const probabilityLabel = computed(() => (result.value ? `${(result.value.probability * 100).toFixed(2)}%` : '--'))
  const localProbabilityLabel = computed(() =>
    result.value?.localModel ? `${(result.value.localModel.probability * 100).toFixed(2)}%` : '--',
  )
  const geminiProbabilityLabel = computed(() => {
    const likelihood = result.value?.geminiModel?.pneumoniaLikelihood
    return typeof likelihood === 'number' ? `${(likelihood * 100).toFixed(2)}%` : '--'
  })
  const batchSummaryLabel = computed(() => {
    if (!batchResults.value) {
      return selectedBatchFiles.value.length ? `${selectedBatchFiles.value.length} 张待处理` : '尚未选择批量图像'
    }
    return `${batchResults.value.successful}/${batchResults.value.count} 完成 · ${batchResults.value.elapsedMs} ms`
  })

  function prependLog(message: string) {
    const timestamp = new Date().toLocaleTimeString('zh-CN', { hour12: false })
    logs.value = [`[${timestamp}] ${message}`, ...logs.value].slice(0, 8)
  }

  function setServiceBaseUrl(value: string) {
    serviceBaseUrl.value = value.trim()
    localStorage.setItem('vitalai-model-service', serviceBaseUrl.value)
  }

  function setImageFile(file: File | null) {
    if (currentObjectUrl) {
      URL.revokeObjectURL(currentObjectUrl)
      currentObjectUrl = ''
    }

    selectedFile.value = file
    result.value = null
    batchResults.value = null

    if (!file) {
      previewUrl.value = ''
      statusLabel.value = '等待上传图像'
      return
    }

    currentObjectUrl = URL.createObjectURL(file)
    previewUrl.value = currentObjectUrl
    statusLabel.value = '图像已载入，准备推理'
    prependLog(`已载入图像 ${file.name}`)
  }

  function setModelFile(file: File | null) {
    selectedModelFile.value = file
    modelFileName.value = file?.name ?? ''
    result.value = null

    if (!file) {
      statusLabel.value = '等待选择模型'
      return
    }

    statusLabel.value = '模型文件已选择'
    prependLog(`已选择模型文件 ${file.name}`)
  }

  function setBatchFiles(files: File[]) {
    selectedBatchFiles.value = files
    batchResults.value = null

    if (!files.length) {
      prependLog('未选择批量图像')
      return
    }

    prependLog(`已选择 ${files.length} 张图像，准备批量诊断`)
  }

  async function checkHealth(updateStatus = true) {
    try {
      const response = await fetch(healthEndpoint.value)
      const payload = (await response.json()) as HealthPayload
      health.value = payload

      if (!response.ok || !payload.ok) {
        throw new Error(payload.error ?? '模型服务健康检查失败')
      }

      if (updateStatus) {
        statusLabel.value = payload.loaded ? '模型已接入，可上传图像' : '模型服务在线，请选择模型文件'
      }
      prependLog(`模型服务在线${payload.device ? `，设备 ${payload.device}` : ''}`)
    } catch (error) {
      const message = error instanceof Error ? error.message : '无法连接模型服务'
      if (updateStatus) {
        statusLabel.value = '模型服务未连接'
      }
      prependLog(`连接失败：${message}`)
    }
  }

  async function loadSelectedModel() {
    if (!selectedModelFile.value) {
      statusLabel.value = '请先选择模型文件'
      prependLog('未选择模型文件，接入请求已取消')
      return
    }

    isModelLoading.value = true
    statusLabel.value = '模型接入中'
    prependLog('开始上传并加载模型权重')

    try {
      const formData = new FormData()
      formData.append('model', selectedModelFile.value)

      const response = await fetch(loadModelEndpoint.value, {
        method: 'POST',
        body: formData,
      })
      const payload = (await response.json()) as LoadModelPayload

      if (!response.ok || payload.ok === false) {
        throw new Error(payload.error ?? '模型接入失败')
      }

      health.value = {
        ok: true,
        loaded: true,
        modelPath: payload.modelPath,
        device: payload.device,
        loadedAt: payload.loadedAt,
      }
      modelFileName.value = payload.modelName
      statusLabel.value = '模型已接入，可上传图像'
      prependLog(`模型接入成功：${payload.modelName}，设备 ${payload.device}`)
    } catch (error) {
      const message = error instanceof Error ? error.message : '模型接入失败'
      statusLabel.value = '模型接入失败'
      prependLog(`模型接入失败：${message}`)
    } finally {
      isModelLoading.value = false
    }
  }

  async function runDiagnosis() {
    if (!hasModelLoaded.value) {
      statusLabel.value = '请先接入模型文件'
      prependLog('尚未加载模型，推理请求已取消')
      return
    }

    if (!selectedFile.value) {
      statusLabel.value = '请先上传胸部X光片'
      prependLog('未选择图像，推理请求已取消')
      return
    }

    isRunning.value = true
    statusLabel.value = '模型推理中'
    prependLog('开始上传图像并执行模型推理')

    try {
      const formData = new FormData()
      formData.append('image', selectedFile.value)

      const response = await fetch(diagnoseEndpoint.value, {
        method: 'POST',
        body: formData,
      })
      const payload = (await response.json()) as DiagnosisResult & { ok?: boolean }

      if (!response.ok || payload.ok === false) {
        throw new Error(payload.error ?? '模型推理失败')
      }

      result.value = payload
      statusLabel.value = '诊断报告已生成'
      prependLog(`综合报告生成完成：${payload.diagnosis}，一致性 ${payload.consensus?.agreement ?? '待复核'}`)
      await checkHealth(false)
    } catch (error) {
      const message = error instanceof Error ? error.message : '模型推理失败'
      statusLabel.value = '报告生成失败'
      prependLog(`推理失败：${message}`)
    } finally {
      isRunning.value = false
    }
  }

  async function runBatchDiagnosis() {
    if (!hasModelLoaded.value) {
      statusLabel.value = '请先接入模型文件'
      prependLog('尚未加载模型，批量推理请求已取消')
      return
    }

    if (!selectedBatchFiles.value.length) {
      statusLabel.value = '请先选择批量图像'
      prependLog('未选择批量图像，推理请求已取消')
      return
    }

    isBatchRunning.value = true
    statusLabel.value = '批量模型推理中'
    prependLog(`开始批量推理 ${selectedBatchFiles.value.length} 张图像`)

    try {
      const formData = new FormData()
      selectedBatchFiles.value.forEach((file) => formData.append('images', file))

      const response = await fetch(diagnoseBatchEndpoint.value, {
        method: 'POST',
        headers: {
          'X-Include-Heatmap': 'false',
        },
        body: formData,
      })
      const payload = (await response.json()) as BatchDiagnosisPayload

      if (!response.ok || payload.ok === false) {
        throw new Error(payload.error ?? '批量模型推理失败')
      }

      batchResults.value = payload
      result.value = payload.results.find((item) => item.ok !== false) ?? null
      statusLabel.value = '批量诊断完成'
      prependLog(`批量诊断完成：成功 ${payload.successful} 张，失败 ${payload.failed} 张`)
      await checkHealth(false)
    } catch (error) {
      const message = error instanceof Error ? error.message : '批量模型推理失败'
      statusLabel.value = '批量诊断失败'
      prependLog(`批量推理失败：${message}`)
    } finally {
      isBatchRunning.value = false
    }
  }

  return {
    serviceBaseUrl,
    selectedModelFile,
    modelFileName,
    selectedFile,
    selectedBatchFiles,
    previewUrl,
    result,
    batchResults,
    statusLabel,
    isModelLoading,
    isRunning,
    isBatchRunning,
    health,
    logs,
    hasModelFile,
    hasModelLoaded,
    hasImage,
    hasBatchImages,
    reportLines,
    confidenceLabel,
    probabilityLabel,
    localProbabilityLabel,
    geminiProbabilityLabel,
    batchSummaryLabel,
    setServiceBaseUrl,
    setModelFile,
    setImageFile,
    setBatchFiles,
    checkHealth,
    loadSelectedModel,
    runDiagnosis,
    runBatchDiagnosis,
  }
}
