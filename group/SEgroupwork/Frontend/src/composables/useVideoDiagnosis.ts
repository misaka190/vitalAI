import { computed, onBeforeUnmount, ref } from 'vue'

export type DiagnosticImage = {
  id: number
  label: string
  region: string
  imageUrl: string
  note: string
}

export type DiagnosisResult = {
  source: 'api' | 'sample'
  summary: string
  confidence: string
  lesionType: string
  recommendation: string
  findings: string[]
  heatmap?: string
  report?: string
  riskLevel?: string
}

export type ModelHealth = {
  ok: boolean
  loaded: boolean
  modelPath: string | null
  defaultModelPath?: string
  device: string | null
  loadedAt: string | null
  geminiConfigured?: boolean
  geminiModel?: string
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

export type ImagingPatient = {
  name: string
  age: number
  gender: string
  id: string
  department: string
  studyNo: string
}

export type WorkflowSummaryCard = {
  title: string
  value: string
  description: string
  accent: 'primary' | 'warning' | 'success'
}

export function useVideoDiagnosis() {
  const patient: ImagingPatient = {
    name: 'Emily Carter',
    age: 57,
    gender: 'Female',
    id: '#XR-24018',
    department: 'Thoracic Imaging',
    studyNo: 'CXR-2026-05-114',
  }

  const studyImageUrl = ref<string | null>(null)
  const studyImageName = ref('No X-ray uploaded')
  const studyImageMeta = ref('Supports PNG / JPG / JPEG / WEBP. Upload a frontal chest X-ray for triage review.')
  const studyImageFile = ref<File | null>(null)
  const studyImageDataUrl = ref<string | null>(null)
  const requestState = ref<'idle' | 'running' | 'success' | 'error'>('idle')
  const diagnosticImages = ref<DiagnosticImage[]>([])
  const activeImageId = ref<number | null>(null)
  const diagnosisResult = ref<DiagnosisResult | null>(null)
  const apiResponsePreview = ref('')
  const requestLogs = ref([
    '[10:12:08] INFO  Waiting for a chest X-ray upload.',
    '[10:12:11] INFO  Load the default model or choose a .pth/.pt file.',
    '[10:12:15] INFO  Uploaded images will not be diagnosed until you run model inference.',
  ])

  const defaultServiceUrl = import.meta.env.VITE_MODEL_SERVICE_URL ?? 'http://127.0.0.1:7891'
  const apiUrl = ref(localStorage.getItem('vitalai-model-service') ?? defaultServiceUrl)
  const apiKey = ref('')
  const modelName = ref('Local CNN-Transformer')
  const selectedModelFile = ref<File | null>(null)
  const modelFileName = ref('')
  const modelStatusLabel = ref('Model service not checked')
  const isModelLoading = ref(false)
  const health = ref<ModelHealth | null>(null)
  const confidenceThreshold = ref(0.8)

  let objectUrl: string | null = null

  const selectedImage = computed(
    () => diagnosticImages.value.find((image) => image.id === activeImageId.value) ?? diagnosticImages.value[0] ?? null,
  )

  const uploadStateLabel = computed(() => {
    if (requestState.value === 'running') {
      return 'Model analyzing'
    }

    if (diagnosisResult.value) {
      return diagnosisResult.value.source === 'api' ? 'Diagnosis ready' : 'Demo ready'
    }

    if (diagnosticImages.value.length) {
      return 'X-ray uploaded'
    }

    return 'Waiting for upload'
  })

  const requestStateLabel = computed(() => {
    if (requestState.value === 'success') {
      return 'Success'
    }

    if (requestState.value === 'running') {
      return 'Running'
    }

    if (requestState.value === 'error') {
      return 'Error'
    }

    return 'Idle'
  })

  const normalizedBaseUrl = computed(() => apiUrl.value.replace(/\/+$/, ''))
  const healthEndpoint = computed(() => `${normalizedBaseUrl.value}/api/health`)
  const loadModelEndpoint = computed(() => `${normalizedBaseUrl.value}/api/load-model`)
  const loadDefaultModelEndpoint = computed(() => `${normalizedBaseUrl.value}/api/load-default-model`)
  const diagnoseEndpoint = computed(() => `${normalizedBaseUrl.value}/api/diagnose`)
  const hasModelFile = computed(() => selectedModelFile.value !== null)
  const hasModelLoaded = computed(() => health.value?.loaded === true)
  const payloadPreview = computed(() => JSON.stringify(buildApiPayload(false), null, 2))

  const workflowCards = computed<WorkflowSummaryCard[]>(() => [
    {
      title: 'Uploaded study',
      value: diagnosticImages.value.length ? `${diagnosticImages.value.length} image` : 'Awaiting upload',
      description: studyImageUrl.value
        ? `${studyImageName.value} is ready for review.`
        : 'Upload a chest X-ray to start the diagnostic workflow.',
      accent: 'primary',
    },
    {
      title: 'Diagnosis preview',
      value: diagnosisResult.value?.confidence ?? 'Pending',
      description: diagnosisResult.value?.summary ?? 'Run model diagnosis after uploading an image to see real output.',
      accent: 'warning',
    },
    {
      title: 'API status',
      value: hasModelLoaded.value ? 'Model ready' : requestStateLabel.value,
      description: health.value?.ok
        ? `Local service online${health.value.device ? ` on ${health.value.device}` : ''}.`
        : requestLogs.value[0] ?? 'Latest API activity will appear here.',
      accent: 'success',
    },
  ])

  function timestamp() {
    return new Date().toLocaleTimeString('en-GB', { hour12: false })
  }

  function prependLog(message: string) {
    requestLogs.value = [`[${timestamp()}] ${message}`, ...requestLogs.value].slice(0, 6)
  }

  function formatFileSize(bytes: number) {
    if (bytes < 1024 * 1024) {
      return `${(bytes / 1024).toFixed(1)} KB`
    }

    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
  }

  function getFileExtension(fileName: string) {
    const segments = fileName.toLowerCase().split('.')
    return segments.length > 1 ? segments.at(-1) ?? '' : ''
  }

  function inferImageMimeType(file: File) {
    const extension = getFileExtension(file.name)

    if (extension === 'jpg' || extension === 'jpeg') {
      return 'image/jpeg'
    }

    if (extension === 'png') {
      return 'image/png'
    }

    if (extension === 'webp') {
      return 'image/webp'
    }

    return file.type || 'image/*'
  }

  function normalizeImageFile(file: File) {
    const normalizedType = inferImageMimeType(file)

    if (file.type === normalizedType) {
      return { file, normalizedType }
    }

    return {
      file: new File([file], file.name, { type: normalizedType }),
      normalizedType,
    }
  }

  function readFileAsDataUrl(file: File) {
    return new Promise<string>((resolve, reject) => {
      const reader = new FileReader()
      reader.onload = () => resolve(String(reader.result ?? ''))
      reader.onerror = () => reject(new Error('Unable to read the uploaded X-ray image.'))
      reader.readAsDataURL(file)
    })
  }

  function selectImage(imageId: number) {
    activeImageId.value = imageId
  }

  function setServiceBaseUrl(value: string) {
    apiUrl.value = value.trim()
    localStorage.setItem('vitalai-model-service', apiUrl.value)
  }

  function setModelFile(file: File | null) {
    selectedModelFile.value = file
    modelFileName.value = file?.name ?? modelFileName.value

    if (!file) {
      modelStatusLabel.value = health.value?.loaded ? 'Model loaded' : 'Choose a model file'
      return
    }

    modelStatusLabel.value = 'Model file selected'
    prependLog(`INFO  Selected model file ${file.name}.`)
  }

  function createUploadedImage(imageUrl: string): DiagnosticImage {
    return {
      id: 1,
      label: 'Frontal chest X-ray',
      region: 'Thorax',
      imageUrl,
      note: 'Use this uploaded study for triage review, API inference, and reporting handoff.',
    }
  }

  function createPreviewDiagnosis(): DiagnosisResult {
    return {
      source: 'sample',
      summary: 'Preliminary triage flags a focal opacity in the right lower lung.',
      confidence: '88%',
      lesionType: 'Suspected focal airspace opacity',
      recommendation: 'Correlate with symptoms and consider follow-up imaging if clinically indicated.',
      findings: [
        'Patchy increased density projects over the right lower lung zone.',
        'Cardiomediastinal silhouette remains within expected size range.',
        'No pleural effusion or pneumothorax is suggested on this preview.',
      ],
    }
  }

  function applyPreviewDiagnosis(logMessage: string) {
    diagnosisResult.value = createPreviewDiagnosis()
    requestState.value = 'idle'
    apiResponsePreview.value = JSON.stringify(
      {
        summary: 'Preliminary triage flags a focal opacity in the right lower lung.',
        confidence: 0.88,
        lesion_type: 'Suspected focal airspace opacity',
        findings: [
          'Patchy increased density in the right lower lung zone',
          'Cardiomediastinal silhouette is not enlarged',
          'No pleural effusion or pneumothorax is suggested',
        ],
      },
      null,
      2,
    )
    prependLog(logMessage)
  }

  async function onImageUpload(event: Event) {
    const input = event.target as HTMLInputElement
    const rawFile = input.files?.[0]

    if (!rawFile) {
      return
    }

    try {
      const { file, normalizedType } = normalizeImageFile(rawFile)
      const imageDataUrl = await readFileAsDataUrl(file)

      if (objectUrl) {
        URL.revokeObjectURL(objectUrl)
      }

      objectUrl = URL.createObjectURL(file)
      studyImageFile.value = file
      studyImageUrl.value = objectUrl
      studyImageDataUrl.value = imageDataUrl
      studyImageName.value = file.name
      studyImageMeta.value = `${normalizedType} | ${formatFileSize(file.size)}`
      diagnosticImages.value = [createUploadedImage(objectUrl)]
      activeImageId.value = diagnosticImages.value[0]?.id ?? null
      diagnosisResult.value = null
      apiResponsePreview.value = 'Image uploaded. No model inference has run yet.'
      requestState.value = 'idle'
      prependLog(`INFO  Uploaded X-ray ${file.name}. Click Run model diagnosis to call the real model.`)
    } catch (error) {
      requestState.value = 'error'
      apiResponsePreview.value = error instanceof Error ? error.message : 'Unable to process the uploaded X-ray.'
      prependLog(`ERROR ${error instanceof Error ? error.message : 'Unable to process the uploaded X-ray.'}`)
    } finally {
      input.value = ''
    }
  }

  function buildApiPayload(includeImages: boolean) {
    return {
      request_id: `XRAY-${Date.now()}`,
      model: {
        name: modelName.value,
        service_url: normalizedBaseUrl.value,
        loaded: hasModelLoaded.value,
        confidence_threshold: Number(confidenceThreshold.value.toFixed(2)),
      },
      patient_context: {
        patient_id: patient.id,
        study_no: patient.studyNo,
        department: patient.department,
        modality: 'CHEST_XRAY',
      },
      input: {
        image_name: studyImageName.value,
        image_summary: selectedImage.value?.label ?? null,
        image_meta: studyImageMeta.value,
        image_data_url: includeImages ? studyImageDataUrl.value : '[base64 image omitted in preview]',
      },
    }
  }

  function toPercent(value: unknown) {
    if (typeof value === 'number') {
      return value <= 1 ? `${Math.round(value * 100)}%` : `${Math.round(value)}%`
    }

    if (typeof value === 'string' && value.trim()) {
      return value
    }

    return '--'
  }

  function normalizeDiagnosisResponse(payload: unknown): DiagnosisResult {
    const data = (typeof payload === 'object' && payload !== null ? payload : {}) as Record<string, unknown>
    const nested = (typeof data.result === 'object' && data.result !== null ? data.result : {}) as Record<string, unknown>
    const findingsSource = data.findings ?? nested.findings ?? data.lesions ?? nested.lesions
    const findings = Array.isArray(findingsSource)
      ? findingsSource
          .map((item) => {
            if (typeof item === 'string') {
              return item
            }

            if (typeof item === 'object' && item !== null) {
              const record = item as Record<string, unknown>
              return String(record.description ?? record.label ?? JSON.stringify(record))
            }

            return String(item)
          })
          .slice(0, 4)
      : ['Model output is available. Review the uploaded X-ray before final sign-off.']

    return {
      source: 'api',
      summary: String(data.summary ?? nested.summary ?? data.diagnosis ?? 'The model completed the X-ray review.'),
      confidence: toPercent(data.confidence ?? nested.confidence ?? data.score ?? nested.score),
      lesionType: String(data.lesion_type ?? nested.lesion_type ?? data.label ?? nested.label ?? 'Needs review'),
      recommendation: String(
        data.recommendation ??
          nested.recommendation ??
          data.next_step ??
          'Correlate with clinical findings and finalize the radiology impression.',
      ),
      findings,
    }
  }

  function normalizeLocalModelResponse(payload: unknown): DiagnosisResult {
    const data = (typeof payload === 'object' && payload !== null ? payload : {}) as Record<string, unknown>
    const findingsSource = data.findings
    const findings = Array.isArray(findingsSource)
      ? findingsSource.map((item) => String(item)).slice(0, 5)
      : ['Local model completed inference. Review the generated report before sign-off.']
    const probability = typeof data.probability === 'number' ? Math.round(data.probability * 100) : null
    const confidence = typeof data.confidence === 'number' ? `${(data.confidence * 100).toFixed(2)}%` : '--'

    return {
      source: 'api',
      summary: String(data.diagnosis ?? 'Local model inference completed.'),
      confidence,
      lesionType: String(data.riskLevel ?? data.infectionProbabilityText ?? 'Chest X-ray triage'),
      recommendation: String(data.recommendation ?? 'Correlate with symptoms and complete physician review.'),
      findings: probability === null ? findings : [`Pneumonia probability ${probability}%.`, ...findings],
      heatmap: typeof data.heatmap === 'string' ? data.heatmap : undefined,
      report: typeof data.report === 'string' ? data.report : undefined,
      riskLevel: typeof data.riskLevel === 'string' ? data.riskLevel : undefined,
    }
  }

  async function checkModelHealth() {
    try {
      const response = await fetch(healthEndpoint.value)
      const payload = (await response.json()) as ModelHealth
      health.value = payload

      if (!response.ok || !payload.ok) {
        throw new Error(payload.error ?? 'Model service health check failed.')
      }

      modelStatusLabel.value = payload.loaded ? 'Model ready' : 'Service online'
      if (payload.modelPath && !modelFileName.value) {
        modelFileName.value = payload.modelPath
      }
      prependLog(`INFO  Model service online${payload.device ? ` on ${payload.device}` : ''}.`)
    } catch (error) {
      modelStatusLabel.value = 'Service offline'
      prependLog(`ERROR ${error instanceof Error ? error.message : 'Unable to reach the model service.'}`)
    }
  }

  async function loadSelectedModel() {
    if (!selectedModelFile.value) {
      modelStatusLabel.value = 'Choose a model file'
      prependLog('WARN  Choose a .pth or .pt model file before loading.')
      return
    }

    isModelLoading.value = true
    modelStatusLabel.value = 'Loading model'
    prependLog('INFO  Uploading model weights to the local service.')

    try {
      const formData = new FormData()
      formData.append('model', selectedModelFile.value)

      const response = await fetch(loadModelEndpoint.value, {
        method: 'POST',
        body: formData,
      })
      const payload = (await response.json()) as LoadModelPayload

      if (!response.ok || payload.ok === false) {
        throw new Error(payload.error ?? 'Model load failed.')
      }

      health.value = {
        ok: true,
        loaded: true,
        modelPath: payload.modelPath,
        device: payload.device,
        loadedAt: payload.loadedAt,
      }
      modelFileName.value = payload.modelName
      modelStatusLabel.value = 'Model ready'
      prependLog(`INFO  Loaded model ${payload.modelName} on ${payload.device}.`)
    } catch (error) {
      modelStatusLabel.value = 'Model load failed'
      prependLog(`ERROR ${error instanceof Error ? error.message : 'Model load failed.'}`)
    } finally {
      isModelLoading.value = false
    }
  }

  async function loadDefaultModel() {
    isModelLoading.value = true
    modelStatusLabel.value = 'Loading default model'
    prependLog('INFO  Loading bundled default model from the local service.')

    try {
      const response = await fetch(loadDefaultModelEndpoint.value, {
        method: 'POST',
      })
      const payload = (await response.json()) as LoadModelPayload

      if (!response.ok || payload.ok === false) {
        throw new Error(payload.error ?? 'Default model load failed.')
      }

      health.value = {
        ok: true,
        loaded: true,
        modelPath: payload.modelPath,
        device: payload.device,
        loadedAt: payload.loadedAt,
      }
      modelFileName.value = payload.modelName
      modelStatusLabel.value = 'Model ready'
      prependLog(`INFO  Loaded default model ${payload.modelName} on ${payload.device}.`)
    } catch (error) {
      modelStatusLabel.value = 'Default model load failed'
      prependLog(`ERROR ${error instanceof Error ? error.message : 'Default model load failed.'}`)
    } finally {
      isModelLoading.value = false
    }
  }

  async function runApiDiagnosis() {
    if (!diagnosticImages.value.length) {
      requestState.value = 'error'
      prependLog('WARN  Upload a chest X-ray before calling the model API.')
      return
    }

    if (!hasModelLoaded.value) {
      requestState.value = 'error'
      prependLog('WARN  Load the local model before running inference.')
      return
    }

    if (!studyImageFile.value) {
      requestState.value = 'error'
      prependLog('WARN  The uploaded X-ray file is no longer available. Upload it again.')
      return
    }

    requestState.value = 'running'
    prependLog(`INFO  Calling local model endpoint ${diagnoseEndpoint.value}.`)

    try {
      const formData = new FormData()
      formData.append('image', studyImageFile.value)

      const response = await fetch(diagnoseEndpoint.value, {
        method: 'POST',
        body: formData,
      })

      const responseText = await response.text()
      apiResponsePreview.value = responseText

      if (!response.ok) {
        throw new Error(`Endpoint returned ${response.status}: ${responseText.slice(0, 160)}`)
      }

      const parsed = responseText ? JSON.parse(responseText) : {}
      diagnosisResult.value = normalizeLocalModelResponse(parsed)
      requestState.value = 'success'
      prependLog('INFO  Local model inference completed successfully.')
      await checkModelHealth()
    } catch (error) {
      requestState.value = 'error'
      diagnosisResult.value = {
        source: 'api',
        summary: 'Local model inference failed',
        confidence: '--',
        lesionType: 'Needs manual review',
        recommendation: 'Check that the model service is running, the model is loaded, and the uploaded image is valid.',
        findings: ['Use the demo result if you need to continue a UI-only walkthrough.'],
      }
      apiResponsePreview.value = error instanceof Error ? error.message : 'Local model inference failed.'
      prependLog(`ERROR ${error instanceof Error ? error.message : 'Local model inference failed.'}`)
    }
  }

  function runSampleDiagnosis() {
    if (!diagnosticImages.value.length) {
      prependLog('WARN  Upload a chest X-ray before loading the demo diagnosis.')
      return
    }

    applyPreviewDiagnosis('INFO  Demo diagnosis reloaded for the uploaded X-ray.')
  }

  onBeforeUnmount(() => {
    if (objectUrl) {
      URL.revokeObjectURL(objectUrl)
    }
  })

  return {
    patient,
    studyImageUrl,
    studyImageName,
    studyImageMeta,
    requestState,
    diagnosticImages,
    selectedImage,
    diagnosisResult,
    apiResponsePreview,
    requestLogs,
    apiUrl,
    apiKey,
    modelName,
    selectedModelFile,
    modelFileName,
    modelStatusLabel,
    isModelLoading,
    health,
    hasModelFile,
    hasModelLoaded,
    confidenceThreshold,
    uploadStateLabel,
    requestStateLabel,
    payloadPreview,
    workflowCards,
    selectImage,
    onImageUpload,
    setServiceBaseUrl,
    setModelFile,
    checkModelHealth,
    loadSelectedModel,
    loadDefaultModel,
    runApiDiagnosis,
    runSampleDiagnosis,
  }
}
