<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useModelApiConsole } from '@/composables/useModelApiConsole'

withDefaults(defineProps<{ embedded?: boolean }>(), {
  embedded: false,
})

const modelInput = ref<HTMLInputElement | null>(null)
const imageInput = ref<HTMLInputElement | null>(null)
const batchInput = ref<HTMLInputElement | null>(null)

const {
  serviceBaseUrl,
  modelFileName,
  selectedFile,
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
} = useModelApiConsole()

function openModelPicker() {
  modelInput.value?.click()
}

function openImagePicker() {
  imageInput.value?.click()
}

function openBatchPicker() {
  batchInput.value?.click()
}

function handleServiceUrlChange(event: Event) {
  setServiceBaseUrl((event.target as HTMLInputElement).value)
}

async function handleFileChange(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.item(0) ?? null
  if (!file) {
    return
  }

  setImageFile(file)
  await runDiagnosis()
  input.value = ''
}

function handleModelFileChange(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.item(0) ?? null
  setModelFile(file)
  input.value = ''
}

async function handleBatchFileChange(event: Event) {
  const input = event.target as HTMLInputElement
  const files = Array.from(input.files ?? [])
  setBatchFiles(files)

  if (files.length) {
    await runBatchDiagnosis()
  }

  input.value = ''
}

async function handleDrop(event: DragEvent) {
  const file = event.dataTransfer?.files.item(0) ?? null
  if (!file) {
    return
  }

  setImageFile(file)
  await runDiagnosis()
}

onMounted(() => {
  void checkHealth()
})
</script>

