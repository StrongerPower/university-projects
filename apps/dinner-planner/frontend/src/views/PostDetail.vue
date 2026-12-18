<template>
  <div class="post-detail-page">
    <div class="container">
      <!-- 返回按钮 -->
      <div class="back-btn-container">
        <button @click="goBack" class="back-btn">
          ← 返回社区
        </button>
      </div>

      <div v-if="loading" class="loading">
        <div class="spinner"></div>
        <p>正在加载帖子详情...</p>
      </div>

      <div v-else-if="post" class="post-detail-content">
        <!-- 帖子头部 -->
        <div class="post-header">
          <div class="user-info">
            <div class="avatar">{{ post.userInfo?.nickname?.charAt(0).toUpperCase() }}</div>
            <div class="user-details">
              <div class="username">{{ post.userInfo?.nickname }}</div>
              <div class="post-time">{{ formatTime(post.createdAt) }}</div>
            </div>
          </div>

          <!-- 删除按钮（只有发布者能看到） -->
          <div v-if="isOwner" class="post-actions">
            <button @click="deletePost" class="delete-btn">
              🗑️ 删除
            </button>
          </div>
        </div>

        <!-- 帖子内容 -->
        <div class="post-content">
          <p>{{ post.content }}</p>
        </div>

        <!-- 菜品列表 -->
        <div class="recipes-section">
          <h2>🍽️ 菜单详情</h2>

          <!-- 全选/取消全选按钮 -->
          <div class="bulk-actions">
            <button @click="toggleSelectAll" class="select-all-btn">
              {{ allSelected ? '取消全选' : '全选' }}
            </button>
            <button
              @click="addSelectedRecipes"
              :disabled="selectedRecipes.length === 0"
              class="add-selected-btn"
            >
              添加选中菜品 ({{ selectedRecipes.length }})
            </button>
            <button
              @click="addAllRecipes"
              class="add-all-btn"
            >
              一键添加全部菜品
            </button>
          </div>

          <div class="recipes-grid">
            <div
              v-for="recipe in post.recipes"
              :key="recipe.id"
              class="recipe-card"
            >
              <div class="recipe-header">
                <input
                  type="checkbox"
                  :checked="selectedRecipes.includes(recipe.id)"
                  @change="toggleRecipeSelection(recipe.id)"
                  class="recipe-checkbox"
                />
                <h3>{{ recipe.name }}</h3>
              </div>

              <div class="recipe-details">
                <div class="recipe-info">
                  <span class="cuisine">🍜 {{ recipe.cuisine }}</span>
                  <span class="taste">😋 {{ recipe.taste }}</span>
                  <span class="cook-time">⏱️ {{ recipe.cookTime }}分钟</span>
                  <span class="difficulty">🎯 {{ recipe.difficulty }}</span>
                </div>

                <div class="ingredients">
                  <h4>食材：</h4>
                  <div class="ingredients-list">
                    <span
                      v-for="ingredient in JSON.parse(recipe.ingredients)"
                      :key="ingredient"
                      class="ingredient-tag"
                    >
                      {{ ingredient }}
                    </span>
                  </div>
                </div>

                <div class="nutrition">
                  <h4>营养信息：</h4>
                  <div class="nutrition-info" v-if="recipe.nutrition">
                    <span
                      v-for="(value, key) in JSON.parse(recipe.nutrition)"
                      :key="key"
                      class="nutrition-item"
                    >
                      {{ key }}: {{ value }}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 互动区域 -->
        <div class="post-interactions">
          <div class="interaction-stats">
            <div class="stat-item" @click="toggleLike">
              <span class="stat-icon">{{ post.isLiked ? '❤️' : '🤍' }}</span>
              <span class="stat-count">{{ post.likeCount }}</span>
              <span class="stat-label">点赞</span>
            </div>
            <div class="stat-item">
              <span class="stat-icon">💬</span>
              <span class="stat-count">{{ post.commentCount }}</span>
              <span class="stat-label">评论</span>
            </div>
          </div>
        </div>

        <!-- 评论区 -->
        <div class="comments-section">
          <h2>💬 评论区</h2>

          <!-- 评论输入框 -->
          <div class="comment-form">
            <textarea
              v-model="newComment"
              placeholder="写下你的评论..."
              class="comment-input"
              rows="3"
            ></textarea>
            <button
              @click="submitComment"
              :disabled="!newComment.trim()"
              class="submit-comment-btn"
            >
              发表评论
            </button>
          </div>

          <!-- 评论列表 -->
          <div class="comments-list">
            <div
              v-for="comment in comments"
              :key="comment.id"
              class="comment-item"
            >
              <div class="comment-header">
                <div class="comment-user">
                  <div class="comment-avatar">{{ comment.nickname.charAt(0).toUpperCase() }}</div>
                  <span class="comment-username">{{ comment.nickname }}</span>
                </div>
                <div class="comment-actions">
                  <div class="comment-like" @click="toggleCommentLike(comment)">
                    <span class="like-icon">{{ comment.isLiked ? '❤️' : '🤍' }}</span>
                    <span class="like-count">{{ comment.likeCount }}</span>
                  </div>
                  <div v-if="comment.userId === currentUserId" class="comment-delete" @click="deleteComment(comment.id)">
                    🗑️ 删除
                  </div>
                </div>
              </div>
              <div class="comment-content">
                <p>{{ comment.content }}</p>
              </div>
              <div class="comment-time">
                {{ formatTime(comment.createdAt) }}
              </div>
            </div>
          </div>
        </div>
      </div>

      <div v-else class="error-state">
        <div class="error-icon">❌</div>
        <h3>帖子不存在</h3>
        <p>该帖子可能已被删除或不存在</p>
        <button @click="goBack" class="back-btn">返回社区</button>
      </div>
    </div>
  </div>
