<script setup lang="ts">
import { useRoute } from 'vue-router'

const props = defineProps<{ collapsed: boolean }>()
const emit = defineEmits<{ 'update:collapsed': [value: boolean] }>()

const route = useRoute()

const navItems = [
  { icon: 'dashboard', label: 'Dashboard', path: '/dashboard', badge: 0 },
  { icon: 'analysis', label: 'Analysis', path: '/analysis', badge: 0 },
  { icon: 'patients', label: 'Patients', path: '/patients', badge: 3 },
  { icon: 'reports', label: 'Reports', path: '/reports', badge: 0 },
]

const bottomItems = [
  { icon: 'settings', label: 'Settings', path: '/settings' },
  { icon: 'help', label: 'Help Center', path: '/help' },
]

const isActive = (path: string) => route.path === path || route.path.startsWith(`${path}/`)
</script>

<template>
  <aside class="sidebar" :class="{ collapsed: props.collapsed }">
    <div class="sidebar-logo">
      <div class="logo-icon">
        <svg width="30" height="30" viewBox="0 0 30 30" fill="none">
          <rect width="30" height="30" rx="9" fill="var(--color-primary)"/>
          <path d="M9 8.5h12v13H9z" stroke="#fff" stroke-width="1.8"/>
          <path d="M12 13h6M12 16h6" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/>
        </svg>
      </div>
      <transition name="fade">
        <div v-if="!collapsed" class="logo-copy">
          <span class="logo-text">ClinicalNexus <span class="logo-accent">v2</span></span>
          <span class="logo-subtitle">ACTIVE INSTANCE</span>
        </div>
      </transition>
    </div>

    <div class="nav-section-label" v-if="!collapsed">CORE WORKSPACE</div>

    <nav class="sidebar-nav" role="navigation" aria-label="Primary navigation">
      <router-link
        v-for="item in navItems"
        :key="item.path"
        :to="item.path"
        class="nav-item"
        :class="{ active: isActive(item.path) }"
        :aria-label="item.label"
        :title="collapsed ? item.label : undefined"
      >
        <span class="nav-icon" :data-icon="item.icon">
          <svg v-if="item.icon === 'dashboard'" width="20" height="20" viewBox="0 0 20 20" fill="none">
            <rect x="2.5" y="2.5" width="6" height="6" rx="1.5" stroke="currentColor" stroke-width="1.5"/>
            <rect x="11.5" y="2.5" width="6" height="6" rx="1.5" stroke="currentColor" stroke-width="1.5"/>
            <rect x="2.5" y="11.5" width="6" height="6" rx="1.5" stroke="currentColor" stroke-width="1.5"/>
            <rect x="11.5" y="11.5" width="6" height="6" rx="1.5" stroke="currentColor" stroke-width="1.5"/>
          </svg>
          <svg v-else-if="item.icon === 'analysis'" width="20" height="20" viewBox="0 0 20 20" fill="none">
            <circle cx="10" cy="10" r="7" stroke="currentColor" stroke-width="1.5"/>
            <path d="M10 5v5l3 3" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
          <svg v-else-if="item.icon === 'patients'" width="20" height="20" viewBox="0 0 20 20" fill="none">
            <circle cx="10" cy="6" r="3" stroke="currentColor" stroke-width="1.5"/>
            <path d="M4 17c0-3.3 2.7-6 6-6s6 2.7 6 6" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
          </svg>
          <svg v-else-if="item.icon === 'reports'" width="20" height="20" viewBox="0 0 20 20" fill="none">
            <rect x="3" y="2" width="14" height="16" rx="2" stroke="currentColor" stroke-width="1.5"/>
            <path d="M7 7h6M7 10h6M7 13h4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
          </svg>
          <svg v-else width="20" height="20" viewBox="0 0 20 20" fill="none">
            <path d="M4 6h12M4 10h8M4 14h4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>
            <path d="M14 4l2 2-2 2" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
          <span v-if="item.badge" class="notification-dot"></span>
        </span>
        <transition name="fade">
          <span v-if="!collapsed" class="nav-label">{{ item.label }}</span>
        </transition>
        <transition name="fade">
          <span v-if="!collapsed && item.badge" class="nav-badge badge badge-danger">{{ item.badge }}</span>
        </transition>
      </router-link>
    </nav>

    <div class="sidebar-spacer"></div>

    <div class="nav-section-label" v-if="!collapsed">ADMINISTRATION</div>

    <nav class="sidebar-nav sidebar-bottom" aria-label="Settings navigation">
      <router-link
        v-for="item in bottomItems"
        :key="item.path"
        :to="item.path"
        class="nav-item"
        :class="{ active: isActive(item.path) }"
        :aria-label="item.label"
        :title="collapsed ? item.label : undefined"
      >
        <span class="nav-icon">
          <svg v-if="item.icon === 'settings'" width="20" height="20" viewBox="0 0 20 20" fill="none">
            <circle cx="10" cy="10" r="3" stroke="currentColor" stroke-width="1.5"/>
            <path d="M10 2v2M10 16v2M2 10h2M16 10h2M4.2 4.2l1.4 1.4M14.4 14.4l1.4 1.4M4.2 15.8l1.4-1.4M14.4 5.6l1.4-1.4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
          </svg>
          <svg v-else width="20" height="20" viewBox="0 0 20 20" fill="none">
            <circle cx="10" cy="10" r="7" stroke="currentColor" stroke-width="1.5"/>
            <path d="M10 13v.01M10 7a2 2 0 011.7 3.04c-.4.56-1.7 1.2-1.7 1.96" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
          </svg>
        </span>
        <transition name="fade">
          <span v-if="!collapsed" class="nav-label">{{ item.label }}</span>
        </transition>
      </router-link>
    </nav>

    <div class="sidebar-cta" v-if="!collapsed">
      <router-link to="/dashboard" class="deploy-btn">Open model workspace</router-link>
      <div class="system-status">
        <span class="status-dot"></span>
        <span>System Status: Healthy</span>
      </div>
    </div>

    <button
      class="sidebar-toggle"
      @click="emit('update:collapsed', !collapsed)"
      :aria-label="collapsed ? 'Expand sidebar' : 'Collapse sidebar'"
    >
      <svg width="16" height="16" viewBox="0 0 16 16" fill="none" :style="{ transform: collapsed ? 'rotate(180deg)' : '' }">
        <path d="M10 12L6 8l4-4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
    </button>
  </aside>
