<template>
  <div class="home">
    <div class="container">
      <PreferenceForm
        :loading="loading"
        @submit="handleRecommend"
      />
    </div>
  </div>
</template>

<script>
import PreferenceForm from '../components/PreferenceForm.vue'
import { getRecommendations, saveUserPreference, getCurrentUser } from '../services/api'
import { useRouter } from 'vue-router'

export default {
  name: 'Home',
  components: {
    PreferenceForm
  },
  setup() {
    const router = useRouter()
    return { router }
  },
  data() {
    return {
      loading: false,
      userId: null
    }
  },
  async mounted() {
    // 获取当前用户信息
    const response = await getCurrentUser()
    if (response.data.success) {
      this.userId = response.data.data.id
    } else {
      this.router.push('/login')
    }
  },
  methods: {
    async handleRecommend(formData) {
      this.loading = true

      try {
        // 保存用户偏好（如果有设置）
        if (formData.tastePreference || formData.cuisinePreference || formData.healthGoal) {
          try {
            await saveUserPreference({
              tastePreference: formData.tastePreference || null,
              cuisinePreference: formData.cuisinePreference || null,
              healthGoal: formData.healthGoal || null,
              fitnessGoal: formData.fitnessGoal || null,
              dietaryHabits: formData.dietaryHabits || [],
              avoidIngredients: []
            })
          } catch (error) {
            console.error('保存用户偏好失败:', error)
            // 继续执行，不阻止推荐流程
          }
        }

        // 准备查询参数
        const params = {
          userId: this.userId
        }

        if (formData.maxCookTime) {
          params.maxCookTime = formData.maxCookTime
        }

        if (formData.availableIngredients) {
          params.availableIngredients = formData.availableIngredients
        }

        // 获取推荐
        const response = await getRecommendations(params)

        if (response.data.success) {
          // 保存表单数据到 sessionStorage，用于"换一批"功能
          sessionStorage.setItem('recommendationFormData', JSON.stringify(formData))

          // 跳转到推荐结果页，传递推荐数据
          this.router.push({
            name: 'Recommendations',
            state: {
              recommendations: response.data.data,
              formData: formData
            }
          })
        } else {
          alert('获取推荐失败：' + response.data.message)
        }
      } catch (error) {
        console.error('推荐失败:', error)
        let errorMessage = '推荐失败，请检查网络连接或稍后重试'
        if (error.response && error.response.data) {
          const errorData = error.response.data
          if (errorData.error) {
            errorMessage = `推荐失败: ${errorData.error}\n\n请检查:\n1. 数据库服务是否已启动\n2. backend/.env 文件中的数据库配置是否正确\n3. 数据库是否已初始化（执行 database/schema.sql）`
          } else if (errorData.message) {
            errorMessage = `推荐失败: ${errorData.message}`
          }
        }
        alert(errorMessage)
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.home {
  min-height: calc(100vh - 200px);
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>
