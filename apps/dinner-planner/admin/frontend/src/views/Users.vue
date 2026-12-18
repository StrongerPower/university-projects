<template>
  <div class="users">
    <div class="page-header">
      <h2>用户管理</h2>
      <el-button type="primary" @click="refreshUsers" :loading="loading">
        刷新列表
      </el-button>
    </div>

    <!-- 搜索筛选 -->
    <el-card class="filter-card" shadow="never">
      <el-form :inline="true" :model="filters">
        <el-form-item label="用户名">
          <el-input
            v-model="filters.username"
            placeholder="输入用户名搜索"
            clearable
            style="width: 200px"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="searchUsers">搜索</el-button>
          <el-button @click="resetFilters">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 用户列表 -->
    <el-card>
      <template #header>
        <div class="table-header">
          <span>用户列表 (共 {{ total }} 个用户)</span>
        </div>
      </template>

      <el-table
        :data="users"
        style="width: 100%"
        :loading="loading"
        stripe
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="username" label="用户名" width="120" />
        <el-table-column prop="nickname" label="昵称" width="120" />
        <el-table-column prop="phone" label="手机号" width="130" />
        <el-table-column prop="age" label="年龄" width="80" />
        <el-table-column prop="occupation" label="职业" width="100" />
        <el-table-column label="菜品数" width="80">
          <template #default="scope">
            <el-tag type="success">{{ scope.row.recipe_count }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="菜单数" width="80">
          <template #default="scope">
            <el-tag type="warning">{{ scope.row.meal_count }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="帖子数" width="80">
          <template #default="scope">
            <el-tag type="info">{{ scope.row.post_count }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="createdAt" label="注册时间" width="160">
          <template #default="scope">
            {{ formatDate(scope.row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="180">
          <template #default="scope">
            <el-button
              type="primary"
              size="small"
              @click="editUser(scope.row)"
            >
              编辑
            </el-button>
            <el-button
              type="danger"
              size="small"
              @click="deleteUser(scope.row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>

    <!-- 编辑用户对话框 -->
    <el-dialog
      v-model="editDialogVisible"
      title="编辑用户"
      width="600px"
    >
      <el-form
        ref="editFormRef"
        :model="editForm"
        :rules="editRules"
        label-width="100px"
      >
        <el-form-item label="用户名">
          <el-input v-model="editForm.username" disabled />
        </el-form-item>
        <el-form-item label="昵称" prop="nickname">
          <el-input v-model="editForm.nickname" />
        </el-form-item>
        <el-form-item label="手机号" prop="phone">
          <el-input v-model="editForm.phone" />
        </el-form-item>
        <el-form-item label="年龄" prop="age">
          <el-input-number
            v-model="editForm.age"
            :min="1"
            :max="120"
          />
        </el-form-item>
        <el-form-item label="职业" prop="occupation">
          <el-input v-model="editForm.occupation" />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveUser" :loading="saving">
          保存
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { userAPI } from '../services/api'

export default {
  name: 'Users',
  data() {
    return {
      users: [],
      loading: false,
      saving: false,
      total: 0,
      currentPage: 1,
      pageSize: 20,
      filters: {
        username: ''
      },
      editDialogVisible: false,
      editForm: {
        id: null,
        username: '',
        nickname: '',
        phone: '',
        age: null,
        occupation: ''
      },
      editRules: {
        nickname: [
          { required: true, message: '请输入昵称', trigger: 'blur' }
        ]
      }
    }
  },
  mounted() {
    this.loadUsers()
  },
  methods: {
    async loadUsers() {
      this.loading = true
      try {
        const params = {
          page: this.currentPage,
          per_page: this.pageSize
        }

        const response = await userAPI.getUsers(params)
        if (response.data.success) {
          this.users = response.data.data
          this.total = response.data.total
        }
      } catch (error) {
        this.$message.error('获取用户列表失败')
        console.error('Load users error:', error)
      } finally {
        this.loading = false
      }
    },

    async refreshUsers() {
      await this.loadUsers()
      this.$message.success('用户列表已刷新')
    },

    searchUsers() {
      this.currentPage = 1
      this.loadUsers()
    },

    resetFilters() {
      this.filters = {
        username: ''
      }
      this.currentPage = 1
      this.loadUsers()
    },

    handleSizeChange(val) {
      this.pageSize = val
      this.currentPage = 1
      this.loadUsers()
    },

    handleCurrentChange(val) {
      this.currentPage = val
      this.loadUsers()
    },

    editUser(user) {
      this.editForm = { ...user }
      this.editDialogVisible = true
    },

    async saveUser() {
      try {
        await this.$refs.editFormRef.validate()
      } catch {
        return
      }

      this.saving = true
      try {
        const response = await userAPI.updateUser(this.editForm.id, {
          nickname: this.editForm.nickname,
          phone: this.editForm.phone,
          age: this.editForm.age,
          occupation: this.editForm.occupation
        })

        if (response.data.success) {
          this.$message.success('用户信息已更新')
          this.editDialogVisible = false
          this.loadUsers()
        } else {
          this.$message.error(response.data.message)
        }
      } catch (error) {
        this.$message.error('更新用户信息失败')
        console.error('Save user error:', error)
      } finally {
        this.saving = false
      }
    },

    deleteUser(user) {
      this.$confirm(`确定要删除用户 "${user.username}" 吗？此操作将删除用户的所有数据，包括菜品、菜单历史和社区帖子。`, '警告', {
        confirmButtonText: '确定删除',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(async () => {
        try {
          const response = await userAPI.deleteUser(user.id)
          if (response.data.success) {
            this.$message.success('用户已删除')
            this.loadUsers()
          } else {
            this.$message.error(response.data.message)
          }
        } catch (error) {
          this.$message.error('删除用户失败')
          console.error('Delete user error:', error)
        }
      }).catch(() => {
        // 用户取消删除
      })
    },

    formatDate(dateString) {
      return new Date(dateString).toLocaleString('zh-CN')
    }
  }
}
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.filter-card {
  margin-bottom: 20px;
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.pagination {
  margin-top: 20px;
  text-align: center;
}
</style>
