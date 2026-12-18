<template>
  <div class="recommendations">
    <div class="container">
      <div class="page-header">
        <h2>为你推荐</h2>
        <button @click="handleRefresh" class="btn btn-secondary" :disabled="loading">
          {{ loading ? '推荐中...' : '换一批' }}
        </button>
      </div>

      <div v-if="loading && recommendations.length === 0" class="loading">
        正在为你推荐合适的菜品...
      </div>

      <div v-else-if="error" class="error">
        {{ error }}
      </div>

      <div v-else-if="recommendations.length === 0" class="empty">
        <p>暂无推荐结果，请调整筛选条件后重试</p>
        <button @click="goHome" class="btn">返回首页</button>
      </div>

      <div v-else class="recommendations-list">
        <RecipeCard
          v-for="recipe in recommendations"
          :key="recipe.id"
          :recipe="recipe"
          :userId="userId"
          @choose="handleChooseRecipe"
        />
      </div>
    </div>
  </div>
</template>

<script>
import RecipeCard from '../components/RecipeCard.vue'
import { getRecommendations, addUserHistory } from '../services/api'
import { useRouter } from 'vue-router'

export default {
  name: 'Recommendations',
  components: {
    RecipeCard
  },
  setup() {
    const router = useRouter()
    return { router }
  },
  data() {
    return {
      recommendations: [],
      loading: false,
      error: null,
      userId: null,
      formData: null
    }
  },
  mounted() {
    // 从路由状态获取推荐数据
    if (this.$route.state && this.$route.state.recommendations) {
      this.recommendations = this.$route.state.recommendations
      this.formData = this.$route.state.formData
      this.userId = parseInt(this.$route.query.userId) || 1
    } else {
      // 如果没有状态数据，尝试从 sessionStorage 恢复表单数据
      const savedFormData = sessionStorage.getItem('recommendationFormData')
      if (savedFormData) {
        try {
          this.formData = JSON.parse(savedFormData)
        } catch (e) {
          console.error('解析保存的表单数据失败:', e)
        }
      }
      // 重新获取推荐
      this.fetchRecommendations()
    }
  },
  methods: {
    async fetchRecommendations() {
      this.loading = true
      this.error = null

      try {
        const userId = parseInt(this.$route.query.userId) || 1
        this.userId = userId

        const params = { userId }

        if (this.formData) {
          if (this.formData.maxCookTime) {
            params.maxCookTime = this.formData.maxCookTime
          }
          if (this.formData.availableIngredients) {
            params.availableIngredients = this.formData.availableIngredients
          }
        }

        const response = await getRecommendations(params)

        if (response.data.success) {
          this.recommendations = response.data.data
        } else {
          this.error = response.data.message || '获取推荐失败'
        }
      } catch (error) {
        console.error('获取推荐失败:', error)
        this.error = '获取推荐失败，请检查网络连接或稍后重试'
      } finally {
        this.loading = false
      }
    },

    async handleRefresh() {
      await this.fetchRecommendations()
    },

    async handleChooseRecipe(recipe) {
      if (!this.userId) {
        alert('请先设置用户ID')
        return
      }

      try {
        // 记录用户选择
        await addUserHistory({
          userId: this.userId,
          recipeId: recipe.id
        })

        alert(`已选择：${recipe.name}\n推荐理由：${recipe.recommendationReason}`)
      } catch (error) {
        console.error('记录历史失败:', error)
        // 即使记录失败，也提示用户选择成功
        alert(`已选择：${recipe.name}`)
      }
    },

    goHome() {
      this.router.push('/')
    }
  }
}
</script>

<style scoped>
.recommendations {
  min-height: calc(100vh - 200px);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 40px;
  background: linear-gradient(135deg, #ffffff 0%, #fefefe 50%, #fafafa 100%);
  padding: 32px;
  border-radius: 20px;
  box-shadow: 0 8px 32px rgba(139, 69, 19, 0.15), 0 2px 8px rgba(139, 69, 19, 0.1);
  border: 1px solid rgba(218, 165, 32, 0.2);
  backdrop-filter: blur(10px);
}

.page-header h2 {
  color: #333;
  font-size: 28px;
}

.recommendations-list {
  display: flex;
  flex-direction: column;
}

.empty {
  text-align: center;
  padding: 60px 20px;
  background: white;
  border-radius: 12px;
  color: #666;
}

.empty p {
  margin-bottom: 24px;
  font-size: 18px;
}
</style>
