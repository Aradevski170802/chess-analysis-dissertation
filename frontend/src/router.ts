import { createRouter, createWebHistory } from 'vue-router'
import LoginPage from './components/LoginPage.vue'
import Dashboard from './components/Dashboard.vue'
import AnalysisPage from './views/AnalysisPage.vue'

const routes = [
    { path: '/', redirect: '/login' },
    { path: '/login', component: LoginPage },
    { path: '/dashboard', component: Dashboard },
    { path: '/analysis', component: AnalysisPage }
]

const router = createRouter({
    history: createWebHistory(),
    routes
})

export default router
