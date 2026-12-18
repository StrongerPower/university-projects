import axios from 'axios'

// 创建axios实例
const api = axios.create({
  baseURL: '/api',
  timeout: 10000
})

// 请求拦截器
api.interceptors.request.use(
  config => {
    const token = localStorage.getItem('admin_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  response => {
    return response
  },
  error => {
    if (error.response && error.response.status === 401) {
      localStorage.removeItem('admin_token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// 用户管理API
export const userAPI = {
  getUsers: (params) => api.get('/users', { params }),
  updateUser: (id, data) => api.put(`/users/${id}`, data),
  deleteUser: (id) => api.delete(`/users/${id}`)
}

// 菜品管理API
export const recipeAPI = {
  getRecipes: (params) => api.get('/recipes', { params }),
  createRecipe: (data) => api.post('/recipes', data),
  updateRecipe: (id, data) => api.put(`/recipes/${id}`, data),
  deleteRecipe: (id) => api.delete(`/recipes/${id}`)
}

// 菜单历史API
export const mealAPI = {
  getMeals: (params) => api.get('/meal-history', { params }),
  deleteMeal: (id) => api.delete(`/meal-history/${id}`)
}

// 社区管理API
export const postAPI = {
  getPosts: (params) => api.get('/posts', { params }),
  updatePost: (id, data) => api.put(`/posts/${id}`, data),
  deletePost: (id) => api.delete(`/posts/${id}`)
}

// 评论管理API
export const commentAPI = {
  getComments: (params) => api.get('/comments', { params }),
  updateComment: (id, data) => api.put(`/comments/${id}`, data),
  deleteComment: (id) => api.delete(`/comments/${id}`)
}

// 统计信息API
export const statsAPI = {
  getStats: () => api.get('/stats')
}

// 登录API
export const authAPI = {
  login: (data) => api.post('/login', data)
}

export default api