<template>
  <div class="model-api-page page-shell" :class="{ embedded }">
    <section v-if="!embedded" class="page-hero">
      <div>
        <p class="page-kicker">Model integration</p>
        <div class="hero-inline">
          <h1 class="page-title">肺炎影像模型接入</h1>
          <span class="pill-tag">{{ statusLabel }}</span>
        </div>
        <p class="page-subtitle">先选择本地 .pth/.pt 模型接入前端，再上传胸部X光片，由本地模型与 Gemini 共同生成 AI 辅助综合诊断报告。</p>
      </div>
    </section>

    <section class="integration-layout">
      <article class="upload-card card">
        <div class="panel-title">
          <span>Local model service</span>
          <h2>接入模型</h2>
        </div>

        <label class="field-label" for="service-url">模型服务地址</label>
        <div class="service-row">
          <input
            id="service-url"
            :value="serviceBaseUrl"
            type="text"
            @change="handleServiceUrlChange"
          />
          <button class="btn btn-secondary" type="button" @click="checkHealth()">检测连接</button>
        </div>

        <div class="model-select-panel">
          <div>
            <span class="field-label compact">当前模型文件</span>
            <strong>{{ modelFileName || health?.modelPath || '尚未选择模型' }}</strong>
          </div>
          <div class="model-actions">
            <button class="btn btn-secondary" type="button" :disabled="isModelLoading" @click="openModelPicker">
              选择模型文件
            </button>
            <button
              class="btn btn-primary"
              type="button"
              :disabled="!hasModelFile || isModelLoading"
              @click="loadSelectedModel"
            >
              {{ isModelLoading ? '接入中...' : '接入所选模型' }}
            </button>
          </div>
        </div>

        <input
          ref="modelInput"
          class="file-input"
          type="file"
          accept=".pth,.pt"
          @change="handleModelFileChange"
        />

        <button
          class="drop-zone"
          type="button"
          :disabled="!hasModelLoaded || isRunning"
          @click="openImagePicker"
          @dragover.prevent
          @drop.prevent="handleDrop"
        >
          <img v-if="previewUrl" :src="previewUrl" alt="上传的胸部X光片预览" />
          <span v-else class="drop-placeholder">
            <strong>上传胸部X光片</strong>
            <small>{{ hasModelLoaded ? '选择 JPG、PNG 或 DICOM 导出的影像图片' : '请先接入模型文件' }}</small>
          </span>
        </button>

        <input
          ref="imageInput"
          class="file-input"
          type="file"
          accept="image/*"
          @change="handleFileChange"
        />

        <input
          ref="batchInput"
          class="file-input"
          type="file"
          accept="image/*"
          multiple
          @change="handleBatchFileChange"
        />

        <div class="action-row">
          <button class="btn btn-primary" type="button" :disabled="!hasModelLoaded || isRunning" @click="openImagePicker">
            {{ isRunning ? '模型推理中...' : '上传图像生成报告' }}
          </button>
          <button class="btn btn-secondary" type="button" :disabled="!hasModelLoaded || !hasImage || isRunning" @click="runDiagnosis">
            重新生成报告
          </button>
          <button class="btn btn-secondary" type="button" :disabled="!hasModelLoaded || isBatchRunning" @click="openBatchPicker">
            {{ isBatchRunning ? '批量推理中...' : '批量上传诊断' }}
          </button>
          <button
            class="btn btn-secondary"
            type="button"
            :disabled="!hasModelLoaded || !hasBatchImages || isBatchRunning"
            @click="runBatchDiagnosis"
          >
            重新批量诊断
          </button>
        </div>

        <div class="runtime-panel">
          <span>
            <i class="dot" :class="{ online: health?.ok, offline: !health?.ok }"></i>
            {{ health?.ok ? '服务在线' : '等待连接' }}
          </span>
          <span>模型：{{ hasModelLoaded ? '已接入' : '未接入' }}</span>
          <span>Gemini：{{ health?.geminiConfigured ? health.geminiModel || '已配置' : '未配置' }}</span>
          <span>复核模式：{{ health?.geminiReviewMode ?? '--' }} · 并发 {{ health?.geminiMaxWorkers ?? '--' }}</span>
          <span>批量：{{ batchSummaryLabel }}</span>
          <span>设备：{{ health?.device ?? result?.modelDevice ?? '--' }}</span>
          <span>图像：{{ selectedFile?.name ?? '未上传' }}</span>
        </div>
      </article>

      <article class="report-card card">
        <div class="report-head">
          <div>
            <span>Diagnostic report</span>
            <h2>{{ result ? (result.isPneumoniaSuspected ? '疑似肺炎：是' : '疑似肺炎：否') : '等待诊断报告' }}</h2>
          </div>
          <strong v-if="result">{{ result.riskLevel }}</strong>
        </div>

        <div v-if="result" class="result-grid">
          <div class="metric">
            <span>诊断倾向</span>
            <strong>{{ result.diagnosis }}</strong>
          </div>
          <div class="metric">
            <span>综合肺炎概率</span>
            <strong>{{ probabilityLabel }}</strong>
          </div>
          <div class="metric">
            <span>非肺炎概率</span>
            <strong>{{ (result.normalProbability * 100).toFixed(2) }}%</strong>
          </div>
          <div class="metric">
            <span>综合置信度</span>
            <strong>{{ confidenceLabel }}</strong>
          </div>
          <div class="metric">
            <span>模型一致性</span>
            <strong>{{ result.consensus?.agreement ?? result.infectionProbabilityText }}</strong>
          </div>
          <div class="metric">
            <span>总耗时</span>
            <strong>{{ result.elapsedMs }} ms</strong>
          </div>
        </div>

        <div v-if="result" class="model-compare-grid">
          <article class="compare-panel">
            <span>本地 CNN-Transformer</span>
            <strong>{{ result.localModel?.diagnosis ?? result.diagnosis }}</strong>
            <small>肺炎概率 {{ localProbabilityLabel }} · {{ result.localModel?.riskLevel ?? result.riskLevel }}</small>
          </article>
          <article class="compare-panel">
            <span>Gemini 图像推理</span>
            <strong>{{ result.geminiModel?.available ? result.geminiModel.diagnosis : '未参与综合诊断' }}</strong>
            <small v-if="result.geminiModel?.available">
              肺炎可能性 {{ geminiProbabilityLabel }} · {{ result.geminiModel.riskLevel ?? '待复核' }}
            </small>
            <small v-else>{{ result.geminiModel?.error ?? '未配置 GEMINI_API_KEY' }}</small>
          </article>
        </div>

        <div v-if="result" class="clinical-summary">
          <strong>{{ result.riskInterpretation }}</strong>
          <span>{{ result.recommendation }}</span>
        </div>

        <div v-if="batchResults" class="batch-panel">
          <div class="batch-head">
            <span>Batch diagnosis</span>
            <strong>{{ batchResults.successful }}/{{ batchResults.count }} 完成</strong>
          </div>
          <div class="batch-list">
            <article v-for="item in batchResults.results" :key="item.filename ?? item.timestamp" class="batch-item">
              <div>
                <strong>{{ item.filename ?? '未命名图像' }}</strong>
                <span>{{ item.ok === false ? item.error : item.diagnosis }}</span>
              </div>
              <small v-if="item.ok !== false">
                {{ (item.probability * 100).toFixed(2) }}% · {{ item.riskLevel }} · {{ item.geminiModel?.status ?? 'gemini' }}
              </small>
              <small v-else>处理失败</small>
            </article>
          </div>
        </div>

        <div v-if="result" class="report-body">
          <div class="heatmap-panel">
            <img :src="result.heatmap" alt="模型注意力热力图" />
          </div>
          <div class="report-text">
            <p v-for="line in reportLines" :key="line">{{ line }}</p>
          </div>
        </div>

        <div v-else class="empty-report">
          <span>{{ hasModelLoaded ? '请上传胸部X光片，系统会自动完成推理并在这里生成报告。' : '请先选择并接入模型文件。' }}</span>
        </div>
      </article>
    </section>

    <article class="logs-card card">
      <div class="logs-head">
        <span>运行日志</span>
        <strong>{{ statusLabel }}</strong>
      </div>
      <div class="logs-body">
        <p v-for="entry in logs" :key="entry">{{ entry }}</p>
      </div>
    </article>
  </div>
