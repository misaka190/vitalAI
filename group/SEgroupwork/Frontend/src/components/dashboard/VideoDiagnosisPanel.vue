<script setup lang="ts">
import { computed, ref } from 'vue'
import type { DiagnosisResult, DiagnosticImage, ModelHealth } from '@/composables/useVideoDiagnosis'

const props = defineProps<{
  studyImageName: string
  uploadStateLabel: string
  requestStateLabel: string
  studyImageUrl: string | null
  selectedImage: DiagnosticImage | null
  diagnosisResult: DiagnosisResult | null
  diagnosticImagesCount: number
  isRunning: boolean
  canRunApi: boolean
  canRunSample: boolean
  apiUrl: string
  apiKey: string
  modelName: string
  selectedModelFile: File | null
  modelFileName: string
  modelStatusLabel: string
  isModelLoading: boolean
  health: ModelHealth | null
  hasModelFile: boolean
  hasModelLoaded: boolean
  confidenceThreshold: number
  payloadPreview: string
  apiResponsePreview: string
  requestLogs: string[]
}>()

const emit = defineEmits<{
  upload: [event: Event]
  'select-model-file': [file: File | null]
  'check-model-health': []
  'load-model': []
  'load-default-model': []
  'run-api': []
  'run-sample': []
  'update:apiUrl': [value: string]
  'update:apiKey': [value: string]
  'update:modelName': [value: string]
  'update:confidenceThreshold': [value: number]
}>()

const modelInput = ref<HTMLInputElement | null>(null)

const apiUrlModel = computed({
  get: () => props.apiUrl,
  set: (value: string) => emit('update:apiUrl', value),
})

function openModelPicker() {
  modelInput.value?.click()
}

function handleModelFileChange(event: Event) {
  const input = event.target as HTMLInputElement
  emit('select-model-file', input.files?.item(0) ?? null)
  input.value = ''
}
</script>

