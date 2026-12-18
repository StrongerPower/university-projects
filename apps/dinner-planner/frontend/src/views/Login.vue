<template>
  <div class="login-page">
    <div class="container">
      <div class="login-container">
        <div class="login-header">
          <h1>🍽️ 吃什么</h1>
          <p class="subtitle">智能决策器 - 让选择更简单</p>
        </div>

        <div class="login-form card">
          <div class="tabs">
            <button
              @click="activeTab = 'login'"
              :class="['tab-button', { active: activeTab === 'login' }]"
            >
              登录
            </button>
            <button
              @click="activeTab = 'register'"
              :class="['tab-button', { active: activeTab === 'register' }]"
            >
              注册
            </button>
          </div>

          <!-- 登录表单 -->
          <div v-if="activeTab === 'login'" class="form-container">
            <h2>欢迎回来</h2>
            <form @submit.prevent="handleLogin">
              <div class="form-group">
                <label>用户名</label>
                <input
                  v-model="loginForm.username"
                  type="text"
                  class="input"
                  placeholder="请输入用户名"
                  required
                />
              </div>

              <div class="form-group">
                <label>密码</label>
                <input
                  v-model="loginForm.password"
                  type="password"
                  class="input"
                  placeholder="请输入密码"
                  required
                />
              </div>

              <button type="submit" class="btn btn-primary" :disabled="loading">
                <span v-if="loading">登录中...</span>
                <span v-else>登录</span>
              </button>
            </form>
          </div>

          <!-- 注册表单 -->
          <div v-if="activeTab === 'register'" class="form-container">
            <h2>创建新账户</h2>
            <form @submit.prevent="handleRegister">
              <div class="form-row">
                <div class="form-group">
                  <label>用户名 <span class="required">*</span></label>
                  <input
                    v-model="registerForm.username"
                    type="text"
                    class="input"
                    placeholder="用户名"
                    required
                  />
                </div>
                <div class="form-group">
                  <label>昵称 <span class="required">*</span></label>
                  <input
                    v-model="registerForm.nickname"
                    type="text"
                    class="input"
                    placeholder="昵称"
                    required
                  />
                </div>
              </div>

              <div class="form-row">
                <div class="form-group">
                  <label>密码 <span class="required">*</span></label>
                  <input
                    v-model="registerForm.password"
                    type="password"
                    class="input"
                    placeholder="密码"
                    required
                  />
                </div>
                <div class="form-group">
                  <label>确认密码 <span class="required">*</span></label>
                  <input
                    v-model="registerForm.confirmPassword"
                    type="password"
                    class="input"
                    placeholder="确认密码"
                    required
                  />
                </div>
              </div>

              <div class="form-row">
                <div class="form-group">
                  <label>手机号</label>
                  <input
                    v-model="registerForm.phone"
                    type="tel"
                    class="input"
                    placeholder="手机号"
                  />
                </div>
                <div class="form-group">
                  <label>年龄</label>
                  <input
                    v-model.number="registerForm.age"
                    type="number"
                    class="input"
                    placeholder="年龄"
                    min="1"
                    max="120"
                  />
                </div>
              </div>

              <div class="form-group">
                <label>职业</label>
                <select v-model="registerForm.occupation" class="input">
                  <option value="">请选择</option>
                  <option value="学生">学生</option>
                  <option value="教师">教师</option>
                  <option value="程序员">程序员</option>
                  <option value="设计师">设计师</option>
                  <option value="医生">医生</option>
                  <option value="护士">护士</option>
                  <option value="厨师">厨师</option>
                  <option value="销售">销售</option>
                  <option value="管理人员">管理人员</option>
                  <option value="其他">其他</option>
                </select>
              </div>

              <button type="submit" class="btn btn-primary" :disabled="loading">
                <span v-if="loading">注册中...</span>
                <span v-else>注册</span>
              </button>
            </form>
          </div>
        </div>

        <div v-if="error" class="error-message">
          {{ error }}
        </div>

        <div class="footer-text">
          <p>© 2025 吃什么决策器 - 课程设计项目</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { useRouter } from 'vue-router'