</template>

<script>
import {
  getPostDetail,
  getPostComments,
  createComment,
  deleteComment,
  likePost,
  likeComment,
  deleteCommunityPost,
  addRecipesToUser,
  getCurrentUser
} from '../services/api'

export default {
  name: 'PostDetail',
  data() {
    return {
      postId: null,
      post: null,
      comments: [],
      loading: true,
      newComment: '',
      selectedRecipes: [],
      currentUserId: null,
      submitting: false
    }
  },
  computed: {
    isOwner() {
      return this.post && this.post.userId === this.currentUserId
    },
    allSelected() {
      return this.post && this.selectedRecipes.length === this.post.recipes.length
    }
  },
  async mounted() {
    this.postId = this.$route.params.id

    // 检查用户登录状态
    const userResponse = await getCurrentUser()
    if (!userResponse.data.success) {
      this.$router.push('/login')
      return
    }
    this.currentUserId = userResponse.data.data.id

    await this.loadPostDetail()
    await this.loadComments()
  },
  methods: {
    async loadPostDetail() {
      try {
        const response = await getPostDetail(this.postId)
        if (response.data.success) {
          this.post = response.data.data
        } else {
          this.post = null
          this.$message.error(response.data.message || '帖子不存在')
        }
      } catch (error) {
        console.error('加载帖子详情失败:', error)
        this.post = null
        if (error.response && error.response.status === 404) {
          this.$message.error('帖子不存在')
        } else {
          this.$message.error('加载帖子详情失败')
        }
      } finally {
        this.loading = false
      }
    },

    async loadComments() {
      try {
        const response = await getPostComments(this.postId)
        if (response.data.success) {
          this.comments = response.data.data
        }
      } catch (error) {
        console.error('加载评论失败:', error)
      }
    },

    async submitComment() {
      if (!this.newComment.trim() || this.submitting) return

      this.submitting = true
      try {
        const response = await createComment(this.postId, {
          content: this.newComment.trim()
        })

        if (response.data.success) {
          this.newComment = ''
          await this.loadComments() // 重新加载评论
          this.post.commentCount++ // 更新评论数
        }
      } catch (error) {
        console.error('发表评论失败:', error)
        this.$message.error('发表评论失败')
      } finally {
        this.submitting = false
      }
    },

    async toggleLike() {
      try {
        const response = await likePost(this.post.id)
        if (response.data.success) {
          this.post.isLiked = !this.post.isLiked
          this.post.likeCount += response.data.action === 'like' ? 1 : -1
        }
      } catch (error) {
        console.error('点赞失败:', error)
        this.$message.error('操作失败')
      }
    },

    async toggleCommentLike(comment) {
      try {
        const response = await likeComment(comment.id)
        if (response.data.success) {
          comment.isLiked = !comment.isLiked
          comment.likeCount += response.data.action === 'like' ? 1 : -1
        }
      } catch (error) {
        console.error('点赞评论失败:', error)
        this.$message.error('操作失败')
      }
    },

    async deleteComment(commentId) {
      try {
        await this.$confirm('确定要删除这条评论吗？删除后无法恢复。', '确认删除', {
          confirmButtonText: '确定删除',
          cancelButtonText: '取消',
          type: 'warning'
        })

        const response = await deleteComment(commentId)
        if (response.data.success) {
          this.$message.success('评论删除成功')
          await this.loadComments()
          this.post.commentCount--
        } else {
          this.$message.error(response.data.message || '删除失败')
        }
      } catch (error) {
        if (error === 'cancel') {
          // 用户取消删除
          return
        }
        console.error('删除评论失败:', error)
        this.$message.error('删除失败，请稍后重试')
      }
    },

    async deletePost() {
      if (!confirm('确定要删除这个帖子吗？删除后无法恢复。')) return

      try {
        const response = await deleteCommunityPost(this.post.id)
        if (response.data.success) {
          this.$message.success('删除成功')
          this.$router.push('/community')
        }
      } catch (error) {
        console.error('删除帖子失败:', error)
        this.$message.error('删除失败')
      }
    },

    toggleRecipeSelection(recipeId) {
      const index = this.selectedRecipes.indexOf(recipeId)
      if (index > -1) {
        this.selectedRecipes.splice(index, 1)
      } else {
        this.selectedRecipes.push(recipeId)
      }
    },

    toggleSelectAll() {
      if (this.allSelected) {
        this.selectedRecipes = []
      } else {
        this.selectedRecipes = this.post.recipes.map(r => r.id)
      }
    },

    async addSelectedRecipes() {
      if (this.selectedRecipes.length === 0) return

      try {
        const response = await addRecipesToUser({
          recipeIds: this.selectedRecipes
        })

        if (response.data.success) {
          this.$message.success(response.data.message)
          this.selectedRecipes = []
        }
      } catch (error) {
        console.error('添加菜品失败:', error)
        this.$message.error('添加失败')
      }
    },

    async addAllRecipes() {
      try {
        const response = await addRecipesToUser({
          recipeIds: this.post.recipes.map(r => r.id)
        })

        if (response.data.success) {
          this.$message.success(response.data.message)
        }
      } catch (error) {
        console.error('添加菜品失败:', error)
        this.$message.error('添加失败')
      }
    },

    goBack() {
      this.$router.push('/community')
    },

    formatTime(timeString) {
      const date = new Date(timeString)
      const now = new Date()
      const diff = now - date

      const minutes = Math.floor(diff / 60000)
      const hours = Math.floor(diff / 3600000)
      const days = Math.floor(diff / 86400000)

      if (minutes < 1) return '刚刚'
      if (minutes < 60) return `${minutes}分钟前`
      if (hours < 24) return `${hours}小时前`
      if (days < 30) return `${days}天前`

      return date.toLocaleDateString('zh-CN')
    }
  }
}
</script>