<template>
  <article class="viewer-panel card">
    <div class="viewer-header">
      <div class="stream-tag">
        <span>Chest X-ray Triage</span>
        <strong>{{ props.studyImageName }}</strong>
      </div>

      <div class="viewer-badges">
        <span class="viewer-pill viewer-pill-neutral">{{ props.uploadStateLabel }}</span>
        <span class="viewer-pill viewer-pill-primary">API {{ props.requestStateLabel }}</span>
      </div>
    </div>

    <div class="upload-toolbar">
      <label class="upload-trigger">
        <input type="file" accept="image/png,image/jpeg,image/webp,.png,.jpg,.jpeg,.webp" @change="emit('upload', $event)" />
        Upload X-ray
      </label>
      <button class="btn btn-primary" :disabled="!props.canRunApi || !props.hasModelLoaded" @click="emit('run-api')">
        {{ props.isRunning ? 'Analyzing...' : props.hasModelLoaded ? 'Run model diagnosis' : 'Load model first' }}
      </button>
      <button class="btn btn-secondary" :disabled="!props.canRunSample" @click="emit('run-sample')">Load demo result</button>
    </div>

    <div class="viewer-stage">
      <img v-if="props.studyImageUrl" :src="props.studyImageUrl" :alt="props.studyImageName" class="uploaded-study" />

      <div v-else class="study-placeholder">
        <div class="placeholder-visual" aria-hidden="true">
          <div class="scan-frame">
            <span></span>
            <i></i>
          </div>
        </div>
        <div class="placeholder-copy">
          <strong>Ready for chest X-ray review</strong>
          <p>Load the model, upload one frontal image, then run local and Gemini-assisted inference from this panel.</p>
          <div class="placeholder-steps">
            <span>1 Load model</span>
            <span>2 Upload image</span>
            <span>3 Review report</span>
          </div>
        </div>
      </div>

      <div v-if="props.selectedImage && props.diagnosisResult" class="focus-label">
        {{ props.diagnosisResult.lesionType }}：{{ props.diagnosisResult.confidence }}
      </div>
      <div v-if="props.selectedImage && props.diagnosisResult" class="focus-box"></div>

      <div v-if="props.selectedImage" class="mini-tag">Selected study: {{ props.selectedImage.label }} | {{ props.selectedImage.region }}</div>

      <div class="viewer-metrics">
        <div>
          <span>Uploaded images</span>
          <strong>{{ props.diagnosticImagesCount || '--' }}</strong>
        </div>
        <div>
          <span>Result source</span>
          <strong>{{ props.diagnosisResult ? (props.diagnosisResult.source === 'api' ? 'Real model' : 'Demo') : '--' }}</strong>
        </div>
        <div>
          <span>API status</span>
          <strong>{{ props.requestStateLabel }}</strong>
        </div>
      </div>
    </div>

    <div class="analysis-console">
      <section class="api-config-card">
        <div class="panel-head">
          <div>
            <span class="panel-kicker">Model integration</span>
            <h3>Local model service</h3>
          </div>
          <span class="pill-tag">{{ props.modelStatusLabel }}</span>
        </div>

        <label class="field-label">Model service URL</label>
        <div class="service-row">
          <input v-model="apiUrlModel" type="text" placeholder="http://127.0.0.1:7891" />
          <button class="btn btn-secondary" type="button" @click="emit('check-model-health')">Check</button>
        </div>

        <div class="model-loader">
          <div>
            <span class="field-label compact">Loaded model</span>
            <strong>{{ props.modelFileName || props.health?.modelPath || 'No model selected' }}</strong>
          </div>
          <button class="btn btn-secondary" type="button" :disabled="props.isModelLoading" @click="openModelPicker">
            Choose model
          </button>
          <button class="btn btn-secondary" type="button" :disabled="props.isModelLoading" @click="emit('load-default-model')">
            Load default
          </button>
          <button class="btn btn-primary" type="button" :disabled="!props.hasModelFile || props.isModelLoading" @click="emit('load-model')">
            {{ props.isModelLoading ? 'Loading...' : 'Load model' }}
          </button>
        </div>

        <input
          ref="modelInput"
          class="file-input"
          type="file"
          accept=".pth,.pt"
          @change="handleModelFileChange"
        />

        <div class="config-grid">
          <div>
            <label class="field-label">Runtime device</label>
            <input :value="props.health?.device ?? '--'" type="text" disabled />
          </div>
          <div>
            <label class="field-label">Gemini status</label>
            <input :value="props.health?.geminiConfigured ? props.health.geminiModel || 'Configured' : 'Not configured'" type="text" disabled />
          </div>
        </div>

        <label class="field-label">Request preview</label>
        <pre class="payload-preview">{{ props.payloadPreview }}</pre>
      </section>

      <section class="result-card">
        <div class="panel-head">
          <div>
            <span class="panel-kicker">Diagnosis output</span>
            <h3>{{ props.diagnosisResult?.summary ?? 'Waiting for diagnosis output' }}</h3>
          </div>
          <span class="result-source" :data-source="props.diagnosisResult?.source ?? 'sample'">
            {{ props.diagnosisResult ? (props.diagnosisResult.source === 'api' ? 'Local model' : 'Demo result') : 'Not run' }}
          </span>
        </div>

        <div v-if="props.diagnosisResult" class="diagnosis-grid">
          <article class="diagnosis-stat">
            <span>Finding type</span>
            <strong>{{ props.diagnosisResult.lesionType }}</strong>
          </article>
          <article class="diagnosis-stat">
            <span>Confidence</span>
            <strong>{{ props.diagnosisResult.confidence }}</strong>
          </article>
        </div>

        <div v-if="props.diagnosisResult?.heatmap" class="heatmap-preview">
          <img :src="props.diagnosisResult.heatmap" alt="Model attention heatmap" />
        </div>

        <ul v-if="props.diagnosisResult" class="finding-list">
          <li v-for="finding in props.diagnosisResult.findings" :key="finding">{{ finding }}</li>
        </ul>

        <p v-if="props.diagnosisResult" class="recommendation">{{ props.diagnosisResult.recommendation }}</p>
        <p v-else class="empty-result">Upload a chest X-ray, load a model, then run model diagnosis to get a real inference result.</p>

        <label class="field-label">Raw response / error details</label>
        <pre class="payload-preview response-preview">{{ props.apiResponsePreview || 'API responses or local preview output will appear here.' }}</pre>

        <div class="log-list">
          <p v-for="entry in props.requestLogs" :key="entry">{{ entry }}</p>
        </div>
      </section>
    </div>
  </article>
</template>

<style scoped>
.viewer-panel {
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.viewer-header,
.panel-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
}

.stream-tag span,
.viewer-metrics span,
.panel-kicker,
.field-label,
.recommendation,
.log-list p,
.empty-result,
.diagnosis-stat span {
  color: var(--text-secondary);
  font-size: 14px;
  font-weight: var(--font-weight-semibold);
}