</template>

<style scoped>
.hero-inline {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.model-api-page.embedded {
  padding: 0;
  gap: 20px;
}

.integration-layout {
  display: grid;
  grid-template-columns: minmax(360px, 0.82fr) minmax(520px, 1.18fr);
  gap: 24px;
}

.upload-card,
.report-card,
.logs-card {
  padding: 24px;
}

.panel-title span,
.report-head span,
.field-label,
.runtime-panel,
.metric span,
.logs-head span,
.logs-body,
.empty-report {
  color: var(--text-secondary);
}

.panel-title h2,
.report-head h2 {
  margin-top: 8px;
  font-size: 30px;
}

.field-label {
  display: block;
  margin: 22px 0 10px;
  font-size: 14px;
  font-weight: var(--font-weight-semibold);
}

.service-row {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 12px;
}

.model-select-panel {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 16px;
  align-items: end;
  margin-top: 18px;
  padding: 18px;
  border: 1px solid var(--border-color);
  border-radius: 20px;
  background: rgba(245, 248, 255, 0.78);
}

.model-select-panel strong {
  display: block;
  margin-top: 8px;
  color: var(--text-primary);
  word-break: break-all;
}

.field-label.compact {
  margin: 0;
}

.model-actions {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  justify-content: flex-end;
}

.drop-zone {
  width: 100%;
  aspect-ratio: 16 / 11;
  margin-top: 22px;
  border: 1px dashed rgba(36, 89, 211, 0.42);
  border-radius: 22px;
  background: rgba(245, 248, 255, 0.86);
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
  transition: border-color var(--transition-fast), box-shadow var(--transition-fast);
}

.drop-zone:disabled {
  cursor: not-allowed;
  opacity: 0.66;
}

.drop-zone:hover,
.drop-zone:focus-visible {
  border-color: var(--color-primary);
  box-shadow: 0 0 0 4px rgba(36, 89, 211, 0.1);
  outline: none;
}

.drop-zone img {
  width: 100%;
  height: 100%;
  object-fit: contain;
  background: #111827;
}

.drop-placeholder {
  display: flex;
  flex-direction: column;
  gap: 10px;
  align-items: center;
  padding: 24px;
  text-align: center;
}

.drop-placeholder strong {
  color: var(--text-primary);
  font-size: 24px;
}

.drop-placeholder small {
  font-size: 14px;
}

.file-input {
  display: none;
}

.action-row {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 20px;
}

.btn:disabled {
  cursor: not-allowed;
  opacity: 0.58;
  transform: none;
}

.runtime-panel {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-top: 22px;
  padding-top: 18px;
  border-top: 1px solid var(--border-color);
  font-size: 14px;
}

.dot {
  display: inline-block;
  width: 10px;
  height: 10px;
  border-radius: 50%;
  margin-right: 8px;
  background: var(--text-muted);
}

.dot.online {
  background: #22c55e;
}

.dot.offline {
  background: #ef5b67;
}

.report-head,
.logs-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
}