</template>

<style scoped>
.sidebar {
  width: var(--sidebar-width);
  height: 100vh;
  background: rgba(255, 255, 255, 0.94);
  backdrop-filter: blur(20px);
  border-right: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  position: fixed;
  left: 0;
  top: 0;
  z-index: var(--z-sidebar);
  transition: width var(--transition-slow);
  overflow: hidden;
}

.sidebar.collapsed {
  width: var(--sidebar-collapsed);
}

.sidebar-logo {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: 28px 18px 18px;
  flex-shrink: 0;
}

.logo-icon {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.logo-copy {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.logo-text {
  font-size: 18px;
  font-weight: var(--font-weight-bold);
  color: var(--text-primary);
  white-space: nowrap;
}

.logo-accent {
  color: var(--color-primary);
}

.logo-subtitle {
  font-size: 11px;
  letter-spacing: 0.24em;
  color: var(--text-muted);
}

.nav-section-label {
  padding: 12px 20px 10px;
  font-size: 12px;
  letter-spacing: 0.22em;
  color: var(--text-muted);
  font-weight: var(--font-weight-bold);
}

.sidebar-nav {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 0 14px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: 16px 14px;
  border-radius: 22px;
  color: var(--text-secondary);
  text-decoration: none;
  transition: all var(--transition-base);
  position: relative;
  min-height: 58px;
}

.nav-item:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.nav-item.active,
.nav-item.router-link-exact-active {
  background: var(--bg-card);
  color: var(--color-primary);
  box-shadow: var(--shadow-md);
}

.nav-item.active::after,
.nav-item.router-link-exact-active::after {
  content: '';
  position: absolute;
  right: -14px;
  top: 14px;
  bottom: 14px;
  width: 4px;
  border-radius: 999px;
  background: var(--color-primary);
}

.nav-icon {
  flex-shrink: 0;
  width: 20px;
  height: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.nav-label {
  font-size: 18px;
  font-weight: var(--font-weight-semibold);
  white-space: nowrap;
}

.nav-badge {
  margin-left: auto;
  font-size: 14px;
  min-width: 28px;
  min-height: 28px;
  justify-content: center;
  text-align: center;
}

.sidebar-spacer {
  flex: 1;
}

.sidebar-bottom {
  padding-bottom: var(--space-4);
}

.sidebar-cta {
  padding: 0 14px 14px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.deploy-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 74px;
  border-radius: 24px;
  background: linear-gradient(135deg, var(--color-primary), var(--color-primary-hover));
  color: white;
  font-size: 16px;
  font-weight: var(--font-weight-bold);
  box-shadow: var(--shadow-lg);
}

.deploy-btn:hover {
  color: white;
}

.system-status {
  display: flex;
  align-items: center;
  gap: 10px;
  color: var(--text-secondary);
  font-size: 14px;
}

.status-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #22c55e;
  box-shadow: 0 0 0 4px rgba(34, 197, 94, 0.14);
}

.sidebar-toggle {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 42px;
  margin: 0 20px 18px;
  border-radius: 16px;
  color: var(--text-muted);
  transition: all var(--transition-base);
}

.sidebar-toggle:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.sidebar-toggle svg {
  transition: transform var(--transition-slow);
}

.sidebar.collapsed .nav-item.active::after,
.sidebar.collapsed .nav-item.router-link-exact-active::after,
.sidebar.collapsed .nav-section-label,
.sidebar.collapsed .sidebar-cta {
  display: none;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity var(--transition-base);
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
