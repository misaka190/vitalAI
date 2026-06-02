<script setup lang="ts">
import type { DiagnosticImage, ImagingPatient } from '@/composables/useVideoDiagnosis'

const props = defineProps<{
  patient: ImagingPatient
  uploadStateLabel: string
  studyImageName: string
  studyImageMeta: string
  diagnosticImages: DiagnosticImage[]
  selectedImageId: number | null
}>()

const emit = defineEmits<{
  'select-image': [imageId: number]
}>()
</script>

<template>
  <article class="patient-archive card">
    <div class="archive-header">
      <div>
        <p class="archive-label">Patient archive</p>
        <h2>Current imaging study</h2>
      </div>
      <span class="badge badge-accent">{{ props.uploadStateLabel }}</span>
    </div>

    <div class="patient-meta-grid">
      <div>
        <span class="meta-label">Name</span>
        <strong>{{ props.patient.name }}</strong>
      </div>
      <div>
        <span class="meta-label">Age</span>
        <strong>{{ props.patient.age }}</strong>
      </div>
      <div>
        <span class="meta-label">Gender</span>
        <strong>{{ props.patient.gender }}</strong>
      </div>
      <div>
        <span class="meta-label">Patient ID</span>
        <strong class="meta-link">{{ props.patient.id }}</strong>
      </div>
      <div>
        <span class="meta-label">Department</span>
        <strong>{{ props.patient.department }}</strong>
      </div>
      <div>
        <span class="meta-label">Study number</span>
        <strong>{{ props.patient.studyNo }}</strong>
      </div>
    </div>

    <div class="archive-divider"></div>

    <div class="study-ingest-card">
      <span class="meta-label">Uploaded X-ray</span>
      <strong>{{ props.studyImageName }}</strong>
      <p>{{ props.studyImageMeta }}</p>
      <div class="study-status-row">
        <span>Model</span>
        <strong>{{ props.uploadStateLabel }}</strong>
      </div>
    </div>

    <div class="keyframe-header">
      <h3>Reviewable images</h3>
      <span>{{ props.diagnosticImages.length ? `${props.diagnosticImages.length} image` : 'Waiting for upload' }}</span>
    </div>

    <div v-if="props.diagnosticImages.length" class="keyframe-list">
      <button
        v-for="image in props.diagnosticImages"
        :key="image.id"
        class="keyframe-item"
        :class="{ active: image.id === props.selectedImageId }"
        @click="emit('select-image', image.id)"
      >
        <img :src="image.imageUrl" :alt="image.label" class="keyframe-thumb" />
        <div class="keyframe-copy">
          <strong>{{ image.label }}</strong>
          <p>{{ image.region }} | {{ image.note }}</p>
        </div>
      </button>
    </div>

    <div v-else class="empty-keyframes">
      <div class="empty-mark" aria-hidden="true"></div>
      <strong>No image in queue</strong>
      <p>Upload a frontal chest X-ray from the review panel to start model inference.</p>
    </div>
  </article>
</template>

<style scoped>
.patient-archive {
  padding: 20px;
  position: sticky;
  top: 18px;
}

.archive-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
}

.archive-label,
.meta-label,
.study-ingest-card p,
.keyframe-copy p,
.empty-keyframes p,
.keyframe-header span {
  color: var(--text-secondary);
  font-size: 14px;
  font-weight: var(--font-weight-semibold);
}

.archive-header h2 {
  margin-top: 6px;
  font-size: 24px;
  line-height: 1.1;
}

.patient-meta-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px;
  margin-top: 20px;
}

.patient-meta-grid div {
  min-height: 76px;
  padding: 12px;
  border-radius: 16px;
  background: rgba(248, 251, 255, 0.78);
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.patient-meta-grid strong {
  font-size: 16px;
  overflow-wrap: anywhere;
}

.meta-link {
  color: var(--color-primary);
}

.archive-divider {
  height: 1px;
  background: var(--border-color);
  margin: 18px 0;
}

.study-ingest-card,
.empty-keyframes {
  padding: 16px;
  border-radius: 18px;
  background: rgba(248, 251, 255, 0.82);
  border: 1px solid var(--border-color);
}

.study-ingest-card strong,
.keyframe-copy strong {
  display: block;
  margin: 8px 0 6px;
  font-size: 17px;
  overflow-wrap: anywhere;
}

.study-status-row {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  margin-top: 14px;
  padding-top: 12px;
  border-top: 1px solid var(--border-color);
  color: var(--text-secondary);
}

.study-status-row strong {
  margin: 0;
  color: var(--text-primary);
  font-size: 14px;
}

.keyframe-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: 18px 0 14px;
}

.keyframe-header h3 {
  font-size: 18px;
}

.keyframe-list {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.keyframe-item {
  width: 100%;
  display: grid;
  grid-template-columns: 92px minmax(0, 1fr);
  gap: 14px;
  padding: 10px;
  border-radius: 18px;
  border: 1px solid var(--border-color);
  background: rgba(255, 255, 255, 0.74);
  text-align: left;
  transition: transform var(--transition-fast), box-shadow var(--transition-fast), border-color var(--transition-fast);
}

.keyframe-item:hover,
.keyframe-item.active {
  transform: translateY(-2px);
  border-color: rgba(37, 99, 235, 0.22);
  box-shadow: var(--shadow-sm);
}

.keyframe-thumb {
  width: 100%;
  aspect-ratio: 1.25;
  object-fit: cover;
  border-radius: 16px;
  background: #111827;
}

.keyframe-copy {
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.empty-keyframes {
  display: grid;
  grid-template-columns: 44px minmax(0, 1fr);
  gap: 8px;
  align-items: center;
}

.empty-keyframes p {
  grid-column: 2;
  line-height: 1.55;
}

.empty-mark {
  width: 44px;
  height: 44px;
  border-radius: 16px;
  background:
    linear-gradient(135deg, rgba(17, 162, 198, 0.18), rgba(36, 89, 211, 0.14)),
    #fff;
  border: 1px solid rgba(17, 162, 198, 0.18);
}

@media (max-width: 1100px) {
  .patient-archive {
    position: static;
  }

  .patient-meta-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@media (max-width: 768px) {
  .archive-header {
    flex-direction: column;
    align-items: stretch;
  }

  .keyframe-item {
    grid-template-columns: 1fr;
  }

  .patient-meta-grid,
  .empty-keyframes {
    grid-template-columns: 1fr;
  }

  .empty-keyframes p {
    grid-column: auto;
  }
}
</style>