.report-head strong {
  min-height: 38px;
  display: inline-flex;
  align-items: center;
  padding: 0 16px;
  border-radius: 999px;
  background: var(--color-warning-light);
  color: var(--color-warning);
}

.result-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
  margin-top: 22px;
}

.model-compare-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
  margin-top: 14px;
}

.metric {
  padding: 18px;
  border-radius: 18px;
  background: rgba(245, 248, 255, 0.9);
  border: 1px solid var(--border-color);
}

.metric span,
.metric strong,
.compare-panel span,
.compare-panel strong,
.compare-panel small {
  display: block;
}

.metric strong {
  margin-top: 8px;
  font-size: 22px;
  color: var(--text-primary);
  word-break: break-word;
}

.compare-panel {
  padding: 18px;
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.78);
  border: 1px solid var(--border-color);
}

.compare-panel span,
.compare-panel small {
  color: var(--text-secondary);
  font-size: 14px;
}

.compare-panel strong {
  margin-top: 8px;
  color: var(--text-primary);
  font-size: 20px;
  word-break: break-word;
}

.compare-panel small {
  margin-top: 10px;
  line-height: 1.6;
  overflow-wrap: anywhere;
}

.clinical-summary {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-top: 18px;
  padding: 18px;
  border-radius: 18px;
  background: rgba(222, 247, 255, 0.62);
  border: 1px solid rgba(17, 162, 198, 0.18);
}

.clinical-summary strong {
  color: var(--text-primary);
}

.clinical-summary span {
  color: var(--text-secondary);
}

.batch-panel {
  margin-top: 18px;
  padding: 18px;
  border-radius: 18px;
  background: rgba(245, 248, 255, 0.9);
  border: 1px solid var(--border-color);
}

.batch-head {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: center;
}

.batch-head span,
.batch-item span,
.batch-item small {
  color: var(--text-secondary);
}

.batch-list {
  display: grid;
  gap: 10px;
  margin-top: 14px;
  max-height: 280px;
  overflow: auto;
}

.batch-item {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 14px;
  align-items: center;
  padding: 12px 14px;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.78);
}

.batch-item div,
.batch-item strong,
.batch-item span,
.batch-item small {
  min-width: 0;
}

.batch-item strong,
.batch-item span {
  display: block;
  overflow-wrap: anywhere;
}

.batch-item span {
  margin-top: 6px;
}

.report-body {
  display: grid;
  grid-template-columns: minmax(260px, 0.9fr) minmax(320px, 1.1fr);
  gap: 20px;
  margin-top: 22px;
}

.heatmap-panel {
  min-height: 340px;
  border-radius: 20px;
  overflow: hidden;
  background: #111827;
  display: flex;
  align-items: center;
  justify-content: center;
}

.heatmap-panel img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.report-text {
  min-height: 340px;
  padding: 20px;
  border-radius: 20px;
  background: #1a2338;
  color: rgba(255, 255, 255, 0.86);
  font-family: Consolas, 'Microsoft YaHei UI', monospace;
  line-height: 1.82;
}

.report-text p + p {
  margin-top: 8px;
}

.empty-report {
  min-height: 420px;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  border-radius: 22px;
  background: rgba(245, 248, 255, 0.76);
  margin-top: 22px;
  padding: 24px;
}

.logs-body {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding-top: 18px;
  margin-top: 16px;
  border-top: 1px solid var(--border-color);
  font-family: Consolas, 'Microsoft YaHei UI', monospace;
}

@media (max-width: 1320px) {
  .integration-layout,
  .report-body {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 760px) {
  .service-row,
  .model-select-panel,
  .result-grid,
  .model-compare-grid {
    grid-template-columns: 1fr;
  }

  .model-actions {
    justify-content: stretch;
  }

  .model-actions .btn {
    flex: 1;
  }

  .batch-item {
    grid-template-columns: 1fr;
  }

  .panel-title h2,
  .report-head h2 {
    font-size: 24px;
  }
}
</style>
