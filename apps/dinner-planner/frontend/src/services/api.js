/**
 * API 服务
 * 封装所有后端 API 调用
 */

import axios from 'axios'

// 创建 axios 实例
const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
  withCredentials: true, // 允许发送 cookies
  headers: {
    'Content-Type': 'application/json'
  }
})

// 创建专门用于长时间请求的 axios 实例
const longTimeoutApi = axios.create({
  baseURL: '/api',
  timeout: 120000, // 2分钟超时，适用于 AI 请求
  withCredentials: true, // 允许发送 cookies
  headers: {
    'Content-Type': 'application/json'
  }
})

/**
 * 获取推荐菜品
 * @param {Object} params - 查询参数
 * @param {number} params.userId - 用户ID（可选）
 * @param {number} params.maxCookTime - 最大制作时间（分钟，可选）
 * @param {string} params.availableIngredients - 已有食材（逗号分隔，可选）
 * @returns {Promise} 推荐菜品列表
 */
export function getRecommendations(params = {}) {
  return api.get('/recommend', { params })
}

/**
 * 获取用户偏好
 * @param {number} userId - 用户ID
 * @returns {Promise} 用户偏好信息
 */
export function getUserPreference(userId) {
  return api.get(`/preference/${userId}`)
}

/**
 * 保存用户偏好
 * @param {Object} data - 用户偏好数据
 * @param {number} data.userId - 用户ID
 * @param {string} data.tastePreference - 口味偏好
 * @param {string} data.cuisinePreference - 菜系偏好
 * @param {string} data.healthGoal - 健康目标
 * @param {Array} data.avoidIngredients - 需要避免的食材
 * @returns {Promise}
 */
export function saveUserPreference(data) {
  return api.post('/preference', data)
}

/**
 * 获取用户历史记录
 * @param {number} userId - 用户ID
 * @param {number} limit - 返回数量限制
 * @returns {Promise} 历史记录列表
 */
export function getUserHistory(userId, limit = 10) {
  return api.get(`/history/${userId}`, { params: { limit } })
}

/**
 * 添加历史记录
 * @param {Object} data - 历史记录数据
 * @param {number} data.userId - 用户ID
 * @param {number} data.recipeId - 菜品ID
 * @returns {Promise}
 */
export function addUserHistory(data) {
  return api.post('/history', data)
}

// ==================== 菜单管理 API ====================

/**
 * 获取菜品列表
 * @param {Object} params - 查询参数
 * @param {string} params.cuisine - 菜系筛选
 * @param {string} params.taste - 口味筛选
 * @param {string} params.difficulty - 难度筛选
 * @param {number} params.maxCookTime - 最大制作时间
 * @param {string} params.search - 搜索关键词
 * @returns {Promise} 菜品列表
 */
export function getRecipes(params = {}) {
  return api.get('/recipes', { params })
}

/**
 * 获取单个菜品详情
 * @param {number} id - 菜品ID
 * @returns {Promise} 菜品详情
 */
export function getRecipe(id) {
  return api.get(`/recipes/${id}`)
}

/**
 * 创建菜品
 * @param {Object} data - 菜品数据
 * @returns {Promise}
 */
export function createRecipe(data) {
  return api.post('/recipes', data)
}

/**
 * 更新菜品
 * @param {number} id - 菜品ID
 * @param {Object} data - 菜品数据
 * @returns {Promise}
 */
export function updateRecipe(id, data) {
  return api.put(`/recipes/${id}`, data)
}

/**
 * 删除菜品
 * @param {number} id - 菜品ID
 * @returns {Promise}
 */
export function deleteRecipe(id) {
  return api.delete(`/recipes/${id}`)
}

// ==================== AI 推荐 API ====================

/**
 * AI 菜品推荐
 * @param {Object} data - 用户偏好数据
 * @param {string} data.tastePreference - 口味偏好
 * @param {string} data.cuisinePreference - 菜系偏好
 * @param {string} data.healthGoal - 健康目标
 * @param {string} data.fitnessGoal - 健身目标
 * @param {Array} data.dietaryHabits - 饮食习惯
 * @param {string|Array} data.availableIngredients - 已有食材
 * @param {number} data.maxCookTime - 最大制作时间
 * @returns {Promise} 推荐菜品列表
 */
export function getAIRecommendations(data) {
  return longTimeoutApi.post('/ai/recommend', data)
}

// ==================== 用户认证 API ====================

/**
 * 用户注册
 * @param {Object} data - 注册数据
 * @returns {Promise}
 */
export function userRegister(data) {
  return api.post('/auth/register', data)
}