.stream-tag {
  display: inline-flex;
  flex-direction: column;
  gap: 6px;
  padding: 14px 16px;
  border-radius: 18px;
  background: linear-gradient(135deg, rgba(12, 20, 36, 0.92), rgba(16, 72, 105, 0.82));
  color: white;
  max-width: 460px;
}

.stream-tag strong {
  font-size: clamp(20px, 2vw, 28px);
  overflow-wrap: anywhere;
}

.viewer-badges {
  display: flex;
  gap: 12px;
  align-items: center;
  flex-wrap: wrap;
}

.viewer-pill {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 38px;
  padding: 0 14px;
  border-radius: 14px;
  font-weight: var(--font-weight-bold);
  color: white;
}

.viewer-pill-primary {
  background: var(--color-primary);
}

.viewer-pill-neutral {
  background: #4b5563;
}

.upload-toolbar {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.upload-trigger {
  min-height: 46px;
  padding: 0 18px;
  border-radius: 16px;
  background: linear-gradient(135deg, var(--color-primary), var(--color-primary-hover));
  color: var(--text-on-primary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-weight: var(--font-weight-medium);
  cursor: pointer;
}

.upload-trigger input {
  display: none;
}

.viewer-stage {
  position: relative;
  min-height: 360px;
  aspect-ratio: 16 / 8.4;
  border-radius: 24px;
  overflow: hidden;
  background:
    linear-gradient(135deg, rgba(3, 8, 18, 0.96), rgba(15, 30, 52, 0.92)),
    var(--bg-viewer);
}

.uploaded-study,
.study-placeholder {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
}

.uploaded-study {
  object-fit: contain;
  padding: 20px;
  background: #050911;
}

.study-placeholder {
  display: grid;
  grid-template-columns: minmax(200px, 0.9fr) minmax(260px, 1.1fr);
  align-items: center;
  gap: 28px;
  padding: 28px;
  color: white;
  background:
    linear-gradient(rgba(255, 255, 255, 0.045) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.045) 1px, transparent 1px);
  background-size: 28px 28px;
}

.placeholder-visual {
  display: flex;
  justify-content: center;
  width: 100%;
}

.scan-frame {
  width: min(260px, 100%);
  aspect-ratio: 4 / 5;
  border-radius: 22px;
  position: relative;
  background:
    radial-gradient(ellipse at center, rgba(150, 212, 255, 0.26), transparent 58%),
    linear-gradient(180deg, rgba(255, 255, 255, 0.14), rgba(255, 255, 255, 0.035));
  border: 1px solid rgba(181, 220, 255, 0.24);
  box-shadow: inset 0 0 44px rgba(107, 171, 255, 0.16);
}

.scan-frame span,
.scan-frame i {
  position: absolute;
  border-radius: 999px;
  border: 2px solid rgba(202, 233, 255, 0.48);
}

.scan-frame span {
  width: 36%;
  height: 58%;
  left: 18%;
  top: 20%;
  transform: rotate(-8deg);
}

.scan-frame i {
  width: 36%;
  height: 58%;
  right: 18%;
  top: 20%;
  transform: rotate(8deg);
}

.placeholder-copy {
  max-width: 520px;
}

.study-placeholder strong {
  font-size: 28px;
}

.study-placeholder p {
  margin-top: 10px;
  max-width: 520px;
  line-height: 1.7;
  color: rgba(255, 255, 255, 0.72);
}

.placeholder-steps {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 18px;
}

.placeholder-steps span {
  min-height: 34px;
  display: inline-flex;
  align-items: center;
  padding: 0 12px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.14);
  font-size: 13px;
  font-weight: var(--font-weight-semibold);
}

.focus-label {
  position: absolute;
  top: 84px;
  right: 190px;
  padding: 10px 14px;
  border-radius: 14px;
  background: #58c8ff;
  color: #10304a;
  font-weight: var(--font-weight-bold);
  z-index: 2;
}

.focus-box {
  position: absolute;
  top: 120px;
  right: 150px;
  width: 360px;
  height: 200px;
  border-radius: 18px;
  border: 3px dashed #49c2ff;
  background: linear-gradient(180deg, rgba(59, 87, 104, 0.12), rgba(9, 15, 23, 0.04));
}

