<script setup lang="ts">
defineProps<{
  insightMetrics: {
    templateMatch: string
    confidence: string
    duration: string
    projection: string
  }
}>()
</script>

<template>
  <aside class="insight-sidebar">
    <div class="insight-head">
      <span>AI insight</span>
      <h3>Chest X-ray profile</h3>
    </div>

    <div class="preview-card">
      <div class="preview-frame">
        <div class="preview-target"></div>
        <span>No chest X-ray preview yet</span>
      </div>
      <p>Reserve this panel for the linked chest radiograph, saliency overlay, or a quick comparison against prior studies.</p>
    </div>

    <div class="metric-card">
      <div class="metric-row">
        <span>Template match</span>
        <strong>{{ insightMetrics.templateMatch }}</strong>
      </div>
      <div class="metric-bar"><span></span></div>
      <div class="metric-row info">
        <span>Confidence</span>
        <strong>{{ insightMetrics.confidence }}</strong>
      </div>
      <div class="metric-row info">
        <span>Processing time</span>
        <strong>{{ insightMetrics.duration }}</strong>
      </div>
      <div class="metric-row info">
        <span>Projection</span>
        <strong>{{ insightMetrics.projection }}</strong>
      </div>
    </div>

    <div class="compare-card">
      <div class="compare-plus">+</div>
      <span>Compare with prior chest radiographs</span>
    </div>
  </aside>
</template>

<style scoped>
.insight-sidebar {
  padding: 24px;
  border-left: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.insight-head span,
.metric-row span,
.preview-card p {
  color: var(--text-secondary);
}

.insight-head h3 {
  margin-top: 8px;
  font-size: 24px;
  line-height: 1.15;
}

.preview-card,
.metric-card,
.compare-card {
  padding: 20px;
  border-radius: 22px;
  background: rgba(248, 251, 255, 0.82);
  border: 1px solid var(--border-color);
}

.preview-frame {
  position: relative;
  min-height: 230px;
  border-radius: 24px;
  background: #1a2a50;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  color: rgba(255, 255, 255, 0.8);
  margin-bottom: 18px;
}

.preview-frame::before {
  content: '';
  position: absolute;
  inset: 18px;
  border-radius: 18px;
  border: 2px dashed rgba(255, 255, 255, 0.16);
}

.preview-target {
  width: 94px;
  height: 94px;
  border-radius: 50%;
  border: 2px solid rgba(255, 255, 255, 0.5);
  position: absolute;
}

.preview-target::before,
.preview-target::after {
  content: '';
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  background: rgba(255, 255, 255, 0.56);
}

.preview-target::before {
  width: 2px;
  height: 70px;
}

.preview-target::after {
  width: 70px;
  height: 2px;
}

.metric-card {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.metric-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.metric-row strong {
  font-size: 18px;
}

.metric-row.info strong {
  font-size: 20px;
}

.metric-bar {
  height: 10px;
  border-radius: 999px;
  background: rgba(36, 89, 211, 0.12);
  overflow: hidden;
}

.metric-bar span {
  display: block;
  width: 99.4%;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, var(--color-primary), #56c8ff);
}

.compare-card {
  min-height: 106px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  color: var(--text-secondary);
  font-weight: var(--font-weight-bold);
}

.compare-plus {
  width: 46px;
  height: 46px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(36, 89, 211, 0.08);
  color: var(--color-primary);
  font-size: 30px;
}
</style>