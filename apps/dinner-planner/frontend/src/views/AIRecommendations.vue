<template>
  <div class="ai-recommendations">
    <div class="container">
      <div class="page-header">
        <h1>🤖 AI 智能推荐</h1>
        <p class="subtitle">基于 Deepseek 大模型的个性化菜品推荐</p>
        <div class="config-notice">
          <p>⚠️ <strong>重要提示：</strong> 使用 AI 推荐功能需要配置 Deepseek API Key</p>
          <p>请按照 <a href="/接入Deepseek模型指南.md" target="_blank">接入指南</a> 配置 API Key</p>
          <p>💡 <strong>注意：</strong> AI 推荐通常需要 30-60 秒处理时间，请耐心等待</p>
        </div>
      </div>

      <!-- 偏好设置表单 -->
      <div class="preference-form card">
        <h2>设置你的偏好</h2>

        <div class="form-grid">
          <div class="form-group">
            <label>口味偏好</label>
            <select v-model="formData.tastePreference" class="input">
              <option value="">请选择</option>
              <option value="清淡">清淡</option>
              <option value="麻辣">麻辣</option>
              <option value="酸甜">酸甜</option>
              <option value="咸鲜">咸鲜</option>
              <option value="酸辣">酸辣</option>
            </select>
          </div>

          <div class="form-group">
            <label>菜系偏好</label>
            <select v-model="formData.cuisinePreference" class="input">
              <option value="">请选择</option>
              <option value="川菜">川菜</option>
              <option value="粤菜">粤菜</option>
              <option value="鲁菜">鲁菜</option>
              <option value="家常菜">家常菜</option>
              <option value="湘菜">湘菜</option>
              <option value="苏菜">苏菜</option>
              <option value="浙菜">浙菜</option>
            </select>
          </div>

          <div class="form-group">
            <label>健康目标</label>
            <select v-model="formData.healthGoal" class="input">
              <option value="">请选择</option>
              <option value="减脂">减脂</option>
              <option value="增肌">增肌</option>
              <option value="均衡">均衡</option>
              <option value="控制血糖">控制血糖</option>
              <option value="降血压">降血压</option>
            </select>
          </div>

          <div class="form-group">
            <label>健身目标</label>
            <select v-model="formData.fitnessGoal" class="input">
              <option value="">请选择</option>
              <option value="减脂塑形">减脂塑形</option>
              <option value="增肌增重">增肌增重</option>
              <option value="提高耐力">提高耐力</option>
              <option value="保持健康">保持健康</option>
            </select>
          </div>

          <div class="form-group">
            <label>饮食习惯</label>
            <div class="checkbox-group">
              <label class="checkbox-label">
                <input type="checkbox" v-model="formData.dietaryHabits" value="素食" />
                <span>素食</span>
              </label>
              <label class="checkbox-label">
                <input type="checkbox" v-model="formData.dietaryHabits" value="无麸质" />
                <span>无麸质</span>
              </label>
              <label class="checkbox-label">
                <input type="checkbox" v-model="formData.dietaryHabits" value="低盐" />
                <span>低盐</span>
              </label>
              <label class="checkbox-label">
                <input type="checkbox" v-model="formData.dietaryHabits" value="低脂" />
                <span>低脂</span>
              </label>
              <label class="checkbox-label">
                <input type="checkbox" v-model="formData.dietaryHabits" value="高蛋白" />
                <span>高蛋白</span>
              </label>
            </div>
          </div>

          <div class="form-group">
            <label>已有食材（用逗号分隔）</label>
            <input
              v-model="formData.availableIngredients"
              type="text"
              class="input"
              placeholder="例如：鸡蛋,西红柿,葱"
            />
          </div>

          <div class="form-group">
            <label>最大制作时间（分钟）</label>
            <input
              v-model.number="formData.maxCookTime"
              type="number"
              class="input"
              placeholder="例如：30"
              min="0"
            />
          </div>
        </div>

        <button @click="handleRecommend" class="btn btn-primary" :disabled="loading">
          <span v-if="loading">
            <span class="loading-spinner"></span>
            {{ loadingStep }}
          </span>
          <span v-else>🚀 开始 AI 推荐</span>
        </button>
      </div>

      <!-- 推荐结果 -->
      <div v-if="recommendations.length > 0" class="recommendations-section">
        <h2 class="section-title">推荐菜品</h2>
        <div class="recipes-grid">
          <div
            v-for="(recipe, index) in recommendations"
            :key="index"
            class="recipe-card card"
          >
            <div class="recipe-header">
              <h3 class="recipe-name">{{ recipe.name }}</h3>
              <div class="recipe-tags">
                <span class="tag tag-primary">{{ recipe.cuisine }}</span>
                <span class="tag tag-success">{{ recipe.taste }}</span>
                <span class="tag tag-warning">{{ recipe.cookTime }}分钟</span>
                <span class="tag tag-info">{{ recipe.difficulty }}</span>
              </div>
            </div>

            <div class="recipe-content">
              <div v-if="recipe.description" class="recipe-description">
                <p>{{ recipe.description }}</p>
              </div>

              <div v-if="recipe.recommendationReason" class="recommendation-reason">
                <strong>💡 推荐理由：</strong>
                <p>{{ recipe.recommendationReason }}</p>
              </div>

              <div class="recipe-info">
                <div class="info-section">
                  <strong>🥘 所需食材：</strong>
                  <div class="ingredients-list">
                    <span
                      v-for="(ing, idx) in recipe.ingredients"
                      :key="idx"
                      class="ingredient-tag"
                    >
                      {{ ing }}
                    </span>
                  </div>
                </div>

                <div class="info-section">
                  <strong>📊 营养信息：</strong>
                  <div class="nutrition-info">
                    <span>🔥 {{ recipe.nutrition.calorie }}kcal</span>
                    <span>🥩 {{ recipe.nutrition.protein }}g 蛋白质</span>
                    <span>🧈 {{ recipe.nutrition.fat }}g 脂肪</span>
                    <span>🍚 {{ recipe.nutrition.carbohydrate }}g 碳水</span>
                  </div>
                </div>
              </div>
            </div>

            <div class="recipe-actions">
              <button
                @click="addToDatabase(recipe, index)"
                class="btn btn-success"
                :disabled="addingIndex === index"
              >
                <span v-if="addingIndex === index">添加中...</span>
                <span v-else>➕ 添加到数据库</span>
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- 空状态 -->
      <div v-if="!loading && recommendations.length === 0 && hasSearched" class="empty-state card">
        <p>暂无推荐结果，请调整筛选条件后重试</p>
      </div>
    </div>
  </div>
