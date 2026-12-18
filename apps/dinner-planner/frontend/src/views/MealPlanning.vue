<template>
  <div class="meal-planning">
    <div class="container">
      <h2>这一顿 - 生成菜单</h2>

      <!-- 菜品选择区域 -->
      <div class="recipes-section">
        <div class="section-header">
          <h3>选择菜品</h3>
          <button
            @click="toggleSelectAll"
            class="select-all-btn"
          >
            {{ isAllSelected ? '取消全选' : '全选' }}
          </button>
        </div>

        <div class="recipes-grid">
          <div
            v-for="recipe in recipes"
            :key="recipe.id"
            :class="['recipe-card', { selected: isRecipeSelected(recipe.id) }]"
            @click="toggleRecipeSelection(recipe.id)"
          >
            <div class="recipe-checkbox">
              <input
                type="checkbox"
                :checked="isRecipeSelected(recipe.id)"
                @change.stop="toggleRecipeSelection(recipe.id)"
              />
            </div>
            <h4>{{ recipe.name }}</h4>
            <div class="ingredients-preview">
              <small>食材：{{ getIngredientsPreview(recipe.ingredients) }}</small>
            </div>
          </div>
        </div>

        <div class="selected-count">
          已选择 {{ selectedRecipes.length }} 个菜品
        </div>
      </div>

      <!-- 生成菜单按钮 -->
      <div class="generate-section">
        <button
          @click="generateMeal"
          :disabled="selectedRecipes.length === 0"
          class="generate-btn"
        >
          生成菜单
        </button>
      </div>

      <!-- 历史菜单区域 -->
      <div class="history-section">
        <div class="history-header">
          <h3>历史菜单 ({{ mealHistory.length }}个)</h3>
          <div style="display: flex; gap: 10px;">
            <button @click="loadMealHistory" class="test-btn" style="background: #6c757d; color: white; border: none; padding: 5px 10px; border-radius: 4px; cursor: pointer;">重新加载</button>
            <button @click="showStatus" class="test-btn" style="background: #6f42c1; color: white; border: none; padding: 5px 10px; border-radius: 4px; cursor: pointer;">📊 显示状态</button>
            <button @click="createTestMeal" class="test-btn" style="background: #ffc107; color: black; border: none; padding: 5px 10px; border-radius: 4px; cursor: pointer;">➕ 创建测试菜单</button>
            <button @click="quickDelete" class="test-btn" style="background: #dc3545; color: white; border: none; padding: 8px 16px; border-radius: 6px; cursor: pointer; font-weight: bold; font-size: 14px;">⚡ 快速删除</button>
            <button @click="testDelete" class="test-btn" style="background: #28a745; color: white; border: none; padding: 8px 16px; border-radius: 6px; cursor: pointer; font-weight: bold; font-size: 14px;">🗑️ 测试删除</button>
            <button @click="checkConnection" class="test-btn" style="background: #17a2b8; color: white; border: none; padding: 5px 10px; border-radius: 4px; cursor: pointer;">🔗 检查连接</button>
          </div>
        </div>
        <div class="history-list">
          <div
            v-for="meal in mealHistory"
            :key="meal.id"
            class="history-item"
          >
            <div class="history-header">
              <h4>{{ meal.mealName }}</h4>
              <div class="history-actions">
                <small>{{ formatDate(meal.createdAt) }}</small>
                <button @click="deleteMealHistory(meal.id)" class="delete-btn" title="删除历史菜单">
                  🗑️
                </button>
              </div>
            </div>
            <div class="history-details">
              <div class="history-recipes">
                <strong>菜品：</strong>
                <span v-for="(recipeId, index) in meal.recipes" :key="recipeId">
                  {{ getRecipeNameById(recipeId) }}
                  <span v-if="index < meal.recipes.length - 1">、</span>
                </span>
              </div>
              <div class="history-ingredients">
                <strong>食材：</strong>
                {{ meal.selectedIngredients.join('、') }}
              </div>
            </div>
          </div>
          <div v-if="mealHistory.length === 0" class="no-history">
            暂无历史菜单
          </div>
        </div>
      </div>
    </div>

    <!-- 菜单详情弹窗 -->
    <div v-if="showMealModal" class="modal-overlay" @click="closeMealModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>菜单详情</h3>
          <button @click="closeMealModal" class="close-btn">&times;</button>
        </div>
        <div class="modal-body">
          <div class="meal-recipes">
            <h4>选中菜品：</h4>
            <ul>
              <li v-for="recipe in generatedMeal.recipes" :key="recipe.id">
                {{ recipe.name }}
              </li>
            </ul>
          </div>
        </div>
        <div class="modal-footer">
          <button @click="handleIngredientsBtnClick" class="ingredients-btn">
            生成食材清单
          </button>
        </div>
      </div>
    </div>

    <!-- 食材清单弹窗 -->
    <div v-if="showIngredientsModal" class="modal-overlay" @click="closeIngredientsModal">
      <div class="modal-content large-modal" @click.stop>
        <div class="modal-header">
          <h3>食材清单</h3>
          <button @click="closeIngredientsModal" class="close-btn">&times;</button>
        </div>
        <div class="modal-body">
          <div class="ingredients-section">
            <div class="section-header">
              <h4>选择需要的食材</h4>
              <button
                @click="toggleSelectAllIngredients"
                class="select-all-btn small"
              >
                {{ areAllIngredientsSelected ? '取消全选' : '全选' }}
              </button>
            </div>
            <div class="ingredients-grid">
              <div
                v-for="ingredient in generatedMeal.ingredients"
                :key="ingredient"
                :class="['ingredient-item', { selected: isIngredientSelected(ingredient) }]"
                @click="toggleIngredientSelection(ingredient)"
              >
                <input
                  type="checkbox"
                  :checked="isIngredientSelected(ingredient)"
                  @change.stop="toggleIngredientSelection(ingredient)"
                />
                <span>{{ ingredient }}</span>
              </div>
            </div>
            <div class="selected-count">
              已选择 {{ selectedIngredients.length }} 个食材
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button @click="placeOrder" class="order-btn">
            下单
          </button>
        </div>
      </div>
    </div>

    <!-- 加载提示 -->
    <div v-if="loading" class="loading-overlay">
      <div class="loading-content">
        <div class="spinner"></div>
        <p>{{ loadingMessage }}</p>
      </div>
    </div>
  </div>
