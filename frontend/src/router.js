import { createRouter, createWebHistory } from 'vue-router'
import LoginPage from './pages/LoginPage.vue'
import RequestsPage from './pages/RequestsPage.vue'
import RequestDetailsPage from './pages/RequestDetailsPage.vue'
import StatsPage from './pages/StatsPage.vue'
import FeedbackPage from './pages/FeedbackPage.vue'
import UsersPage from './pages/UsersPage.vue'

const routes = [
  { path: '/login', component: LoginPage },
  { path: '/', component: RequestsPage, meta: { auth: true } },
  { path: '/requests/:id', component: RequestDetailsPage, meta: { auth: true } },
  { path: '/stats', component: StatsPage, meta: { auth: true } },
  { path: '/feedback', component: FeedbackPage, meta: { auth: true } },
  { path: '/users', component: UsersPage, meta: { auth: true } },
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach((to) => {
  if (to.meta.auth && !localStorage.getItem('token')) {
    return '/login'
  }
})

export default router