</template>

<script>
import { getAIRecommendations, createRecipe } from '../services/api'

export default {
  name: 'AIRecommendations',
  data() {
    return {
      loading: false,
      hasSearched: false,
      addingIndex: null,
      loadingStep: '',
      formData: {
        tastePreference: '',
        cuisinePreference: '',
        healthGoal: '',
        fitnessGoal: '',
        dietaryHabits: [],
        availableIngredients: '',
        maxCookTime: null
      },
      recommendations: []
    }
  },
  methods: {
    async handleRecommend() {
      this.loading = true
      this.loadingStep = '正在准备请求...'
      this.hasSearched = true
      this.recommendations = []

      try {
        this.loadingStep = '正在处理食材数据...'

        // 处理已有食材
        let availableIngredients = this.formData.availableIngredients
        if (availableIngredients && typeof availableIngredients === 'string') {
          availableIngredients = availableIngredients
            .split(',')
            .map(item => item.trim())
            .filter(item => item)
        }

        this.loadingStep = '正在构建请求参数...'

        const requestData = {
          tastePreference: this.formData.tastePreference || '',
          cuisinePreference: this.formData.cuisinePreference || '',
          healthGoal: this.formData.healthGoal || '',
          fitnessGoal: this.formData.fitnessGoal || '',
          dietaryHabits: this.formData.dietaryHabits || [],
          availableIngredients: availableIngredients || '',
          maxCookTime: this.formData.maxCookTime || null
        }

        this.loadingStep = '🤖 AI 正在分析您的偏好...'
        const response = await getAIRecommendations(requestData)

        this.loadingStep = '正在解析 AI 推荐结果...'

        if (response.data.success) {
          this.recommendations = response.data.data || []
          if (this.recommendations.length === 0) {
            alert('AI 未返回推荐结果，请尝试调整筛选条件')
          }
        } else {
          alert('AI 推荐失败：' + (response.data.message || '未知错误'))
        }
      } catch (error) {
        console.error('AI 推荐失败:', error)
        let errorMessage = 'AI 推荐失败，请检查网络连接'

        if (error.response) {
          const errorData = error.response.data
          if (errorData.error) {
            errorMessage = `AI 推荐失败: ${errorData.error}\n\n请检查:\n1. Deepseek API Key 是否已配置\n2. 后端服务是否正常运行\n3. 网络连接是否正常`
          }
        }

        alert(errorMessage)
      } finally {
        this.loading = false
        this.loadingStep = ''
      }
    },
    async addToDatabase(recipe, index) {
      if (!confirm(`确定要将"${recipe.name}"添加到数据库吗？`)) {
        return
      }

      this.addingIndex = index

      try {
        const recipeData = {
          name: recipe.name,
          cuisine: recipe.cuisine,
          taste: recipe.taste,
          ingredients: recipe.ingredients || [],
          cookTime: recipe.cookTime,
          difficulty: recipe.difficulty,
          nutrition: recipe.nutrition || {
            calorie: 0,
            protein: 0,
            fat: 0,
            carbohydrate: 0
          }
        }

        const response = await createRecipe(recipeData)

        if (response.data.success) {
          alert('✅ 添加成功！菜品已保存到数据库')
          // 可选：从推荐列表中移除已添加的菜品
          // this.recommendations.splice(index, 1)
        } else {
          alert('添加失败：' + response.data.message)
        }
      } catch (error) {
        console.error('添加失败:', error)
        if (error.response && error.response.data) {
          const errorData = error.response.data
          if (errorData.message) {
            alert('添加失败：' + errorData.message)
          } else {
            alert('添加失败，请检查网络连接')
          }
        } else {
          alert('添加失败，请检查网络连接')
        }
      } finally {
        this.addingIndex = null
      }
    }
  }
}
</script>

