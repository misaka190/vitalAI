import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      redirect: '/dashboard',
    },
    {
      path: '/dashboard',
      name: 'dashboard',
      component: () => import('@/pages/DashboardPage.vue'),
    },
    {
      path: '/demo',
      redirect: '/reports',
    },
    {
      path: '/analysis',
      name: 'analysis',
      component: () => import('@/pages/AnalysisPage.vue'),
    },
    {
      path: '/patients',
      name: 'patients',
      component: () => import('@/pages/PatientsPage.vue'),
    },
    {
      path: '/report',
      redirect: '/reports',
    },
    {
      path: '/reports',
      name: 'reports',
      component: () => import('@/pages/ReportsPage.vue'),
    },
    {
      path: '/model-api',
      redirect: '/dashboard',
    },
    {
      path: '/settings',
      name: 'settings',
      component: () => import('@/pages/SettingsPage.vue'),
    },
    {
      path: '/help',
      name: 'help',
      component: () => import('@/pages/HelpPage.vue'),
    },
  ],
})

export default router
