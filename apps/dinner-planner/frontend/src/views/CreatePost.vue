<template>
  <div class="create-post-page">
    <div class="container">
      <!-- 页面头部 -->
      <div class="page-header">
        <button @click="goBack" class="back-btn">
          ← 返回社区
        </button>
        <h1>发布菜单</h1>
      </div>

      <div class="create-form">
        <!-- 文案编辑 -->
        <div class="form-section">
          <label class="form-label">
            <span class="label-icon">📝</span>
            文案内容
          </label>
          <textarea
            v-model="postData.content"
            placeholder="分享你的美食故事..."
            class="content-input"
            rows="4"
          ></textarea>
          <div class="char-count">
            {{ postData.content.length }}/500
          </div>
        </div>

        <!-- 菜品选择 -->
        <div class="form-section">
          <label class="form-label">
            <span class="label-icon">🍽️</span>
            选择菜品
            <span class="selected-count">({{ selectedRecipes.length }}/{{ userRecipes.length }})</span>
          </label>

          <!-- 从历史菜单导入 -->
          <div class="import-section">
            <button @click="showHistoryModal = true" class="import-btn">
              📚 从历史菜单导入
            </button>
          </div>

          <!-- 全选/取消全选 -->
          <div class="bulk-actions">
            <button @click="toggleSelectAll" class="select-all-btn">
              {{ allSelected ? '取消全选' : '全选' }}
            </button>
            <button @click="clearSelection" class="clear-btn">
              清空选择
            </button>
          </div>

          <!-- 菜品列表 -->
          <div v-if="userRecipes.length > 0" class="recipes-grid">
            <div
              v-for="recipe in userRecipes"
              :key="recipe.id"
              class="recipe-item"
              :class="{ selected: selectedRecipes.includes(recipe.id) }"
              @click="toggleRecipeSelection(recipe.id)"
            >
              <div class="recipe-checkbox">
                <input
                  type="checkbox"
                  :checked="selectedRecipes.includes(recipe.id)"
                  @change.stop="toggleRecipeSelection(recipe.id)"
                />
              </div>
              <div class="recipe-info">
                <h3>{{ recipe.name }}</h3>
                <div class="recipe-meta">
                  <span class="cuisine">{{ recipe.cuisine }}</span>
                  <span class="taste">{{ recipe.taste }}</span>
                  <span class="cook-time">{{ recipe.cookTime }}分钟</span>
                </div>
              </div>
            </div>
          </div>

          <div v-else class="empty-recipes">
            <div class="empty-icon">🍽️</div>
            <p>你还没有菜品，去添加一些吧！</p>
            <router-link to="/management" class="add-recipe-btn">
              添加菜品
            </router-link>
          </div>
        </div>

        <!-- 发布按钮 -->
        <div class="form-actions">
          <button
            @click="publishPost"
            :disabled="!canPublish"
            class="publish-btn"
          >
            {{ publishing ? '发布中...' : '发布菜单' }}
          </button>
        </div>
      </div>

      <!-- 历史菜单导入弹窗 -->
      <div v-if="showHistoryModal" class="modal-overlay" @click="showHistoryModal = false">
        <div class="modal-content" @click.stop>
          <div class="modal-header">
            <h3>从历史菜单导入</h3>
            <button @click="showHistoryModal = false" class="close-btn">×</button>
          </div>

          <div class="modal-body">
            <div v-if="mealHistory.length > 0" class="history-list">
              <div
                v-for="meal in mealHistory"
                :key="meal.id"
                class="history-item"
                @click="importFromHistory(meal)"
              >
                <div class="meal-header">
                  <h4>{{ meal.mealName }}</h4>
                  <span class="meal-time">{{ formatTime(meal.createdAt) }}</span>
                </div>
                <div class="meal-recipes">
                  <span
                    v-for="recipeId in meal.recipes"
                    :key="recipeId"
                    class="recipe-tag"
                  >
                    {{ getRecipeNameById(recipeId) }}
                  </span>
                </div>
                <div class="import-btn-small">
                  导入这个菜单
                </div>
              </div>
            </div>

            <div v-else class="empty-history">
              <p>还没有历史菜单</p>
              <router-link to="/meal-planning" class="create-meal-btn">
                去生成菜单
              </router-link>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import {
  getMealRecipes,
  getMealHistory,
  createCommunityPost,
  getCurrentUser
} from '../services/api'

