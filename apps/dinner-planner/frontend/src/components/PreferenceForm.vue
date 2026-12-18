<template>
  <div class="preference-form">
    <h2>设置你的偏好</h2>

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
      </select>
    </div>

    <div class="form-group">
      <label>健康目标</label>
      <select v-model="formData.healthGoal" class="input">
        <option value="">请选择</option>
        <option value="减脂">减脂</option>
        <option value="增肌">增肌</option>
        <option value="均衡">均衡</option>
      </select>
    </div>

    <div class="form-group">
      <label>已有食材（用逗号分隔，如：鸡蛋,西红柿,葱）</label>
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

    <button @click="handleSubmit" class="btn" :disabled="loading">
      {{ loading ? '推荐中...' : '开始推荐' }}
    </button>
  </div>
</template>

<script>
export default {
  name: 'PreferenceForm',
  props: {
    loading: {
      type: Boolean,
      default: false
    }
  },
  data() {
    return {
      formData: {
        tastePreference: '',
        cuisinePreference: '',
        healthGoal: '',
        availableIngredients: '',
        maxCookTime: null
      }
    }
  },
  methods: {
    handleSubmit() {
      // 触发提交事件，将表单数据传递给父组件
      this.$emit('submit', { ...this.formData })
    }
  }
}
</script>

<style scoped>
.preference-form {
  background: linear-gradient(135deg, #ffffff 0%, #fefefe 50%, #fafafa 100%);
  border-radius: 20px;
  padding: 40px;
  max-width: 650px;
  margin: 0 auto;
  box-shadow: 0 12px 40px rgba(139, 69, 19, 0.15), 0 4px 16px rgba(139, 69, 19, 0.1);
  border: 1px solid rgba(218, 165, 32, 0.2);
  backdrop-filter: blur(10px);
}

.preference-form h2 {
  margin-bottom: 24px;
  color: #333;
  text-align: center;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  color: #555;
  font-weight: 500;
}

.btn {
  width: 100%;
  margin-top: 8px;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
</style>
