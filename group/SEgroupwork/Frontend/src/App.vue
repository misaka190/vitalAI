<script setup lang="ts">
import { ref } from 'vue'
import AppSidebar from '@/components/AppSidebar.vue'
import AppHeader from '@/components/AppHeader.vue'

const sidebarCollapsed = ref(false)
</script>

<template>
  <div class="app-layout">
    <AppSidebar v-model:collapsed="sidebarCollapsed" />
    <AppHeader :sidebarCollapsed="sidebarCollapsed" />
    <main
      class="app-content"
      :style="{
        marginLeft: sidebarCollapsed ? 'var(--sidebar-collapsed)' : 'var(--sidebar-width)',
      }"
    >
      <router-view />
    </main>
  </div>
</template>

<style scoped>
.app-layout {
  height: 100vh;
  overflow: hidden;
  background:
    radial-gradient(circle at top left, rgba(201, 223, 255, 0.82), transparent 34%),
    radial-gradient(circle at top right, rgba(230, 239, 255, 0.92), transparent 38%),
    var(--bg-body);
}

.app-content {
  margin-top: var(--header-height);
  height: calc(100vh - var(--header-height));
  overflow: auto;
  transition: margin-left var(--transition-slow);
  background: transparent;
}
</style>
