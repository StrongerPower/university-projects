<template>
  <div class="login-container">
    <el-card class="login-card" shadow="hover">
      <template #header>
        <div class="login-header">
          <h2>🍽️ 后台管理系统</h2>
          <p>吃什么决策器 - 管理员登录</p>
        </div>
      </template>

      <el-form
        ref="loginFormRef"
        :model="form"
        :rules="rules"
        label-width="80px"
        @submit.prevent="handleLogin"
      >
        <el-form-item label="用户名" prop="username">
          <el-input
            v-model="form.username"
            placeholder="请输入管理员用户名"
            :prefix-icon="User"
          />
        </el-form-item>

        <el-form-item label="密码" prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="请输入管理员密码"
            :prefix-icon="Lock"
            show-password
          />
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            :loading="loading"
            @click="handleLogin"
            style="width: 100%"
          >
            登录
          </el-button>
        </el-form-item>
      </el-form>

      <div class="login-info">
        <el-alert
          title="请使用本机配置的管理员口令"
          type="info"
          :closable="false"
          show-icon
        />
      </div>
    </el-card>
  </div>
</template>

<script>
import { User, Lock } from '@element-plus/icons-vue'
import { authAPI } from '../services/api'

export default {
  name: 'Login',
  components: {
    User,
    Lock
  },
  data() {
    return {
      form: {
        username: '',
        password: ''
      },
      rules: {
        username: [
          { required: true, message: '请输入用户名', trigger: 'blur' }
        ],
        password: [
          { required: true, message: '请输入密码', trigger: 'blur' }
        ]
      },
      loading: false
    }
  },
  methods: {
    async handleLogin() {
      try {
        await this.$refs.loginFormRef.validate()
      } catch {
        return
      }

      this.loading = true

      try {
        const response = await authAPI.login(this.form)
        if (response.data.success) {
          // 设置登录状态
          localStorage.setItem('admin_logged_in', 'true')
          localStorage.setItem('admin_token', response.data.token || 'admin_logged_in')

          this.$message.success(response.data.message || '登录成功')

          // 延迟跳转，确保状态设置完成
          setTimeout(() => {
            this.$router.push('/dashboard')
          }, 500)
        } else {
          this.$message.error(response.data.message || '登录失败')
        }
      } catch (error) {
        console.error('Login error:', error)
        if (error.response && error.response.status === 404) {
          this.$message.error('登录服务不可用，请检查后端服务是否启动')
        } else if (error.code === 'NETWORK_ERROR' || error.message.includes('Network Error')) {
          this.$message.error('网络连接失败，请检查后端服务 (http://localhost:8080) 是否启动')
        } else {
          this.$message.error('登录失败，请稍后重试')
        }
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.login-card {
  width: 100%;
  max-width: 400px;
}

.login-header {
  text-align: center;
}

.login-header h2 {
  margin: 0 0 10px 0;
  color: #409eff;
}

.login-header p {
  margin: 0;
  color: #666;
  font-size: 14px;
}

.login-info {
  margin-top: 20px;
}
</style>
