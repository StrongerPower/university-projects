<template>
  <div class="recipe-management">
    <div class="container">
      <div class="page-header">
        <h1>菜单管理</h1>
        <button @click="showAddModal = true" class="btn btn-primary">
          <span class="icon">+</span> 添加菜品
        </button>
      </div>

      <!-- 筛选和搜索区域 -->
      <div class="filter-section card">
        <div class="filter-row">
          <div class="filter-item">
            <label>搜索菜品：</label>
            <input
              v-model="filters.search"
              type="text"
              placeholder="输入菜品名称..."
              class="input"
              @input="handleFilterChange"
            />
          </div>
          <div class="filter-item">
            <label>菜系：</label>
            <select v-model="filters.cuisine" class="input" @change="handleFilterChange">
              <option value="">全部</option>
              <option value="川菜">川菜</option>
              <option value="粤菜">粤菜</option>
              <option value="鲁菜">鲁菜</option>
              <option value="家常菜">家常菜</option>
            </select>
          </div>
          <div class="filter-item">
            <label>口味：</label>
            <select v-model="filters.taste" class="input" @change="handleFilterChange">
              <option value="">全部</option>
              <option value="麻辣">麻辣</option>
              <option value="清淡">清淡</option>
              <option value="酸甜">酸甜</option>
              <option value="咸鲜">咸鲜</option>
              <option value="酸辣">酸辣</option>
            </select>
          </div>
          <div class="filter-item">
            <label>难度：</label>
            <select v-model="filters.difficulty" class="input" @change="handleFilterChange">
              <option value="">全部</option>
              <option value="简单">简单</option>
              <option value="中等">中等</option>
              <option value="困难">困难</option>
            </select>
          </div>
          <div class="filter-item">
            <label>最大制作时间：</label>
            <input
              v-model.number="filters.maxCookTime"
              type="number"
              placeholder="分钟"
              class="input"
              min="0"
              @input="handleFilterChange"
            />
          </div>
          <div class="filter-item">
            <button @click="resetFilters" class="btn btn-secondary">重置</button>
          </div>
        </div>
      </div>

      <!-- 菜品列表 -->
      <div class="recipes-table card">
        <div v-if="loading" class="loading">加载中...</div>
        <div v-else-if="error" class="error">{{ error }}</div>
        <div v-else-if="recipes.length === 0" class="empty-state">
          <p>暂无菜品数据</p>
        </div>
        <table v-else>
          <thead>
            <tr>
              <th>ID</th>
              <th>菜品名称</th>
              <th>菜系</th>
              <th>口味</th>
              <th>制作时间</th>
              <th>难度</th>
              <th>食材</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="recipe in recipes" :key="recipe.id">
              <td>{{ recipe.id }}</td>
              <td class="recipe-name">{{ recipe.name }}</td>
              <td><span class="tag tag-primary">{{ recipe.cuisine }}</span></td>
              <td><span class="tag tag-success">{{ recipe.taste }}</span></td>
              <td>{{ recipe.cookTime }}分钟</td>
              <td><span class="tag tag-warning">{{ recipe.difficulty }}</span></td>
              <td class="ingredients-cell">
                <span
                  v-for="(ing, idx) in getIngredients(recipe)"
                  :key="idx"
                  class="ingredient-badge"
                >
                  {{ ing }}
                </span>
              </td>
              <td class="actions-cell">
                <button @click="editRecipe(recipe)" class="btn-icon btn-edit" title="编辑">
                  ✏️
                </button>
                <button @click="deleteRecipe(recipe.id)" class="btn-icon btn-delete" title="删除">
                  🗑️
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- 添加/编辑模态框 -->
      <div v-if="showAddModal || showEditModal" class="modal-overlay" @click="closeModal">
        <div class="modal-content" @click.stop>
          <div class="modal-header">
            <h2>{{ showAddModal ? '添加菜品' : '编辑菜品' }}</h2>
            <button @click="closeModal" class="btn-close">×</button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="handleSubmit">
              <div class="form-group">
                <label>菜品名称 <span class="required">*</span></label>
                <input
                  v-model="formData.name"
                  type="text"
                  class="input"
                  required
                  placeholder="例如：麻婆豆腐"
                />
              </div>

              <div class="form-row">
                <div class="form-group">
                  <label>菜系 <span class="required">*</span></label>
                  <select v-model="formData.cuisine" class="input" required>
                    <option value="">请选择</option>
                    <option value="川菜">川菜</option>
                    <option value="粤菜">粤菜</option>
                    <option value="鲁菜">鲁菜</option>
                    <option value="家常菜">家常菜</option>
                  </select>
                </div>
                <div class="form-group">
                  <label>口味 <span class="required">*</span></label>
                  <select v-model="formData.taste" class="input" required>
                    <option value="">请选择</option>
                    <option value="麻辣">麻辣</option>
                    <option value="清淡">清淡</option>
                    <option value="酸甜">酸甜</option>
                    <option value="咸鲜">咸鲜</option>
                    <option value="酸辣">酸辣</option>
                  </select>
                </div>
              </div>

              <div class="form-row">
                <div class="form-group">
                  <label>制作时间（分钟）<span class="required">*</span></label>
                  <input
                    v-model.number="formData.cookTime"
                    type="number"
                    class="input"
                    required
                    min="1"
                    placeholder="例如：20"
                  />
                </div>
                <div class="form-group">
                  <label>难度 <span class="required">*</span></label>
                  <select v-model="formData.difficulty" class="input" required>
                    <option value="">请选择</option>
                    <option value="简单">简单</option>
                    <option value="中等">中等</option>
                    <option value="困难">困难</option>
                  </select>
                </div>
              </div>

              <div class="form-group">
                <label>食材（每行一个，或逗号分隔）</label>
                <textarea
                  v-model="ingredientsText"
                  class="input"
                  rows="3"
                  placeholder="例如：豆腐, 牛肉末, 豆瓣酱"
                ></textarea>
              </div>

              <div class="form-row">
                <div class="form-group">
                  <label>热量（kcal）</label>
                  <input
                    v-model.number="formData.nutrition.calorie"
                    type="number"
                    class="input"
                    min="0"
                    placeholder="例如：180"
                  />
                </div>
                <div class="form-group">
                  <label>蛋白质（g）</label>
                  <input
                    v-model.number="formData.nutrition.protein"
                    type="number"
                    class="input"
                    min="0"
                    placeholder="例如：12"
                  />
                </div>
              </div>

              <div class="form-row">
                <div class="form-group">
                  <label>脂肪（g）</label>
                  <input
                    v-model.number="formData.nutrition.fat"
                    type="number"
                    class="input"
                    min="0"
                    placeholder="例如：8"
                  />
                </div>
                <div class="form-group">
                  <label>碳水化合物（g）</label>
                  <input
                    v-model.number="formData.nutrition.carbohydrate"
                    type="number"
                    class="input"
                    min="0"
                    placeholder="例如：15"
                  />
                </div>
              </div>

              <div class="form-actions">
                <button type="button" @click="closeModal" class="btn btn-secondary">取消</button>
                <button type="submit" class="btn btn-primary" :disabled="submitting">
                  {{ submitting ? '提交中...' : '保存' }}
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { getRecipes, createRecipe, updateRecipe, deleteRecipe } from '../services/api'