/**
 * 用户登录
 * @param {Object} data - 登录数据
 * @returns {Promise}
 */
export function userLogin(data) {
  return api.post('/auth/login', data)
}

/**
 * 用户登出
 * @returns {Promise}
 */
export function userLogout() {
  return api.post('/auth/logout')
}

/**
 * 获取当前用户信息
 * @returns {Promise}
 */
export function getCurrentUser() {
  return api.get('/auth/current')
}

/**
 * 更新用户信息
 * @param {Object} data - 用户数据
 * @returns {Promise}
 */
export function updateUserProfile(data) {
  return api.put('/auth/update', data)
}

/**
 * 删除用户账户
 * @returns {Promise}
 */
export function deleteUserAccount() {
  return api.delete('/auth/delete')
}

// ==================== 菜单生成 API ====================

/**
 * 获取用户的所有菜品（用于菜单生成）
 * @returns {Promise} 菜品列表
 */
export function getMealRecipes() {
  return api.get('/meal/recipes')
}

/**
 * 生成菜单和食材清单
 * @param {Object} data - 生成数据
 * @param {Array} data.recipeIds - 菜品ID列表
 * @returns {Promise} 菜单和食材数据
 */
export function generateMeal(data) {
  return api.post('/meal/generate', data)
}

/**
 * 保存菜单到历史
 * @param {Object} data - 菜单数据
 * @param {string} data.mealName - 菜单名称
 * @param {Array} data.recipeIds - 菜品ID列表
 * @param {Array} data.selectedIngredients - 选择的食材列表
 * @returns {Promise}
 */
export function saveMeal(data) {
  return api.post('/meal/save', data)
}

/**
 * 获取用户的历史菜单
 * @returns {Promise} 历史菜单列表
 */
export function getMealHistory() {
  return api.get('/meal/history')
}

/**
 * 删除历史菜单
 * @param {number} mealId - 历史菜单ID
 * @returns {Promise}
 */
export function deleteMealHistory(mealId) {
  return api.delete(`/meal/history/${mealId}`)
}

// ==================== 社区功能 API ====================

/**
 * 获取社区帖子列表
 * @param {Object} params - 查询参数
 * @param {number} params.page - 页码（默认1）
 * @param {number} params.limit - 每页数量（默认20）
 * @returns {Promise} 帖子列表
 */
export function getCommunityPosts(params = {}) {
  return api.get('/community/posts', { params })
}

/**
 * 获取单个帖子详情
 * @param {number} postId - 帖子ID
 * @returns {Promise} 帖子详情
 */
export function getPostDetail(postId) {
  return api.get(`/community/posts/${postId}`)
}

/**
 * 发布新帖子
 * @param {Object} data - 帖子数据
 * @param {string} data.content - 文案内容
 * @param {Array} data.recipeIds - 菜品ID数组
 * @returns {Promise}
 */
export function createCommunityPost(data) {
  return api.post('/community/posts', data)
}

/**
 * 删除帖子
 * @param {number} postId - 帖子ID
 * @returns {Promise}
 */
export function deleteCommunityPost(postId) {
  return api.delete(`/community/posts/${postId}`)
}

/**
 * 获取帖子的评论列表
 * @param {number} postId - 帖子ID
 * @returns {Promise} 评论列表
 */
export function getPostComments(postId) {
  return api.get(`/community/posts/${postId}/comments`)
}

/**
 * 发表评论
 * @param {number} postId - 帖子ID
 * @param {Object} data - 评论数据
 * @param {string} data.content - 评论内容
 * @returns {Promise}
 */
export function createComment(postId, data) {
  return api.post(`/community/posts/${postId}/comments`, data)
}

/**
 * 删除评论
 * @param {number} commentId - 评论ID
 * @returns {Promise}
 */
export function deleteComment(commentId) {
  return api.delete(`/community/comments/${commentId}`)
}

/**
 * 点赞/取消点赞帖子
 * @param {number} postId - 帖子ID
 * @returns {Promise}
 */
export function likePost(postId) {
  return api.post(`/community/posts/${postId}/like`)
}

/**
 * 点赞/取消点赞评论
 * @param {number} commentId - 评论ID
 * @returns {Promise}
 */
export function likeComment(commentId) {
  return api.post(`/community/comments/${commentId}/like`)
}

/**
 * 将菜品添加到自己的数据库
 * @param {Object} data - 添加数据
 * @param {Array} data.recipeIds - 菜品ID数组
 * @returns {Promise}
 */
export function addRecipesToUser(data) {
  return api.post('/community/recipes/add', data)
}

export default api
