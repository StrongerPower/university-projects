/**
 * Vue Router 配置
 */

import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import Recommendations from '../views/Recommendations.vue'
import RecipeManagement from '../views/RecipeManagement.vue'
import AIRecommendations from '../views/AIRecommendations.vue'
import MealPlanning from '../views/MealPlanning.vue'
import Login from '../views/Login.vue'
import Profile from '../views/Profile.vue'
import Community from '../views/Community.vue'
import PostDetail from '../views/PostDetail.vue'
import CreatePost from '../views/CreatePost.vue'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    name: 'Home',
    component: Home,
    meta: { requiresAuth: true }
  },
  {
    path: '/recommendations',
    name: 'Recommendations',
    component: Recommendations,
    meta: { requiresAuth: true }
  },
  {
    path: '/management',
    name: 'RecipeManagement',
    component: RecipeManagement,
    meta: { requiresAuth: true }
  },
  {
    path: '/ai-recommendations',
    name: 'AIRecommendations',
    component: AIRecommendations,
    meta: { requiresAuth: true }
  },
  {
    path: '/meal-planning',
    name: 'MealPlanning',
    component: MealPlanning,
    meta: { requiresAuth: true }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: Profile,
    meta: { requiresAuth: true }
  },
  {
    path: '/community',
    name: 'Community',
    component: Community,
    meta: { requiresAuth: true }
  },
  {
    path: '/community/post/:id',
    name: 'PostDetail',
    component: PostDetail,
    meta: { requiresAuth: true }
  },
  {
    path: '/community/create',
    name: 'CreatePost',
    component: CreatePost,
    meta: { requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach(async (to, from, next) => {
  // 所有页面都需要认证，除了登录页
  if (to.path !== '/login') {
    try {
      // 检查用户是否已登录
      const response = await fetch('/api/auth/current', {
        credentials: 'include'
      })

      const data = await response.json()

      if (data.success && data.data) {
        // 用户已登录，继续导航
        next()
      } else {
        // 用户未登录，跳转到登录页
        next('/login')
      }
    } catch (error) {
      // 网络错误或其他问题，跳转到登录页
      console.error('认证检查失败:', error)
      next('/login')
    }
  } else {
    // 登录页面，直接通过
    next()
  }
})

export default router