export default {
  name: 'RecipeManagement',
  data() {
    return {
      recipes: [],
      loading: false,
      error: null,
      filters: {
        search: '',
        cuisine: '',
        taste: '',
        difficulty: '',
        maxCookTime: null
      },
      showAddModal: false,
      showEditModal: false,
      submitting: false,
      formData: {
        name: '',
        cuisine: '',
        taste: '',
        cookTime: null,
        difficulty: '',
        ingredients: [],
        nutrition: {
          calorie: 0,
          protein: 0,
          fat: 0,
          carbohydrate: 0
        }
      },
      ingredientsText: '',
      editingId: null
    }
  },
  mounted() {
    this.loadRecipes()
  },
  methods: {
    async loadRecipes() {
      this.loading = true
      this.error = null
      try {
        const params = {}
        if (this.filters.search) params.search = this.filters.search
        if (this.filters.cuisine) params.cuisine = this.filters.cuisine
        if (this.filters.taste) params.taste = this.filters.taste
        if (this.filters.difficulty) params.difficulty = this.filters.difficulty
        if (this.filters.maxCookTime) params.maxCookTime = this.filters.maxCookTime

        const response = await getRecipes(params)
        if (response.data.success) {
          this.recipes = response.data.data
        } else {
          this.error = response.data.message || '获取菜品列表失败'
        }
      } catch (error) {
        console.error('加载菜品失败:', error)
        this.error = '加载菜品失败，请检查网络连接'
      } finally {
        this.loading = false
      }
    },
    handleFilterChange() {
      // 防抖处理
      clearTimeout(this.filterTimer)
      this.filterTimer = setTimeout(() => {
        this.loadRecipes()
      }, 300)
    },
    resetFilters() {
      this.filters = {
        search: '',
        cuisine: '',
        taste: '',
        difficulty: '',
        maxCookTime: null
      }
      this.loadRecipes()
    },
    getIngredients(recipe) {
      if (Array.isArray(recipe.ingredients)) {
        return recipe.ingredients
      }
      try {
        return JSON.parse(recipe.ingredients || '[]')
      } catch {
        return []
      }
    },
    editRecipe(recipe) {
      this.editingId = recipe.id
      this.formData = {
        name: recipe.name,
        cuisine: recipe.cuisine,
        taste: recipe.taste,
        cookTime: recipe.cookTime,
        difficulty: recipe.difficulty,
        ingredients: this.getIngredients(recipe),
        nutrition: this.getNutrition(recipe)
      }
      this.ingredientsText = this.formData.ingredients.join(', ')
      this.showEditModal = true
    },
    getNutrition(recipe) {
      if (typeof recipe.nutrition === 'object' && recipe.nutrition !== null) {
        return recipe.nutrition
      }
      try {
        return JSON.parse(recipe.nutrition || '{}')
      } catch {
        return { calorie: 0, protein: 0, fat: 0, carbohydrate: 0 }
      }
    },
    async deleteRecipe(id) {
      if (!confirm('确定要删除这道菜品吗？')) {
        return
      }
      try {
        const response = await deleteRecipe(id)
        if (response.data.success) {
          alert('删除成功')
          this.loadRecipes()
        } else {
          alert('删除失败：' + response.data.message)
        }
      } catch (error) {
        console.error('删除失败:', error)
        alert('删除失败，请检查网络连接')
      }
    },
    closeModal() {
      this.showAddModal = false
      this.showEditModal = false
      this.editingId = null
      this.resetForm()
    },
    resetForm() {
      this.formData = {
        name: '',
        cuisine: '',
        taste: '',
        cookTime: null,
        difficulty: '',
        ingredients: [],
        nutrition: {
          calorie: 0,
          protein: 0,
          fat: 0,
          carbohydrate: 0
        }
      }
      this.ingredientsText = ''
    },
    async handleSubmit() {
      this.submitting = true
      try {
        // 解析食材
        const ingredients = this.ingredientsText
          .split(/[,\n]/)
          .map(item => item.trim())
          .filter(item => item)

        const data = {
          ...this.formData,
          ingredients,
          nutrition: { ...this.formData.nutrition }
        }

        let response
        if (this.showEditModal && this.editingId) {
          response = await updateRecipe(this.editingId, data)
        } else {
          response = await createRecipe(data)
        }

        if (response.data.success) {
          alert(this.showEditModal ? '更新成功' : '添加成功')
          this.closeModal()
          this.loadRecipes()
        } else {
          alert((this.showEditModal ? '更新' : '添加') + '失败：' + response.data.message)
        }
      } catch (error) {
        console.error('提交失败:', error)
        alert((this.showEditModal ? '更新' : '添加') + '失败，请检查网络连接')
      } finally {
        this.submitting = false
      }
    }
  }
}
</script>

