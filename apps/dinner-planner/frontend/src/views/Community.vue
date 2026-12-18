<template>
  <div class="community-page">
    <div class="container">
      <div class="page-header">
        <h1>🍳 美食社区</h1>
        <p>分享你的美味菜单，发现更多美食灵感</p>
      </div>

      <!-- 发布按钮 -->
      <div class="create-post-btn-container">
        <router-link to="/community/create" class="create-post-btn">
          <span>+</span> 发布菜单
        </router-link>
      </div>

      <!-- 帖子列表 -->
      <div class="posts-container">
        <div v-if="loading" class="loading">
          <div class="spinner"></div>
          <p>正在加载帖子...</p>
        </div>

        <div v-else-if="posts.length === 0" class="empty-state">
          <div class="empty-icon">📝</div>
          <h3>还没有帖子</h3>
          <p>来发布第一个菜单吧！</p>
          <router-link to="/community/create" class="create-first-btn">
            发布菜单
          </router-link>
        </div>

        <div v-else class="posts-grid">
          <div
            v-for="post in posts"
            :key="post.id"
            class="post-card"
            @click="goToPostDetail(post.id)"
          >
            <!-- 用户信息 -->
            <div class="post-header">
              <div class="user-info">
                <div class="avatar">{{ post.nickname.charAt(0).toUpperCase() }}</div>
                <span class="username">{{ post.nickname }}</span>
              </div>
              <div class="post-time">{{ formatTime(post.createdAt) }}</div>
            </div>

            <!-- 文案内容 -->
            <div class="post-content">
              <p>{{ post.content }}</p>
            </div>

            <!-- 菜品列表 -->
            <div class="recipes-preview">
              <h4>🍽️ 菜单内容：</h4>
              <div class="recipe-tags">
                <span
                  v-for="recipe in post.recipes.slice(0, 3)"
                  :key="recipe.id"
                  class="recipe-tag"
                >
                  {{ recipe.name }}
                </span>
                <span v-if="post.recipes.length > 3" class="more-tag">
                  +{{ post.recipes.length - 3 }}个菜品
                </span>
              </div>
            </div>

            <!-- 互动区域 -->
            <div class="post-actions">
              <div class="action-item" @click.stop="toggleLike(post)">
                <span class="action-icon">{{ post.isLiked ? '❤️' : '🤍' }}</span>
                <span class="action-count">{{ post.likeCount }}</span>
              </div>
              <div class="action-item" @click.stop="goToPostDetail(post.id)">
                <span class="action-icon">💬</span>
                <span class="action-count">{{ post.commentCount }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 加载更多 -->
        <div v-if="hasMore && !loading" class="load-more">
          <button @click="loadMorePosts" class="load-more-btn" :disabled="loadingMore">
            {{ loadingMore ? '加载中...' : '加载更多' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { getCommunityPosts, likePost, getCurrentUser } from '../services/api'

export default {
  name: 'Community',
  data() {
    return {
      posts: [],
      loading: true,
      loadingMore: false,
      currentPage: 1,
      hasMore: true
    }
  },
  async mounted() {
    // 检查用户登录状态
    const response = await getCurrentUser()
    if (!response.data.success) {
      this.$router.push('/login')
      return
    }

    await this.loadPosts()
  },
  methods: {
    async loadPosts(page = 1) {
      try {
        const response = await getCommunityPosts({
          page: page,
          limit: 20
        })

        if (response.data.success) {
          if (page === 1) {
            this.posts = response.data.data
          } else {
            this.posts = [...this.posts, ...response.data.data]
          }

          this.hasMore = response.data.data.length === 20
          this.currentPage = page
        }
      } catch (error) {
        console.error('加载帖子失败:', error)
        this.$message.error('加载帖子失败')
      } finally {
        this.loading = false
        this.loadingMore = false
      }
    },

    async loadMorePosts() {
      if (this.loadingMore || !this.hasMore) return

      this.loadingMore = true
      await this.loadPosts(this.currentPage + 1)
    },

    async toggleLike(post) {
      try {
        const response = await likePost(post.id)
        if (response.data.success) {
          post.isLiked = !post.isLiked
          post.likeCount += response.data.action === 'like' ? 1 : -1
        }
      } catch (error) {
        console.error('点赞失败:', error)
        this.$message.error('操作失败')
      }
    },

    goToPostDetail(postId) {
      this.$router.push(`/community/post/${postId}`)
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
.community-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.page-header {
  text-align: center;
  margin-bottom: 30px;
}

.page-header h1 {
  font-size: 2.5rem;
  color: #333;
  margin-bottom: 10px;
}

.page-header p {
  color: #666;
  font-size: 1.1rem;
}

.create-post-btn-container {
  display: flex;
  justify-content: flex-end;
  margin-bottom: 30px;
}

.create-post-btn {
  background: linear-gradient(135deg, #ff6b35 0%, #f7931e 100%);
  color: white;
  padding: 12px 24px;
  border-radius: 25px;
  text-decoration: none;
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(255, 107, 53, 0.3);
}

.create-post-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(255, 107, 53, 0.4);
}

.posts-container {
  min-height: 400px;
}

.posts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
}

.post-card {
  background: linear-gradient(135deg, #ffffff 0%, #fefefe 50%, #fafafa 100%);
  border-radius: 20px;
  padding: 24px;
  box-shadow: 0 8px 32px rgba(139, 69, 19, 0.15), 0 2px 8px rgba(139, 69, 19, 0.1);
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  cursor: pointer;
  border: 1px solid rgba(218, 165, 32, 0.2);
  backdrop-filter: blur(10px);
}

.post-card:hover {
  transform: translateY(-8px) scale(1.02);
  box-shadow: 0 20px 60px rgba(139, 69, 19, 0.25), 0 8px 24px rgba(139, 69, 19, 0.15);
  border-color: rgba(218, 165, 32, 0.4);
}

.post-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #ff6b35 0%, #f7931e 100%);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  font-size: 16px;
}

.username {
  font-weight: 500;
  color: #333;
}

.post-time {
  color: #999;
  font-size: 14px;
}

.post-content {
  margin-bottom: 16px;
}

.post-content p {
  color: #333;
  line-height: 1.6;
  margin: 0;
  word-break: break-word;
}

.recipes-preview {
  margin-bottom: 16px;
}

.recipes-preview h4 {
  margin: 0 0 8px 0;
  color: #666;
  font-size: 14px;
  font-weight: 500;
}

.recipe-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.recipe-tag {
  background: #f8f9fa;
  color: #495057;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 14px;
  border: 1px solid #e9ecef;
}

.more-tag {
  background: #e9ecef;
  color: #6c757d;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 14px;
}

.post-actions {
  display: flex;
  gap: 24px;
  padding-top: 16px;
  border-top: 1px solid #f0f0f0;
}

.action-item {
  display: flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.action-item:hover {
  opacity: 0.7;
}

.action-icon {
  font-size: 18px;
}

.action-count {
  color: #666;
  font-size: 14px;
  font-weight: 500;
}

.loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #ff6b35;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 16px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.empty-state {
  text-align: center;
  padding: 80px 20px;
  color: #666;
}

.empty-icon {
  font-size: 4rem;
  margin-bottom: 20px;
}

.empty-state h3 {
  margin-bottom: 10px;
  color: #333;
}

.create-first-btn {
  display: inline-block;
  background: linear-gradient(135deg, #ff6b35 0%, #f7931e 100%);
  color: white;
  padding: 12px 24px;
  border-radius: 25px;
  text-decoration: none;
  font-weight: 500;
  margin-top: 20px;
  transition: all 0.3s ease;
}

.create-first-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(255, 107, 53, 0.4);
}

.load-more {
  text-align: center;
  margin-top: 40px;
}

.load-more-btn {
  background: #f8f9fa;
  color: #495057;
  border: 1px solid #dee2e6;
  padding: 12px 24px;
  border-radius: 25px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.3s ease;
}

.load-more-btn:hover:not(:disabled) {
  background: #e9ecef;
  border-color: #adb5bd;
}

.load-more-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

@media (max-width: 768px) {
  .posts-grid {
    grid-template-columns: 1fr;
  }

  .create-post-btn-container {
    justify-content: center;
  }

  .post-card {
    padding: 16px;
  }

  .post-actions {
    gap: 16px;
  }
}
</style>
