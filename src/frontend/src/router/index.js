import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import ItemDetailView from '../views/ItemDetailView.vue'
import LoginView from '../views/LoginView.vue'
import AnalysisView from '../views/AnalysisView.vue'
import LinkageView from '../views/LinkageView.vue'
import SearchView from '../views/SearchView.vue'
import RecommendView from '../views/RecommendView.vue'
import FavoritesView from '../views/FavoritesView.vue'
import Layout from '../layout/Layout.vue'

// 占位组件
const StrategyView = { template: '<div style="padding:20px"><h2>📚 旅游攻略</h2><p>正在建设中...</p></div>' }

const routes = [
  {
    path: '/login',
    name: 'login',
    component: LoginView
  },
  {
    path: '/',
    name: 'layout',
    component: Layout,
    children: [
      { path: '', name: 'home', component: HomeView },
      { path: 'item/:id/:type', name: 'item-detail', component: ItemDetailView },
      { path: 'analysis', name: 'analysis', component: AnalysisView },
      { path: 'linkage', name: 'linkage', component: LinkageView },
      { path: 'search', name: 'search', component: SearchView },
      { path: 'strategy', name: 'strategy', component: StrategyView },
      { path: 'recommend', name: 'recommend', component: RecommendView },
      { path: 'favorites', name: 'favorites', component: FavoritesView },
    ]
  }
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

router.beforeEach((to, from, next) => {
  const userId = localStorage.getItem('sf_user_id')
  if (to.name !== 'login' && !userId) {
    next('/login')
  } else {
    next()
  }
})

export default router