<style scoped>
.recipe-management {
  min-height: calc(100vh - 200px);
  padding: 20px 0;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.page-header h1 {
  font-size: 32px;
  font-weight: 600;
  color: #8b4513;
  text-shadow:
    0 2px 4px rgba(139, 69, 19, 0.3),
    1px 1px 2px rgba(139, 69, 19, 0.2);
}

.btn-primary {
  background: #667eea;
  color: white;
  display: flex;
  align-items: center;
  gap: 8px;
}

.btn-primary .icon {
  font-size: 20px;
  font-weight: bold;
}

.filter-section {
  margin-bottom: 24px;
}

.filter-row {
  display: grid;
  grid-template-columns: 2fr 1fr 1fr 1fr 1fr auto;
  gap: 16px;
  align-items: end;
}

.filter-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.filter-item label {
  font-size: 14px;
  font-weight: 500;
  color: #555;
}

.recipes-table {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
}

thead {
  background: #f8f9fa;
}

th {
  padding: 12px;
  text-align: left;
  font-weight: 600;
  color: #333;
  border-bottom: 2px solid #e0e0e0;
}

td {
  padding: 12px;
  border-bottom: 1px solid #f0f0f0;
}

.recipe-name {
  font-weight: 500;
  color: #333;
}

.ingredients-cell {
  max-width: 300px;
}

.ingredient-badge {
  display: inline-block;
  background: #e8f5e9;
  color: #2e7d32;
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 12px;
  margin-right: 4px;
  margin-bottom: 4px;
}

.actions-cell {
  white-space: nowrap;
}

.btn-icon {
  background: none;
  border: none;
  font-size: 18px;
  cursor: pointer;
  padding: 4px 8px;
  margin: 0 4px;
  border-radius: 4px;
  transition: background 0.2s;
}

.btn-icon:hover {
  background: #f0f0f0;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #999;
}

/* 模态框样式 */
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
  padding: 20px;
}

.modal-content {
  background: white;
  border-radius: 12px;
  max-width: 600px;
  width: 100%;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid #e0e0e0;
}

.modal-header h2 {
  margin: 0;
  font-size: 24px;
  color: #333;
}

.btn-close {
  background: none;
  border: none;
  font-size: 32px;
  color: #999;
  cursor: pointer;
  padding: 0;
  width: 32px;
  height: 32px;
  line-height: 1;
  transition: color 0.2s;
}

.btn-close:hover {
  color: #333;
}

.modal-body {
  padding: 24px;
}

.form-group {
  margin-bottom: 20px;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
  color: #555;
}

.required {
  color: #e74c3c;
}

textarea.input {
  resize: vertical;
  font-family: inherit;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 24px;
  padding-top: 24px;
  border-top: 1px solid #e0e0e0;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

@media (max-width: 768px) {
  .filter-row {
    grid-template-columns: 1fr;
  }

  .form-row {
    grid-template-columns: 1fr;
  }

  .page-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;
  }

  table {
    font-size: 14px;
  }

  th, td {
    padding: 8px;
  }
}
</style>