</template>

<script>
import { getMealRecipes, generateMeal as generateMealApi, saveMeal, getMealHistory, deleteMealHistory, getCurrentUser } from '../services/api.js'

export default {
  name: 'MealPlanning',
  data() {
    return {
      recipes: [], // 所有菜品
      selectedRecipes: [], // 选中的菜品ID
      mealHistory: [], // 历史菜单
      generatedMeal: { // 生成的菜单
        recipes: [],
        ingredients: []
      },
      selectedIngredients: [], // 选中的食材
      showMealModal: false,
      showIngredientsModal: false,
      loading: false,
      loadingMessage: ''
    }
  },
  computed: {
    isAllSelected() {
      return this.selectedRecipes.length === this.recipes.length && this.recipes.length > 0
    },
    areAllIngredientsSelected() {
      return this.selectedIngredients.length === this.generatedMeal.ingredients.length && this.generatedMeal.ingredients.length > 0
    }
  },
  async mounted() {
    // 检查用户登录状态
    try {
      const response = await getCurrentUser()
      if (!response.data.success) {
        alert('请先登录')
        this.$router.push('/login')
        return
      }
    } catch (error) {
      alert('请先登录')
      this.$router.push('/login')
      return
    }

    await this.loadRecipes()
    await this.loadMealHistory()
  },
  methods: {
    async loadRecipes() {
      try {
        const response = await getMealRecipes()
        if (response.data.success) {
          this.recipes = response.data.data
        } else {
          alert(response.data.message || '加载菜品失败')
        }
      } catch (error) {
        console.error('加载菜品失败:', error)
        alert('加载菜品失败')
      }
    },

    async loadMealHistory() {
      try {
        console.log('开始加载历史菜单...')
        const response = await getMealHistory()
        console.log('历史菜单响应:', response.data)

        if (response.data.success) {
          this.mealHistory = response.data.data
          console.log(`成功加载 ${this.mealHistory.length} 个历史菜单`)
        } else {
          console.error('加载历史菜单失败:', response.data.message)
          this.$message.error(response.data.message || '加载历史菜单失败')
        }
      } catch (error) {
        console.error('加载历史菜单失败:', error)
        if (error.response) {
          console.error('响应状态:', error.response.status)
          if (error.response.status === 401) {
            console.log('用户未登录，跳转到登录页面')
            this.$message.warning('请先登录')
            this.$router.push('/login')
          } else {
            this.$message.error('加载历史菜单失败')
          }
        } else {
          this.$message.error('网络错误，无法加载历史菜单')
        }
      }
    },

    isRecipeSelected(recipeId) {
      return this.selectedRecipes.includes(recipeId)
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
      if (this.isAllSelected) {
        this.selectedRecipes = []
      } else {
        this.selectedRecipes = this.recipes.map(recipe => recipe.id)
      }
    },

    async generateMeal() {
      if (this.selectedRecipes.length === 0) {
        alert('请至少选择一个菜品')
        return
      }

      this.loading = true
      this.loadingMessage = '正在生成菜单...'

      try {
        const response = await generateMealApi({
          recipeIds: this.selectedRecipes
        })

        if (response.data.success) {
          this.generatedMeal = response.data.data
          this.showMealModal = true
        } else {
          alert(response.data.message || '生成菜单失败')
        }
      } catch (error) {
        console.error('生成菜单失败:', error)
        alert('生成菜单失败')
      } finally {
        this.loading = false
      }
    },

    handleIngredientsBtnClick() {
      this.showMealModal = false
      this.showIngredientsModal = true
      // 默认全选所有食材
      this.selectedIngredients = [...this.generatedMeal.ingredients]
    },


    isIngredientSelected(ingredient) {
      return this.selectedIngredients.includes(ingredient)
    },

    toggleIngredientSelection(ingredient) {
      const index = this.selectedIngredients.indexOf(ingredient)
      if (index > -1) {
        this.selectedIngredients.splice(index, 1)
      } else {
        this.selectedIngredients.push(ingredient)
      }
    },

    toggleSelectAllIngredients() {
      if (this.areAllIngredientsSelected) {
        this.selectedIngredients = []
      } else {
        this.selectedIngredients = [...this.generatedMeal.ingredients]
      }
    },

    async placeOrder() {
      if (this.selectedIngredients.length === 0) {
        alert('请至少选择一个食材')
        return
      }

      this.loading = true
      this.loadingMessage = '正在保存菜单...'

      try {
        const response = await saveMeal({
          mealName: `菜单 ${new Date().toLocaleString()}`,
          recipeIds: this.selectedRecipes,
          selectedIngredients: this.selectedIngredients
        })

        if (response.data.success) {
          alert('下单成功！')
          this.closeIngredientsModal()
          await this.loadMealHistory() // 重新加载历史菜单
        } else {
          alert(response.data.message || '保存菜单失败')
        }
      } catch (error) {
        console.error('保存菜单失败:', error)
        alert('保存菜单失败')
      } finally {
        this.loading = false
      }
    },

    closeMealModal() {
      this.showMealModal = false
    },

    closeIngredientsModal() {
      this.showIngredientsModal = false
      this.selectedIngredients = []
    },

    getIngredientsPreview(ingredientsJson) {
      try {
        const ingredients = JSON.parse(ingredientsJson)
        return ingredients.slice(0, 3).join('、') + (ingredients.length > 3 ? '...' : '')
      } catch (error) {
        return '无食材信息'
      }
    },

    getRecipeNameById(recipeId) {
      const recipe = this.recipes.find(r => r.id === recipeId)
      return recipe ? recipe.name : `菜品${recipeId}`
    },

    formatDate(dateString) {
      const date = new Date(dateString)
      return date.toLocaleString()
    },

    async deleteMealHistory(mealId) {
      try {
        await this.$confirm('确定要删除这个历史菜单吗？删除后无法恢复。', '确认删除', {
          confirmButtonText: '确定删除',
          cancelButtonText: '取消',
          type: 'warning'
        })

        console.log('开始删除历史菜单:', mealId)

        // 首先检查用户登录状态
        const userResponse = await getCurrentUser()
        if (!userResponse.data.success) {
          this.$message.error('请先登录')
          this.$router.push('/login')
          return
        }

        const response = await deleteMealHistory(mealId)
        console.log('删除响应:', response.data)

        if (response.data.success) {
          this.$message.success('历史菜单删除成功')
          // 重新加载历史菜单
          await this.loadMealHistory()
        } else {
          console.error('删除失败:', response.data.message)
          this.$message.error(response.data.message || '删除失败')
        }
      } catch (error) {
        if (error === 'cancel') {
          // 用户取消删除
          return
        }
        console.error('删除历史菜单失败:', error)
        if (error.response) {
          console.error('响应状态:', error.response.status)
          console.error('响应数据:', error.response.data)
          if (error.response.status === 401) {
            this.$message.error('登录已过期，请重新登录')
            this.$router.push('/login')
          } else {
            this.$message.error(`删除失败: ${error.response.data.message || error.response.statusText}`)
          }
        } else {
          this.$message.error('网络错误，请检查连接后重试')
        }
      }
    },

    async testDelete() {
      console.log('=== 测试删除功能开始 ===')
      console.log('当前历史菜单:', this.mealHistory)
      console.log('历史菜单数量:', this.mealHistory.length)

      if (this.mealHistory.length === 0) {
        console.log('没有历史菜单，显示警告')
        this.$message.warning('没有历史菜单可以删除')
        return
      }

      // 显示开始提示
      this.$message.info('开始测试删除功能，请查看控制台日志')
      console.log('✅ 按钮点击确认，开始测试删除')

      // 首先检查用户登录状态
      console.log('检查用户登录状态...')
      try {
        const userResponse = await getCurrentUser()
        console.log('用户状态响应:', userResponse.data)

        if (!userResponse.data.success) {
          console.error('用户未登录')
          this.$message.error('请先登录后再测试删除功能')
          this.$router.push('/login')
          return
        }

        console.log('用户已登录，继续测试删除')
      } catch (loginError) {
        console.error('检查登录状态失败:', loginError)
        this.$message.error('登录状态检查失败，请重新登录')
        this.$router.push('/login')
        return
      }

      const testMealId = this.mealHistory[0].id
      console.log('测试删除菜单ID:', testMealId)

      // 使用更友好的确认方式
      const confirmDelete = await this.$confirm(
        `确定要删除历史菜单 "${this.mealHistory[0].mealName}" 吗？\n\n菜单ID: ${testMealId}\n\n这将发送DELETE请求到服务器，请查看控制台日志了解详细过程。`,
        '确认测试删除',
        {
          confirmButtonText: '确定删除',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).catch(() => {
        console.log('用户取消了删除操作')
        return false
      })

      if (!confirmDelete) {
        console.log('删除操作被用户取消')
        return
      }

      console.log('用户确认删除，继续执行')
      this.$message.info(`正在删除历史菜单ID: ${testMealId}...`)

      try {
        console.log('发送删除请求...')
        const response = await deleteMealHistory(testMealId)
        console.log('测试删除响应:', response)
        console.log('响应数据:', response.data)

        if (response.data.success) {
          this.$message.success('测试删除成功！历史菜单已删除')
          // 重新加载历史菜单
          await this.loadMealHistory()
        } else {
          console.error('删除失败:', response.data.message)
          this.$message.error(`删除失败: ${response.data.message}`)
        }
      } catch (error) {
        console.error('测试删除失败:', error)
        if (error.response) {
          console.error('响应状态:', error.response.status)
          console.error('响应数据:', error.response.data)
          if (error.response.status === 401) {
            this.$message.error('登录已过期，请重新登录')
            this.$router.push('/login')
          } else if (error.response.status === 404) {
            this.$message.error('历史菜单不存在或已被删除')
          } else {
            this.$message.error(`删除失败: ${error.response.data.message || error.response.statusText}`)
          }
        } else {
          console.error('网络错误，详细错误:', error)
          this.$message.error('网络错误，请检查连接后重试')
        }
      }
    },

    async createTestMeal() {
      try {
        console.log('创建测试历史菜单...')

        // 首先检查用户登录状态
        const userResponse = await getCurrentUser()
        if (!userResponse.data.success) {
          this.$message.error('请先登录')
          this.$router.push('/login')
          return
        }

        // 创建一个测试菜单
        const testMealData = {
          mealName: `测试菜单 ${new Date().toLocaleTimeString()}`,
          recipeIds: [1], // 使用第一个菜品ID
          selectedIngredients: ['测试食材1', '测试食材2']
        }

        console.log('发送创建菜单请求:', testMealData)
        const response = await saveMeal(testMealData)
        console.log('创建菜单响应:', response.data)

        if (response.data.success) {
          this.$message.success('测试菜单创建成功')
          // 重新加载历史菜单
          await this.loadMealHistory()
        } else {
          this.$message.error(`创建失败: ${response.data.message}`)
        }
      } catch (error) {
        console.error('创建测试菜单失败:', error)
        this.$message.error('创建测试菜单失败，请查看控制台日志')
      }
    },

    async quickDelete() {
      console.log('=== 快速删除开始 ===')

      if (this.mealHistory.length === 0) {
        this.$message.warning('没有历史菜单可以删除')
        return
      }

      const testMealId = this.mealHistory[0].id
      console.log('快速删除菜单ID:', testMealId)

      this.$message.info(`正在快速删除历史菜单ID: ${testMealId}...`)

      try {
        console.log('发送DELETE请求...')
        const response = await deleteMealHistory(testMealId)
        console.log('快速删除响应:', response)
        console.log('响应数据:', response.data)

        if (response.data.success) {
          this.$message.success(`✅ 快速删除成功！删除了菜单ID: ${testMealId}`)
          await this.loadMealHistory()
        } else {
          this.$message.error(`删除失败: ${response.data.message}`)
        }
      } catch (error) {
        console.error('快速删除失败:', error)
        this.$message.error('快速删除失败，请查看控制台日志')
      }
    },

    showStatus() {
      const status = {
        历史菜单数量: this.mealHistory.length,
        当前菜单列表: this.mealHistory.map(m => ({ id: m.id, 名称: m.mealName })),
        选中的菜品数量: this.selectedRecipes.length,
        生成的菜单: this.generatedMeal.recipes ? this.generatedMeal.recipes.length : 0
      }

      console.log('=== 当前页面状态 ===', status)
      alert(`页面状态:\n历史菜单: ${status.历史菜单数量} 个\n选中菜品: ${status.选中的菜品数量} 个\n\n详细状态请查看控制台 (F12)`)
    },

    async checkConnection() {
      console.log('检查API连接...')
      console.log('当前环境:', process.env.NODE_ENV)

      try {
        // 测试后端API健康检查端点（通过前端代理）
        const healthResponse = await fetch('/api/health')
        console.log('健康检查响应:', healthResponse)

        if (healthResponse.ok) {
          const healthData = await healthResponse.json()
          console.log('健康检查数据:', healthData)
          this.$message.success('API连接正常')
        } else {
          console.error('健康检查失败:', healthResponse.status)
          this.$message.error(`API连接失败: ${healthResponse.status}`)
        }
      } catch (error) {
        console.error('连接检查失败:', error)
        this.$message.error('网络连接失败，请检查后端服务是否启动')
      }
    }
  }
}
</script>

<style scoped>
.meal-planning {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.container {
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

h2 {
  color: #333;
  margin-bottom: 30px;
  text-align: center;
}

.recipes-section, .history-section {
  margin-bottom: 30px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.section-header h3 {
  margin: 0;
  color: #666;
}

.select-all-btn {
  background: #007bff;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
}

.select-all-btn:hover {
  background: #0056b3;
}

.select-all-btn.small {
  padding: 6px 12px;
  font-size: 12px;
}

.recipes-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: 15px;
  margin-bottom: 20px;
}

.recipe-card {
  border: 2px solid #e9ecef;
  border-radius: 8px;
  padding: 15px;
  cursor: pointer;
  transition: all 0.2s;
  position: relative;
}

.recipe-card:hover {
  border-color: #007bff;
  box-shadow: 0 2px 8px rgba(0,123,255,0.2);
}

.recipe-card.selected {
  border-color: #28a745;
  background-color: #f8fff9;
}

.recipe-checkbox {
  position: absolute;
  top: 10px;
  right: 10px;
}

.recipe-checkbox input {
  width: 18px;
  height: 18px;
  cursor: pointer;
}

.recipe-card h4 {
  margin: 0 0 10px 0;
  color: #333;
  font-size: 16px;
}

.ingredients-preview {
  color: #666;
  font-size: 12px;
}

.selected-count {
  text-align: center;
  color: #666;
  font-size: 14px;
  margin-top: 10px;
}

.generate-section {
  text-align: center;
  margin: 30px 0;
}

.generate-btn {
  background: #28a745;
  color: white;
  border: none;
  padding: 12px 30px;
  border-radius: 6px;
  font-size: 16px;
  cursor: pointer;
  transition: background 0.2s;
}

.generate-btn:hover:not(:disabled) {
  background: #218838;
}

.generate-btn:disabled {
  background: #6c757d;
  cursor: not-allowed;
}

.history-list {
  max-height: 400px;
  overflow-y: auto;
}

.history-item {
  border: 1px solid #e9ecef;
  border-radius: 6px;
  padding: 15px;
  margin-bottom: 15px;
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 10px;
}

.history-actions {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 5px;
}

.history-header h4 {
  margin: 0;
  color: #333;
}

.history-header small {
  color: #666;
  font-size: 12px;
}

.history-details div {
  margin-bottom: 5px;
  font-size: 14px;
}

.history-details strong {
  color: #555;
}

.no-history {
  text-align: center;
  color: #666;
  padding: 40px;
  font-style: italic;
}

.delete-btn {
  background: none;
  border: none;
  color: #dc3545;
  cursor: pointer;
  font-size: 16px;
  padding: 2px 6px;
  border-radius: 3px;
  transition: background-color 0.2s;
}

.delete-btn:hover {
  background-color: #f8d7da;
}

/* 弹窗样式 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0,0,0,0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 8px;
  width: 90%;
  max-width: 600px;
  max-height: 80vh;
  overflow-y: auto;
}

.large-modal {
  max-width: 800px;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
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
  color: #666;
  padding: 0;
  width: 30px;
  height: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.modal-body {
  padding: 20px;
}

.modal-footer {
  padding: 20px;
  border-top: 1px solid #e9ecef;
  text-align: right;
}

.ingredients-btn, .order-btn {
  background: #007bff;
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
}

.order-btn {
  background: #28a745;
}

.ingredients-btn:hover, .order-btn:hover {
  opacity: 0.9;
}

.meal-recipes ul {
  margin: 10px 0;
  padding-left: 20px;
}

.meal-recipes li {
  margin-bottom: 5px;
  color: #555;
}

.ingredients-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 10px;
  margin: 15px 0;
}

.ingredient-item {
  display: flex;
  align-items: center;
  padding: 8px 12px;
  border: 2px solid #e9ecef;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
}

.ingredient-item:hover {
  border-color: #007bff;
}

.ingredient-item.selected {
  border-color: #28a745;
  background-color: #f8fff9;
}

.ingredient-item input {
  margin-right: 8px;
  cursor: pointer;
}

.ingredient-item span {
  font-size: 14px;
  color: #333;
}

/* 加载提示 */
.loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0,0,0,0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 2000;
}

.loading-content {
  background: white;
  padding: 30px;
  border-radius: 8px;
  text-align: center;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #007bff;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 15px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading-content p {
  margin: 0;
  color: #666;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .meal-planning {
    padding: 10px;
  }

  .container {
    padding: 15px;
  }

  .recipes-grid {
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 10px;
  }

  .section-header {
    flex-direction: column;
    gap: 10px;
    align-items: stretch;
  }

  .select-all-btn {
    align-self: flex-end;
  }

  .modal-content {
    width: 95%;
    margin: 10px;
  }

  .ingredients-grid {
    grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
  }
}
</style>