export default {
  name: 'Login',
  setup() {
    const router = useRouter()
    return { router }
  },
  data() {
    return {
      activeTab: 'login',
      loading: false,
      error: null,
      loginForm: {
        username: '',
        password: ''
      },
      registerForm: {
        username: '',
        nickname: '',
        password: '',
        confirmPassword: '',
        phone: '',
        age: null,
        occupation: ''
      }
    }
  },
  methods: {
    async handleLogin() {
      this.loading = true
      this.error = null

      try {
        const response = await fetch('/api/auth/login', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          credentials: 'include',
          body: JSON.stringify(this.loginForm)
        })

        const data = await response.json()

        if (data.success) {
          // 登录成功，跳转到首页
          this.router.push('/')
        } else {
          this.error = data.message || '登录失败'
        }
      } catch (error) {
        console.error('登录失败:', error)
        this.error = '网络连接失败，请检查网络连接'
      } finally {
        this.loading = false
      }
    },

    async handleRegister() {
      // 验证密码确认
      if (this.registerForm.password !== this.registerForm.confirmPassword) {
        this.error = '两次输入的密码不一致'
        return
      }

      this.loading = true
      this.error = null

      try {
        const response = await fetch('/api/auth/register', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          credentials: 'include',
          body: JSON.stringify({
            username: this.registerForm.username,
            password: this.registerForm.password,
            nickname: this.registerForm.nickname,
            phone: this.registerForm.phone,
            age: this.registerForm.age,
            occupation: this.registerForm.occupation
          })
        })

        const data = await response.json()

        if (data.success) {
          // 注册成功，自动登录
          alert('注册成功！')
          this.activeTab = 'login'
          this.loginForm.username = this.registerForm.username
          this.loginForm.password = this.registerForm.password
          // 清空注册表单
          this.registerForm = {
            username: '',
            nickname: '',
            password: '',
            confirmPassword: '',
            phone: '',
            age: null,
            occupation: ''
          }
        } else {
          this.error = data.message || '注册失败'
        }
      } catch (error) {
        console.error('注册失败:', error)
        this.error = '网络连接失败，请检查网络连接'
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #fff8f0 0%, #fff0e6 30%, #ffe4cc 70%, #ffd4b3 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.login-container {
  max-width: 500px;
  width: 100%;
}

.login-header {
  text-align: center;
  margin-bottom: 50px;
  position: relative;
  padding: 30px 0;
}

.login-header h1 {
  font-size: 64px;
  font-weight: 900;
  margin-bottom: 20px;
  background: linear-gradient(45deg, #ffffff 0%, #fff8dc 30%, #ffe4b5 50%, #ffd700 70%, #daa520 90%, #b8860b 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  text-shadow:
    0 0 15px rgba(255, 215, 0, 0.7),
    0 0 30px rgba(218, 165, 32, 0.5),
    0 0 45px rgba(184, 134, 11, 0.3),
    1px 1px 3px rgba(139, 69, 19, 1);
  letter-spacing: 3px;
  position: relative;
  animation: titleShine 4s ease-in-out infinite;
  filter: drop-shadow(0 0 8px rgba(218, 165, 32, 0.4));
}

.login-header h1::before {
  content: '🍽️';
  position: absolute;
  top: -15px;
  left: -60px;
  font-size: 48px;
  filter: drop-shadow(0 0 8px rgba(218, 165, 32, 0.4));
}

.login-header h1::after {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 110%;
  height: 110%;
  background: linear-gradient(45deg,
    transparent 0%,
    rgba(218, 165, 32, 0.05) 30%,
    rgba(255, 215, 0, 0.03) 50%,
    rgba(218, 165, 32, 0.05) 70%,
    transparent 100%);
  border-radius: 50%;
  z-index: -1;
  opacity: 0.6;
}

.subtitle {
  font-size: 20px;
  font-weight: 600;
  color: rgba(255, 248, 220, 0.98);
  letter-spacing: 2px;
  text-shadow:
    0 0 8px rgba(139, 69, 19, 0.6),
    1px 1px 2px rgba(139, 69, 19, 0.8);
  position: relative;
}

.subtitle::after {
  content: '';
  position: absolute;
  bottom: -15px;
  left: 50%;
  transform: translateX(-50%);
  width: 200px;
  height: 3px;
  background: linear-gradient(90deg,
    transparent 0%,
    #daa520 20%,
    #ffd700 50%,
    #daa520 80%,
    transparent 100%);
  border-radius: 2px;
  box-shadow: 0 0 10px rgba(218, 165, 32, 0.5);
}

@keyframes titleShine {
  0%, 100% {
    filter: brightness(1.05);
  }
  50% {
    filter: brightness(1.08);
  }
}


.login-form {
  margin-bottom: 20px;
}

.tabs {
  display: flex;
  margin-bottom: 24px;
  border-bottom: 2px solid #e0e0e0;
}

.tab-button {
  flex: 1;
  padding: 12px;
  border: none;
  background: none;
  font-size: 16px;
  font-weight: 500;
  cursor: pointer;
  border-bottom: 2px solid transparent;
  transition: all 0.3s ease;
  color: #666;
}

.tab-button.active {
  color: #ff6b35;
  border-bottom-color: #ff6b35;
}

.tab-button:hover {
  color: #ff6b35;
}

.form-container h2 {
  text-align: center;
  margin-bottom: 24px;
  color: #333;
  font-size: 24px;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.form-group {
  margin-bottom: 16px;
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

.btn {
  width: 100%;
  padding: 14px;
  margin-top: 8px;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.error-message {
  background: #ffebee;
  color: #c62828;
  padding: 12px;
  border-radius: 8px;
  margin-bottom: 20px;
  text-align: center;
  font-weight: 500;
}

.footer-text {
  text-align: center;
  color: white;
  opacity: 0.7;
  font-size: 14px;
}

@media (max-width: 768px) {
  .form-row {
    grid-template-columns: 1fr;
  }

  .login-header {
    margin-bottom: 35px;
    padding: 20px 0;
  }

  .login-header h1 {
    font-size: 48px;
  }

  .login-header h1::before {
    left: -45px;
    font-size: 36px;
  }

  .subtitle {
    font-size: 18px;
    letter-spacing: 1px;
  }

  .subtitle::before,
  .subtitle::after {
    display: none;
  }

  .subtitle::after {
    width: 150px;
  }
}
</style>