.mini-tag {
  position: absolute;
  left: 24px;
  bottom: 24px;
  padding: 10px 14px;
  border-radius: 16px;
  background: rgba(9, 14, 22, 0.82);
  color: white;
  font-weight: var(--font-weight-semibold);
}

.viewer-metrics {
  position: absolute;
  right: 24px;
  bottom: 24px;
  display: grid;
  grid-template-columns: repeat(3, minmax(72px, auto));
  gap: 14px;
  padding: 14px 16px;
  border-radius: 18px;
  background: rgba(9, 14, 22, 0.82);
  color: white;
}

.viewer-metrics div {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.viewer-metrics strong {
  font-size: 20px;
}

.analysis-console {
  display: grid;
  grid-template-columns: minmax(280px, 0.86fr) minmax(320px, 1.14fr);
  gap: 14px;
}

.api-config-card,
.result-card {
  padding: 16px;
  border-radius: 18px;
  background: rgba(248, 251, 255, 0.9);
  border: 1px solid var(--border-color);
}

.panel-head h3 {
  margin-top: 6px;
  font-size: 20px;
}

.field-label {
  display: block;
  margin: 16px 0 8px;
}

.config-grid,
.diagnosis-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

.service-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 12px;
}

.model-loader {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto auto auto;
  gap: 12px;
  align-items: end;
  margin-top: 16px;
  padding: 16px;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.72);
  border: 1px solid var(--border-color);
}

.model-loader strong {
  display: block;
  margin-top: 8px;
  color: var(--text-primary);
  overflow-wrap: anywhere;
}

.field-label.compact {
  margin: 0;
}

.file-input {
  display: none;
}

.payload-preview {
  margin-top: 8px;
  padding: 14px;
  border-radius: 18px;
  background: rgba(12, 18, 32, 0.94);
  color: rgba(226, 232, 240, 0.92);
  font-size: 12px;
  line-height: 1.6;
  max-height: 150px;
  overflow: auto;
  white-space: pre-wrap;
  word-break: break-word;
}

.result-source {
  min-height: 36px;
  padding: 0 12px;
  border-radius: 999px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: var(--font-weight-bold);
  background: rgba(59, 130, 246, 0.12);
  color: var(--color-primary);
}

.result-source[data-source='api'] {
  background: rgba(34, 197, 94, 0.16);
  color: #15803d;
}

.diagnosis-grid {
  margin-top: 18px;
}

.diagnosis-stat {
  padding: 14px 16px;
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.78);
  border: 1px solid var(--border-color);
}

.diagnosis-stat strong {
  display: block;
  margin-top: 8px;
  font-size: 24px;
}

.finding-list {
  margin: 18px 0 0;
  padding-left: 18px;
  display: grid;
  gap: 10px;
  line-height: 1.7;
}

.heatmap-preview {
  margin-top: 18px;
  border-radius: 22px;
  overflow: hidden;
  background: #050911;
  min-height: 220px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.heatmap-preview img {
  width: 100%;
  max-height: 340px;
  object-fit: contain;
}

.recommendation {
  margin-top: 16px;
  line-height: 1.8;
}

.empty-result {
  margin-top: 18px;
  line-height: 1.8;
}

.response-preview {
  max-height: 130px;
}

.log-list {
  margin-top: 16px;
  display: grid;
  gap: 8px;
}

.log-list p {
  line-height: 1.7;
}

@media (max-width: 1480px) {
  .analysis-console {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 1100px) {
  .config-grid,
  .diagnosis-grid,
  .service-row,
  .model-loader {
    grid-template-columns: 1fr;
  }

  .viewer-metrics {
    left: 24px;
    right: 24px;
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (max-width: 768px) {
  .viewer-header,
  .upload-toolbar,
  .panel-head {
    flex-direction: column;
    align-items: stretch;
  }

  .viewer-stage {
    min-height: 340px;
    aspect-ratio: auto;
  }

  .study-placeholder {
    grid-template-columns: 1fr;
    text-align: center;
  }

  .placeholder-copy {
    margin: 0 auto;
  }

  .focus-label {
    top: 20px;
    left: 20px;
    right: auto;
  }

  .focus-box {
    top: 68px;
    left: 20px;
    right: 20px;
    width: auto;
    height: 160px;
  }

  .mini-tag,
  .viewer-metrics {
    position: static;
    margin: 16px;
  }

  .viewer-metrics {
    grid-template-columns: 1fr;
  }
}
</style>