export default {
  name: 'CreatePost',
  data() {
    return {
      postData: {
        content: '',
        recipeIds: []
      },
      userRecipes: [],
      selectedRecipes: [],
      mealHistory: [],
      showHistoryModal: false,
      publishing: false,
      loading: true
    }
  },
  computed: {
    canPublish() {
      return this.postData.content.trim().length > 0 &&
             this.selectedRecipes.length > 0 &&
             !this.publishing
    },
    allSelected() {
      return this.selectedRecipes.length === this.userRecipes.length && this.userRecipes.length > 0
    }
  },
  async mounted() {
    // 检查用户登录状态
    const userResponse = await getCurrentUser()
    if (!userResponse.data.success) {
      this.$router.push('/login')
      return
    }

    await this.loadData()
  },
  methods: {
    async loadData() {
      try {
        // 加载用户的菜品
        const recipesResponse = await getMealRecipes()
        if (recipesResponse.data.success) {
          this.userRecipes = recipesResponse.data.data
        }

        // 加载历史菜单
        const historyResponse = await getMealHistory()
        if (historyResponse.data.success) {
          this.mealHistory = historyResponse.data.data
        }
      } catch (error) {
        console.error('加载数据失败:', error)
        this.$message.error('加载数据失败')
      } finally {
        this.loading = false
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
        this.selectedRecipes = this.userRecipes.map(recipe => recipe.id)
      }
    },

    clearSelection() {
      this.selectedRecipes = []
    },

    importFromHistory(meal) {
      try {
        // 从历史菜单导入菜品
        const recipeIds = Array.isArray(meal.recipes) ? meal.recipes : JSON.parse(meal.recipes || '[]')

        // 过滤出当前用户存在的菜品
        const validRecipeIds = recipeIds.filter(recipeId => {
          return this.userRecipes.some(recipe => recipe.id === recipeId)
        })

        if (validRecipeIds.length === 0) {
          this.$message.warning('没有找到可导入的菜品')
          return
        }

        // 合并菜品ID，避免重复
        const newSelectedRecipes = [...new Set([...this.selectedRecipes, ...validRecipeIds])]
        this.selectedRecipes = newSelectedRecipes

        this.showHistoryModal = false
        this.$message.success(`成功导入 ${validRecipeIds.length} 个菜品${validRecipeIds.length < recipeIds.length ? `，${recipeIds.length - validRecipeIds.length} 个菜品不存在` : ''}`)
      } catch (error) {
        console.error('导入历史菜单失败:', error)
        this.$message.error('导入失败，请重试')
      }
    },

    getRecipeNameById(recipeId) {
      const recipe = this.userRecipes.find(r => r.id === recipeId)
      return recipe ? recipe.name : `菜品${recipeId}`
    },

    async publishPost() {
      if (!this.canPublish) return

      this.publishing = true
      try {
        const response = await createCommunityPost({
          content: this.postData.content.trim(),
          recipeIds: this.selectedRecipes
        })

        if (response.data.success) {
          this.$message.success('发布成功！')
          this.$router.push('/community')
        } else {
          this.$message.error(response.data.message || '发布失败')
        }
      } catch (error) {
        console.error('发布失败:', error)
        this.$message.error('发布失败，请重试')
      } finally {
        this.publishing = false
      }
    },

    goBack() {
      this.$router.push('/community')
    },

    formatTime(timeString) {
      const date = new Date(timeString)
      return date.toLocaleDateString('zh-CN') + ' ' + date.toLocaleTimeString('zh-CN', {
        hour: '2-digit',
        minute: '2-digit'
      })
    }
  }
}
</script>

<style scoped>
.create-post-page {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}

.page-header {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 30px;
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

.page-header h1 {
  color: #333;
  margin: 0;
  font-size: 24px;
}

.create-form {
  background: white;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.form-section {
  margin-bottom: 32px;
}

.form-label {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  color: #333;
  margin-bottom: 12px;
  font-size: 16px;
}

.label-icon {
  font-size: 18px;
}

.selected-count {
  color: #667eea;
  font-weight: 500;
  margin-left: auto;
}

.content-input {
  width: 100%;
  padding: 16px;
  border: 1px solid #dee2e6;
  border-radius: 12px;
  resize: vertical;
  font-family: inherit;
  font-size: 16px;
  line-height: 1.5;
  transition: all 0.3s ease;
}

.content-input:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2);
}

