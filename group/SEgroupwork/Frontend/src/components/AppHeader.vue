<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useTheme } from '@/composables/useTheme'

const { theme, toggle } = useTheme()
const route = useRoute()

const props = defineProps<{
  sidebarCollapsed: boolean
}>()

const topNavItems = [
  { label: 'Dashboard', path: '/dashboard', names: ['dashboard'] },
  { label: 'Analysis', path: '/analysis', names: ['analysis'] },
  { label: 'Patients', path: '/patients', names: ['patients'] },
  { label: 'Reports', path: '/reports', names: ['reports'] },
]

const searchPlaceholders: Record<string, string> = {
  dashboard: 'Search dashboards, reports, or workflows...',
  analysis: 'Search analysis queues, findings, or alerts...',
  patients: 'Search patients, IDs, or conditions...',
  reports: 'Search chest X-ray templates or draft reports...',
  settings: 'Search system settings...',
  help: 'Search help center articles...',
}

const currentRouteName = computed(() => String(route.name ?? 'dashboard'))
const currentPlaceholder = computed(
  () => searchPlaceholders[currentRouteName.value] ?? 'Search workspaces, reports, or patients...',
)

const isActive = (path: string, names: string[]) =>
  route.path === path || names.includes(currentRouteName.value)
</script>

<template>
  <header
    class="app-header"
    :style="{ left: props.sidebarCollapsed ? 'var(--sidebar-collapsed)' : 'var(--sidebar-width)' }"
  >
    <nav class="header-left" aria-label="Top navigation">
      <router-link
        v-for="item in topNavItems"
        :key="item.path"
        :to="item.path"
        class="top-nav-link"
        :class="{ active: isActive(item.path, item.names) }"
      >
        {{ item.label }}
      </router-link>
    </nav>

    <div class="header-center">
      <div class="search-bar">
        <svg width="18" height="18" viewBox="0 0 16 16" fill="none" class="search-icon">
          <circle cx="7" cy="7" r="5" stroke="currentColor" stroke-width="1.5"/>
          <path d="M11 11l3 3" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
        </svg>
        <input
          type="text"
          :placeholder="currentPlaceholder"
          class="search-input"
          aria-label="Global search"
        />
      </div>
    </div>

    <div class="header-right">
      <router-link class="header-link" to="/help">Help Center</router-link>

      <button class="btn btn-icon btn-ghost notification-btn" aria-label="Notifications" title="Notifications">
        <svg width="18" height="18" viewBox="0 0 18 18" fill="none">
          <path d="M13.5 6.75a4.5 4.5 0 10-9 0c0 5.25-2.25 6.75-2.25 6.75h13.5s-2.25-1.5-2.25-6.75zM10.3 15.75a1.5 1.5 0 01-2.6 0" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <span class="notification-dot" style="top: 7px; right: 7px;"></span>
      </button>

      <button
        class="btn btn-icon btn-ghost"
        @click="toggle"
        :aria-label="theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'"
        :title="theme === 'dark' ? 'Light mode' : 'Dark mode'"
      >
        <svg v-if="theme === 'light'" width="18" height="18" viewBox="0 0 18 18" fill="none">
          <circle cx="9" cy="9" r="4" stroke="currentColor" stroke-width="1.5"/>
          <path d="M9 1v2M9 15v2M1 9h2M15 9h2M3.6 3.6l1.4 1.4M13 13l1.4 1.4M3.6 14.4l1.4-1.4M13 5l1.4-1.4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
        </svg>
        <svg v-else width="18" height="18" viewBox="0 0 18 18" fill="none">
          <path d="M15.1 10.4A7 7 0 017.6 2.9 7 7 0 1015.1 10.4z" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </button>

      <router-link class="btn btn-icon btn-ghost" to="/settings" aria-label="System settings" title="System settings">
        <svg width="18" height="18" viewBox="0 0 18 18" fill="none">
          <circle cx="9" cy="9" r="3" stroke="currentColor" stroke-width="1.5"/>
          <path d="M9 1.5v2M9 14.5v2M1.5 9h2M14.5 9h2M3.2 3.2l1.4 1.4M13.4 13.4l1.4 1.4M3.2 14.8l1.4-1.4M13.4 4.6l1.4-1.4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
        </svg>
      </router-link>

      <div class="user-avatar" title="Dr. Sarah Chen">
        <div class="user-copy">
          <span class="user-name">Dr. Sarah Chen</span>
          <span class="user-role text-muted text-xs">Chief Pathologist</span>
        </div>
        <div class="avatar">SC</div>
      </div>
    </div>
  </header>
</template>

<style scoped>
.app-header {
  position: fixed;
  top: 0;
  right: 0;
  height: var(--header-height);
  background: rgba(255, 255, 255, 0.88);
  backdrop-filter: blur(22px);
  border-bottom: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  padding: 0 var(--space-8);
  gap: var(--space-6);
  z-index: var(--z-header);
  transition: left var(--transition-slow), background-color var(--transition-base);
}

.header-left {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  flex-shrink: 0;
}

.top-nav-link {
  padding: 14px 18px;
  border-radius: 18px;
  color: var(--text-secondary);
  font-size: 18px;
  font-weight: var(--font-weight-semibold);
}

.top-nav-link:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.top-nav-link.active {
  background: var(--bg-active);
  color: var(--text-primary);
  box-shadow: inset 0 0 0 1px rgba(37, 99, 235, 0.08);
}

.header-center {
  flex: 1;
  display: flex;
  justify-content: center;
}

.search-bar {
  display: flex;
  align-items: center;
  width: min(100%, 540px);
  background: rgba(246, 249, 255, 0.96);
  border: 1px solid var(--border-color);
  border-radius: 22px;
  padding: 0 var(--space-4);
  height: 60px;
  gap: var(--space-2);
  transition: all var(--transition-fast);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.68);
}

.search-bar:focus-within {
  border-color: var(--color-primary);
  box-shadow: 0 0 0 4px rgba(37, 99, 235, 0.12);
}

.search-icon {
  flex-shrink: 0;
  color: var(--text-muted);
}

.search-input {
  flex: 1;
  border: none;
  background: transparent;
  padding: 0;
  font-size: 18px;
  color: var(--text-primary);
}

.search-input:focus {
  outline: none;
  box-shadow: none;
}

.header-right {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  flex-shrink: 0;
}

.header-link {
  font-size: 18px;
  font-weight: var(--font-weight-semibold);
  color: var(--text-secondary);
}

.header-link:hover {
  color: var(--text-primary);
}

.notification-btn {
  position: relative;
}

.user-avatar {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding-left: var(--space-4);
  border-left: 1px solid var(--border-color);
  cursor: pointer;
}

.user-copy {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 2px;
}

.avatar {
  width: 44px;
  height: 44px;
  border-radius: 16px;
  background: var(--color-primary);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  font-weight: var(--font-weight-semibold);
  flex-shrink: 0;
  box-shadow: var(--shadow-md);
}

.user-name {
  font-size: 18px;
  font-weight: var(--font-weight-bold);
  white-space: nowrap;
}

.user-role {
  white-space: nowrap;
}

@media (max-width: 1380px) {
  .top-nav-link:nth-child(n + 4) {
    display: none;
  }
}

@media (max-width: 1120px) {
  .header-center,
  .header-link,
  .user-copy {
    display: none;
  }
}
</style>
