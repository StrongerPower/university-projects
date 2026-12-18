import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '../views/Dashboard.vue'
import Users from '../views/Users.vue'
import Recipes from '../views/Recipes.vue'
import Meals from '../views/Meals.vue'
import Posts from '../views/Posts.vue'
import Comments from '../views/Comments.vue'
import Login from '../views/Login.vue'

const routes = [
  {
    path: '/login',
    name: 'login',
    component: Login
  },
  {
    path: '/',
    redirect: '/dashboard'
  },
  {
    path: '/dashboard',
    name: 'dashboard',
    component: Dashboard
  },
  {
    path: '/users',
    name: 'users',
    component: Users
  },
  {
    path: '/recipes',
    name: 'recipes',
    component: Recipes
  },
  {
    path: '/meals',
    name: 'meals',
    component: Meals
  },
  {
    path: '/posts',
    name: 'posts',
    component: Posts
  },
  {
    path: '/comments',
    name: 'comments',
    component: Comments
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const isLoggedIn = localStorage.getItem('admin_logged_in') === 'true'
  if (to.name !== 'login' && !isLoggedIn) {
    next({ name: 'login' })
  } else {
    next()
  }
})

export default router