.char-count {
  text-align: right;
  color: #999;
  font-size: 14px;
  margin-top: 4px;
}

.import-section {
  margin-bottom: 16px;
}

.import-btn {
  background: #e3f2fd;
  color: #1976d2;
  border: 1px solid #bbdefb;
  padding: 8px 16px;
  border-radius: 20px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.3s ease;
}

.import-btn:hover {
  background: #bbdefb;
  border-color: #90caf9;
}

.bulk-actions {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.select-all-btn, .clear-btn {
  padding: 8px 16px;
  border: 1px solid #dee2e6;
  border-radius: 20px;
  background: white;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.3s ease;
}

.select-all-btn:hover, .clear-btn:hover {
  background: #f8f9fa;
  border-color: #adb5bd;
}

.recipes-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: 12px;
  max-height: 400px;
  overflow-y: auto;
  padding: 4px;
}

.recipe-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  border: 1px solid #e9ecef;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  background: white;
}

.recipe-item:hover {
  border-color: #667eea;
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.1);
}

.recipe-item.selected {
  border-color: #667eea;
  background: #f0f4ff;
}

.recipe-checkbox input {
  width: 18px;
  height: 18px;
}

.recipe-info {
  flex: 1;
}

.recipe-info h3 {
  margin: 0 0 4px 0;
  color: #333;
  font-size: 16px;
}

.recipe-meta {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.recipe-meta span {
  font-size: 12px;
  color: #666;
  background: #f8f9fa;
  padding: 2px 6px;
  border-radius: 8px;
}

.empty-recipes {
  text-align: center;
  padding: 40px 20px;
  color: #666;
}

.empty-icon {
  font-size: 3rem;
  margin-bottom: 16px;
}

.add-recipe-btn {
  display: inline-block;
  background: #667eea;
  color: white;
  padding: 10px 20px;
  border-radius: 20px;
  text-decoration: none;
  font-weight: 500;
  transition: all 0.3s ease;
}

.add-recipe-btn:hover {
  background: #5a67d8;
  transform: translateY(-2px);
}

.form-actions {
  text-align: center;
  padding-top: 20px;
  border-top: 1px solid #e9ecef;
}

.publish-btn {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  padding: 16px 32px;
  border-radius: 25px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
}

.publish-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
}

.publish-btn:disabled {
  background: #6c757d;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

/* 弹窗样式 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 16px;
  width: 90%;
  max-width: 600px;
  max-height: 80vh;
  overflow: hidden;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid #e9ecef;
}

.modal-header h3 {
  margin: 0;
  color: #333;
}

.close-btn {
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: #999;
  padding: 0;
  width: 30px;
  height: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: all 0.3s ease;
}

.close-btn:hover {
  background: #f8f9fa;
  color: #333;
}

.modal-body {
  padding: 24px;
  max-height: 60vh;
  overflow-y: auto;
}

.history-list {
  space-y: 16px;
}

.history-item {
  border: 1px solid #e9ecef;
  border-radius: 12px;
  padding: 16px;
  cursor: pointer;
  transition: all 0.3s ease;
  background: #f8f9fa;
}

.history-item:hover {
  border-color: #667eea;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.1);
}

.meal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.meal-header h4 {
  margin: 0;
  color: #333;
}

.meal-time {
  color: #999;
  font-size: 14px;
}

.meal-recipes {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 12px;
}

.recipe-tag {
  background: #e9ecef;
  color: #495057;
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 14px;
}

.import-btn-small {
  color: #667eea;
  font-size: 14px;
  font-weight: 500;
  text-align: center;
}

.empty-history {
  text-align: center;
  padding: 40px 20px;
  color: #666;
}

.create-meal-btn {
  display: inline-block;
  background: #667eea;
  color: white;
  padding: 10px 20px;
  border-radius: 20px;
  text-decoration: none;
  font-weight: 500;
  margin-top: 16px;
  transition: all 0.3s ease;
}

.create-meal-btn:hover {
  background: #5a67d8;
  transform: translateY(-2px);
}

@media (max-width: 768px) {
  .recipes-grid {
    grid-template-columns: 1fr;
  }

  .bulk-actions {
    flex-direction: column;
  }

  .recipe-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }

  .modal-content {
    width: 95%;
    margin: 20px;
  }
}
</style>
