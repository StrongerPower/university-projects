<template>
  <div class="profile-page">
    <div class="container">
      <div class="page-header">
        <h1>👤 我的</h1>
        <p class="subtitle">个人资料和账户管理</p>
      </div>

      <div class="profile-content">
        <!-- 用户信息卡片 -->
        <div class="profile-card card">
          <div class="card-header">
            <h2>基本信息</h2>
            <button @click="showEditModal = true" class="btn btn-secondary">
              ✏️ 编辑
            </button>
          </div>

          <div class="profile-info">
            <div class="info-row">
              <span class="label">用户名：</span>
              <span class="value">{{ userInfo.username }}</span>
            </div>
            <div class="info-row">
              <span class="label">昵称：</span>
              <span class="value">{{ userInfo.nickname }}</span>
            </div>
            <div class="info-row">
              <span class="label">手机号：</span>
              <span class="value">{{ userInfo.phone || '未填写' }}</span>
            </div>
            <div class="info-row">
              <span class="label">年龄：</span>
              <span class="value">{{ userInfo.age ? `${userInfo.age}岁` : '未填写' }}</span>
            </div>
            <div class="info-row">
              <span class="label">职业：</span>
              <span class="value">{{ userInfo.occupation || '未填写' }}</span>
            </div>
            <div class="info-row">
              <span class="label">注册时间：</span>
              <span class="value">{{ formatDate(userInfo.createdAt) }}</span>
            </div>
          </div>
        </div>

        <!-- 账户操作 -->
        <div class="actions-card card">
          <h2>账户操作</h2>

          <div class="action-buttons">
            <button @click="handleLogout" class="btn btn-warning">
              🚪 退出登录
            </button>

            <button @click="showDeleteModal = true" class="btn btn-danger">
              🗑️ 删除账户
            </button>
          </div>

          <div class="warning-text">
            <p>⚠️ <strong>注意：</strong> 删除账户将永久删除您的所有数据，包括菜品信息、偏好设置和历史记录，此操作不可恢复！</p>
          </div>
        </div>
      </div>

      <!-- 编辑资料模态框 -->
      <div v-if="showEditModal" class="modal-overlay" @click="closeModal">
        <div class="modal-content" @click.stop>
          <div class="modal-header">
            <h2>编辑资料</h2>
            <button @click="closeModal" class="btn-close">×</button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="handleUpdateProfile">
              <div class="form-group">
                <label>昵称 <span class="required">*</span></label>
                <input
                  v-model="editForm.nickname"
                  type="text"
                  class="input"
                  required
                />
              </div>

              <div class="form-group">
                <label>新密码（留空则不修改）</label>
                <input
                  v-model="editForm.password"
                  type="password"
                  class="input"
                  placeholder="输入新密码"
                />
              </div>

              <div class="form-row">
                <div class="form-group">
                  <label>手机号</label>
                  <input
                    v-model="editForm.phone"
                    type="tel"
                    class="input"
                  />
                </div>
                <div class="form-group">
                  <label>年龄</label>
                  <input
                    v-model.number="editForm.age"
                    type="number"
                    class="input"
                    min="1"
                    max="120"
                  />
                </div>
              </div>

              <div class="form-group">
                <label>职业</label>
                <select v-model="editForm.occupation" class="input">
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

              <div class="form-actions">
                <button type="button" @click="closeModal" class="btn btn-secondary">取消</button>
                <button type="submit" class="btn btn-primary" :disabled="updating">
                  {{ updating ? '保存中...' : '保存' }}
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>

      <!-- 删除账户确认模态框 -->
      <div v-if="showDeleteModal" class="modal-overlay" @click="closeModal">
        <div class="modal-content" @click.stop>
          <div class="modal-header">
            <h2>确认删除账户</h2>
            <button @click="closeModal" class="btn-close">×</button>
          </div>
          <div class="modal-body">
            <div class="delete-warning">
              <div class="warning-icon">⚠️</div>
              <h3>此操作不可恢复！</h3>
              <p>删除账户将永久删除以下数据：</p>
              <ul>
                <li>您的账户信息</li>
                <li>所有菜品数据</li>
                <li>偏好设置</li>
                <li>历史记录</li>
              </ul>
              <p>请确认您真的要删除账户。</p>
            </div>

            <div class="delete-confirm">
              <label>
                <input
                  v-model="deleteConfirmed"
                  type="checkbox"
                />
                我已阅读并理解删除账户的后果
              </label>
            </div>

            <div class="form-actions">
              <button type="button" @click="closeModal" class="btn btn-secondary">取消</button>
              <button
                @click="handleDeleteAccount"
                class="btn btn-danger"
                :disabled="!deleteConfirmed || deleting"
              >
                {{ deleting ? '删除中...' : '确认删除' }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { useRouter } from 'vue-router'

export default {
  name: 'Profile',
  setup() {
    const router = useRouter()
    return { router }
  },
  data() {
    return {
      userInfo: {},
      loading: false,
      showEditModal: false,
      showDeleteModal: false,
      updating: false,
      deleting: false,
      deleteConfirmed: false,
      editForm: {
        nickname: '',
        password: '',
        phone: '',
        age: null,
        occupation: ''
      }
    }
  },
  mounted() {
    this.loadUserInfo()
  },
  methods: {
    async loadUserInfo() {
      try {
        const response = await fetch('/api/auth/current', {
          credentials: 'include'
        })

        const data = await response.json()

        if (data.success && data.data) {
          this.userInfo = data.data
        } else {
          // 未登录，跳转到登录页
          this.router.push('/login')
        }
      } catch (error) {
        console.error('获取用户信息失败:', error)
        this.router.push('/login')
      }
    },

    showEditForm() {
      this.editForm = {
        nickname: this.userInfo.nickname || '',
        password: '',
        phone: this.userInfo.phone || '',
        age: this.userInfo.age,
        occupation: this.userInfo.occupation || ''
      }
      this.showEditModal = true
    },

    async handleUpdateProfile() {
      this.updating = true

      try {
        const updateData = {
          nickname: this.editForm.nickname,
          password: this.editForm.password || undefined,
          phone: this.editForm.phone,
          age: this.editForm.age,
          occupation: this.editForm.occupation
        }

        // 如果密码为空，不发送密码字段
        if (!updateData.password) {
          delete updateData.password
        }

        const response = await fetch('/api/auth/update', {
          method: 'PUT',
          headers: {
            'Content-Type': 'application/json'
          },
          credentials: 'include',
          body: JSON.stringify(updateData)
        })

        const data = await response.json()

        if (data.success) {
          alert('资料更新成功！')
          this.closeModal()
          this.loadUserInfo() // 重新加载用户信息
        } else {
          alert('更新失败：' + data.message)
        }
      } catch (error) {
        console.error('更新失败:', error)
        alert('更新失败，请检查网络连接')
      } finally {
        this.updating = false
      }
    },

    async handleLogout() {
      if (!confirm('确定要退出登录吗？')) {
        return
      }

      try {
        const response = await fetch('/api/auth/logout', {
          method: 'POST',
          credentials: 'include'
        })

        const data = await response.json()

        if (data.success) {
          this.router.push('/login')
        } else {
          alert('退出登录失败：' + data.message)
        }
      } catch (error) {
        console.error('退出登录失败:', error)
        // 即使API调用失败，也跳转到登录页
        this.router.push('/login')
      }
    },

    async handleDeleteAccount() {
      if (!this.deleteConfirmed) {
        alert('请先确认您已理解删除账户的后果')
        return
      }

      if (!confirm('最后确认：您真的要永久删除账户吗？此操作不可恢复！')) {
        return
      }

      this.deleting = true

      try {
        const response = await fetch('/api/auth/delete', {
          method: 'DELETE',
          credentials: 'include'
        })

        const data = await response.json()

        if (data.success) {
          alert('账户删除成功！')
          this.router.push('/login')
        } else {
          alert('删除失败：' + data.message)
        }
      } catch (error) {
        console.error('删除失败:', error)
        alert('删除失败，请检查网络连接')
      } finally {
        this.deleting = false
      }
    },

    closeModal() {
      this.showEditModal = false
      this.showDeleteModal = false
      this.deleteConfirmed = false
    },

    formatDate(dateString) {
      if (!dateString) return '未知'
      const date = new Date(dateString)
      return date.toLocaleString('zh-CN')
    }
  }
}
</script>

<style scoped>
.profile-page {
  min-height: calc(100vh - 200px);
  padding: 20px 0;
}

.page-header {
  text-align: center;
  margin-bottom: 32px;
}

.page-header h1 {
  font-size: 32px;
  font-weight: 600;
  margin-bottom: 8px;
  color: #8b4513;
  text-shadow:
    0 2px 4px rgba(139, 69, 19, 0.3),
    1px 1px 2px rgba(139, 69, 19, 0.2);
}

.subtitle {
  font-size: 16px;
  opacity: 0.9;
}

.profile-content {
  max-width: 800px;
  margin: 0 auto;
}

.profile-card, .actions-card {
  margin-bottom: 24px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 2px solid #f0f0f0;
}

.card-header h2 {
  margin: 0;
  font-size: 20px;
  color: #333;
}

.profile-info {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.info-row {
  display: flex;
  align-items: center;
  padding: 8px 0;
}

.label {
  font-weight: 500;
  color: #666;
  min-width: 100px;
}

.value {
  color: #333;
  flex: 1;
}

.actions-card h2 {
  margin-bottom: 20px;
  color: #333;
}

.action-buttons {
  display: flex;
  gap: 16px;
  margin-bottom: 20px;
}

.btn-warning {
  background: #ffc107;
  color: #212529;
}

.btn-warning:hover {
  background: #e0a800;
}

.btn-danger {
  background: #dc3545;
  color: white;
}

.btn-danger:hover {
  background: #c82333;
}

.warning-text {
  background: #fff3cd;
  border: 1px solid #ffeaa7;
  border-radius: 8px;
  padding: 16px;
}

.warning-text p {
  margin: 0;
  color: #856404;
  font-weight: 500;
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
  max-width: 500px;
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

.delete-warning {
  text-align: center;
  margin-bottom: 24px;
}

.warning-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.delete-warning h3 {
  color: #dc3545;
  margin-bottom: 16px;
}

.delete-warning p {
  color: #666;
  margin-bottom: 12px;
}

.delete-warning ul {
  text-align: left;
  display: inline-block;
  margin-bottom: 16px;
}

.delete-warning li {
  color: #666;
  margin-bottom: 4px;
}

.delete-confirm {
  background: #f8f9fa;
  padding: 16px;
  border-radius: 8px;
  margin-bottom: 24px;
}

.delete-confirm label {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  font-weight: 500;
  color: #495057;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

@media (max-width: 768px) {
  .card-header {
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
  }

  .action-buttons {
    flex-direction: column;
  }

  .info-row {
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }

  .label {
    min-width: auto;
  }
}
</style>