<style scoped>
.ai-recommendations {
  min-height: calc(100vh - 200px);
  padding: 20px 0;
}

.page-header {
  text-align: center;
  margin-bottom: 32px;
}

.page-header h1 {
  font-size: 36px;
  font-weight: 600;
  margin-bottom: 8px;
  color: #8b4513;
  text-shadow:
    0 2px 4px rgba(139, 69, 19, 0.3),
    1px 1px 2px rgba(139, 69, 19, 0.2);
}

.subtitle {
  font-size: 16px;
  color: #a0522d;
  font-weight: 500;
  margin-bottom: 16px;
  text-shadow: 0 1px 2px rgba(139, 69, 19, 0.2);
}

.config-notice {
  background: linear-gradient(135deg, #fff3cd 0%, #ffeaa7 100%);
  border: 1px solid #ffc107;
  border-radius: 8px;
  padding: 16px;
  margin-top: 16px;
}

.config-notice p {
  margin: 0 0 8px 0;
  color: #856404;
  font-size: 14px;
}

.config-notice a {
  color: #0056b3;
  text-decoration: underline;
}

.config-notice a:hover {
  color: #004085;
}

.preference-form {
  margin-bottom: 40px;
}

.preference-form h2 {
  margin-bottom: 24px;
  color: #333;
  text-align: center;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.form-group {
  display: flex;
  flex-direction: column;
}

.form-group label {
  margin-bottom: 8px;
  font-weight: 500;
  color: #555;
}

.checkbox-group {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  font-weight: normal;
}

.checkbox-label input[type="checkbox"] {
  width: 18px;
  height: 18px;
  cursor: pointer;
}

.btn-primary {
  width: 100%;
  padding: 14px;
  font-size: 16px;
}

.recommendations-section {
  margin-top: 40px;
}

.section-title {
  color: white;
  font-size: 28px;
  margin-bottom: 24px;
  text-align: center;
}

.recipes-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
  gap: 24px;
}

.recipe-card {
  display: flex;
  flex-direction: column;
}

.recipe-header {
  margin-bottom: 16px;
  padding-bottom: 16px;
  border-bottom: 2px solid #f0f0f0;
}

.recipe-name {
  font-size: 24px;
  color: #333;
  margin-bottom: 12px;
}

.recipe-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.tag-info {
  background: #e3f2fd;
  color: #1976d2;
}

.recipe-content {
  flex: 1;
  margin-bottom: 16px;
}

.recipe-description {
  margin-bottom: 16px;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 8px;
  color: #555;
  line-height: 1.6;
}

.recommendation-reason {
  margin-bottom: 16px;
  padding: 12px;
  background: #fff3e0;
  border-radius: 8px;
  border-left: 4px solid #ff9800;
}

.recommendation-reason strong {
  display: block;
  margin-bottom: 8px;
  color: #e65100;
}

.recommendation-reason p {
  color: #555;
  line-height: 1.6;
  margin: 0;
}

.recipe-info {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.info-section {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.info-section strong {
  color: #555;
  margin-bottom: 4px;
}

.ingredients-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.ingredient-tag {
  background: #e8f5e9;
  color: #2e7d32;
  padding: 4px 12px;
  border-radius: 16px;
  font-size: 14px;
}

.nutrition-info {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.nutrition-info span {
  color: #666;
  font-size: 14px;
  padding: 4px 8px;
  background: #f5f5f5;
  border-radius: 4px;
}

.recipe-actions {
  padding-top: 16px;
  border-top: 2px solid #f0f0f0;
}

.btn-success {
  width: 100%;
  background: #4caf50;
  color: white;
}

.btn-success:hover {
  background: #45a049;
}

.btn-success:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* 加载动画 */
.loading-spinner {
  display: inline-block;
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-radius: 50%;
  border-top-color: #fff;
  animation: spin 1s ease-in-out infinite;
  margin-right: 8px;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #999;
}

@media (max-width: 768px) {
  .form-grid {
    grid-template-columns: 1fr;
  }

  .recipes-grid {
    grid-template-columns: 1fr;
  }

  .page-header h1 {
    font-size: 28px;
  }
}
</style>