<style scoped>
.post-detail-page {
  max-width: 1000px;
  margin: 0 auto;
  padding: 20px;
}

.back-btn-container {
  margin-bottom: 20px;
}

.back-btn {
  background: #f8f9fa;
  color: #495057;
  border: 1px solid #dee2e6;
  padding: 8px 16px;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.back-btn:hover {
  background: #e9ecef;
  border-color: #adb5bd;
}

.post-detail-content {
  background: white;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.post-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 20px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.avatar {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  font-size: 18px;
}

.user-details {
  display: flex;
  flex-direction: column;
}

.username {
  font-weight: 600;
  color: #333;
  font-size: 18px;
}

.post-time {
  color: #999;
  font-size: 14px;
  margin-top: 2px;
}

.post-actions .delete-btn {
  background: #dc3545;
  color: white;
  border: none;
  padding: 6px 12px;
  border-radius: 16px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.3s ease;
}

.post-actions .delete-btn:hover {
  background: #c82333;
}

.post-content {
  margin-bottom: 24px;
}

.post-content p {
  font-size: 16px;
  line-height: 1.6;
  color: #333;
  margin: 0;
  word-break: break-word;
}

.recipes-section {
  margin-bottom: 32px;
}

.recipes-section h2 {
  color: #333;
  margin-bottom: 16px;
  font-size: 20px;
}

.bulk-actions {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.bulk-actions button {
  padding: 8px 16px;
  border-radius: 20px;
  border: none;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.3s ease;
}

.select-all-btn {
  background: #6c757d;
  color: white;
}

.select-all-btn:hover {
  background: #5a6268;
}

.add-selected-btn {
  background: #28a745;
  color: white;
}

.add-selected-btn:hover:not(:disabled) {
  background: #218838;
}

.add-selected-btn:disabled {
  background: #6c757d;
  cursor: not-allowed;
}

.add-all-btn {
  background: #007bff;
  color: white;
}

.add-all-btn:hover {
  background: #0056b3;
}

.recipes-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 16px;
}

.recipe-card {
  border: 1px solid #e9ecef;
  border-radius: 12px;
  padding: 16px;
  background: #f8f9fa;
}

.recipe-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.recipe-checkbox {
  width: 18px;
  height: 18px;
}

.recipe-header h3 {
  margin: 0;
  color: #333;
  font-size: 16px;
  flex: 1;
}

.recipe-details .recipe-info {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 12px;
}

.recipe-info span {
  background: white;
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 12px;
  color: #666;
}

.ingredients, .nutrition {
  margin-bottom: 12px;
}

.ingredients h4, .nutrition h4 {
  margin: 0 0 8px 0;
  color: #666;
  font-size: 14px;
  font-weight: 500;
}

.ingredients-list {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.ingredient-tag {
  background: #e9ecef;
  color: #495057;
  padding: 4px 8px;
  border-radius: 10px;
  font-size: 12px;
}

.nutrition-info {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.nutrition-item {
  background: #fff3cd;
  color: #856404;
  padding: 4px 8px;
  border-radius: 10px;
  font-size: 12px;
}

.post-interactions {
  margin: 24px 0;
  padding: 16px 0;
  border-top: 1px solid #e9ecef;
  border-bottom: 1px solid #e9ecef;
}

.interaction-stats {
  display: flex;
  gap: 32px;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.stat-item:hover {
  opacity: 0.7;
}

.stat-icon {
  font-size: 20px;
}

.stat-count {
  font-weight: 600;
  color: #333;
}

.stat-label {
  color: #666;
  font-size: 14px;
}

.comments-section h2 {
  color: #333;
  margin-bottom: 20px;
  font-size: 20px;
}

.comment-form {
  margin-bottom: 24px;
}

.comment-input {
  width: 100%;
  padding: 12px;
  border: 1px solid #dee2e6;
  border-radius: 8px;
  resize: vertical;
  font-family: inherit;
  margin-bottom: 12px;
}

.comment-input:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2);
}

.submit-comment-btn {
  background: #667eea;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 20px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.3s ease;
}

.submit-comment-btn:hover:not(:disabled) {
  background: #5a67d8;
}

.submit-comment-btn:disabled {
  background: #6c757d;
  cursor: not-allowed;
}

.comments-list {
  space-y: 16px;
}

.comment-item {
  border: 1px solid #e9ecef;
  border-radius: 12px;
  padding: 16px;
  margin-bottom: 16px;
  background: #f8f9fa;
}

.comment-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.comment-user {
  display: flex;
  align-items: center;
  gap: 8px;
}

.comment-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  font-size: 14px;
}

.comment-username {
  font-weight: 500;
  color: #333;
}

.comment-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.comment-like {
  display: flex;
  align-items: center;
  gap: 4px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.comment-like:hover {
  opacity: 0.7;
}

.like-icon {
  font-size: 14px;
}

.like-count {
  color: #666;
  font-size: 12px;
}

.comment-delete {
  color: #dc3545;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.3s ease;
}

.comment-delete:hover {
  opacity: 0.7;
}

.comment-content p {
  margin: 8px 0;
  color: #333;
  line-height: 1.5;
}

.comment-time {
  color: #999;
  font-size: 12px;
}

.loading, .error-state {
  text-align: center;
  padding: 60px 20px;
}

.error-state {
  color: #666;
}

.error-icon {
  font-size: 4rem;
  margin-bottom: 20px;
}

.error-state h3 {
  margin-bottom: 10px;
  color: #333;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 16px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

@media (max-width: 768px) {
  .recipes-grid {
    grid-template-columns: 1fr;
  }

  .bulk-actions {
    flex-direction: column;
  }

  .bulk-actions button {
    width: 100%;
  }

  .interaction-stats {
    gap: 16px;
  }

  .comment-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
}
</style>
