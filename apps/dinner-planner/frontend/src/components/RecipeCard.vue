<template>
  <div class="recipe-card card">
    <div class="recipe-header">
      <h3 class="recipe-name">{{ recipe.name }}</h3>
      <div class="recipe-tags">
        <span class="tag tag-primary">{{ recipe.cuisine }}</span>
        <span class="tag tag-success">{{ recipe.taste }}</span>
        <span class="tag tag-warning">{{ recipe.cookTime }}分钟</span>
        <span class="tag tag-primary">{{ recipe.difficulty }}</span>
      </div>
    </div>

    <div class="recipe-info">
      <div class="info-item">
        <strong>推荐理由：</strong>
        <p class="recommendation-reason">{{ recipe.recommendationReason || '暂无推荐理由' }}</p>
      </div>

      <div class="info-item">
        <strong>所需食材：</strong>
        <div class="ingredients-list">
          <span
            v-for="(ingredient, index) in ingredientsList"
            :key="index"
            class="ingredient-tag"
          >
            {{ ingredient }}
          </span>
        </div>
      </div>

      <div class="info-item">
        <strong>营养信息：</strong>
        <div class="nutrition-info">
          <span>热量: {{ nutrition.calorie }}kcal</span>
          <span>蛋白质: {{ nutrition.protein }}g</span>
          <span>脂肪: {{ nutrition.fat }}g</span>
          <span>碳水: {{ nutrition.carbohydrate }}g</span>
        </div>
      </div>
    </div>

    <div class="recipe-actions">
      <button @click="handleChoose" class="btn">选择这道菜</button>
    </div>
  </div>
</template>

<script>
export default {
  name: 'RecipeCard',
  props: {
    recipe: {
      type: Object,
      required: true
    },
    userId: {
      type: Number,
      default: null
    }
  },
  computed: {
    ingredientsList() {
      if (Array.isArray(this.recipe.ingredients)) {
        return this.recipe.ingredients
      }
      try {
        return JSON.parse(this.recipe.ingredients || '[]')
      } catch {
        return []
      }
    },
    nutrition() {
      if (typeof this.recipe.nutrition === 'object') {
        return this.recipe.nutrition
      }
      try {
        return JSON.parse(this.recipe.nutrition || '{}')
      } catch {
        return { calorie: 0, protein: 0, fat: 0, carbohydrate: 0 }
      }
    }
  },
  methods: {
    handleChoose() {
      // 触发选择事件
      this.$emit('choose', this.recipe)
    }
  }
}
</script>

<style scoped>
.recipe-card {
  margin-bottom: 24px;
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
}

.recipe-info {
  margin-bottom: 20px;
}

.info-item {
  margin-bottom: 16px;
}

.info-item strong {
  display: block;
  margin-bottom: 8px;
  color: #555;
}

.recommendation-reason {
  color: #ff6b35;
  line-height: 1.6;
  background: #fff5f0;
  padding: 12px;
  border-radius: 8px;
  margin-top: 8px;
}

.ingredients-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 8px;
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
  gap: 16px;
  margin-top: 8px;
}

.nutrition-info span {
  color: #666;
  font-size: 14px;
}

.recipe-actions {
  text-align: center;
  padding-top: 16px;
  border-top: 2px solid #f0f0f0;
}

.recipe-actions .btn {
  width: 100%;
}
</style>
