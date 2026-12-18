<template>
  <div class="comments">
    <div class="page-header">
      <h2>评论管理</h2>
      <el-button type="primary" @click="refreshComments" :loading="loading">
        刷新列表
      </el-button>
    </div>

    <!-- 搜索筛选 -->
    <el-card class="filter-card" shadow="never">
      <el-form :inline="true" :model="filters">
        <el-form-item label="评论内容">
          <el-input
            v-model="filters.content"
            placeholder="输入评论内容搜索"
            clearable
            style="width: 200px"
          />
        </el-form-item>
        <el-form-item label="用户">
          <el-select
            v-model="filters.user_id"
            placeholder="选择用户"
            clearable
            filterable
            style="width: 200px"
          >
            <el-option
              v-for="user in allUsers"
              :key="user.id"
              :label="`${user.username} (${user.nickname})`"
              :value="user.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="searchComments">搜索</el-button>
          <el-button @click="resetFilters">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 评论列表 -->
    <el-card>
      <template #header>
        <div class="table-header">
          <span>评论列表 (共 {{ total }} 条评论)</span>
        </div>
      </template>

      <el-table
        :data="comments"
        style="width: 100%"
        :loading="loading"
        stripe
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column label="评论者" width="150">
          <template #default="scope">
            <span>{{ scope.row.username }}<br><small style="color: #666;">({{ scope.row.nickname }})</small></span>
          </template>
        </el-table-column>
        <el-table-column label="评论内容" width="300">
          <template #default="scope">
            <div class="comment-content">
              {{ scope.row.content }}
            </div>
          </template>
        </el-table-column>
        <el-table-column label="所属帖子" width="300">
          <template #default="scope">
            <div class="post-content">
              {{ scope.row.post_content ? scope.row.post_content.substring(0, 50) + (scope.row.post_content.length > 50 ? '...' : '') : '帖子已删除' }}
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="like_count" label="点赞数" width="100" />
        <el-table-column prop="createdAt" label="评论时间" width="160">
          <template #default="scope">
            {{ formatDate(scope.row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="120">
          <template #default="scope">
            <el-button
              type="danger"
              size="small"
              @click="deleteComment(scope.row)"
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

    <!-- 编辑评论对话框 -->
    <el-dialog
      v-model="editDialogVisible"
      title="编辑评论"
      width="600px"
    >
      <el-form
        ref="editFormRef"
        :model="editForm"
        :rules="editRules"
        label-width="100px"
      >
        <el-form-item label="评论内容" prop="content">
          <el-input
            v-model="editForm.content"
            type="textarea"
            :rows="4"
            placeholder="请输入评论内容"
          />
        </el-form-item>
        <el-form-item label="评论者">
          <el-input v-model="editForm.username" disabled />
        </el-form-item>
        <el-form-item label="评论时间">
          <el-input :value="formatDate(editForm.createdAt)" disabled />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveComment" :loading="saving">
          保存
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { commentAPI, userAPI } from '../services/api'

export default {
  name: 'Comments',
  data() {
    return {
      comments: [],
      allUsers: [],
      loading: false,
      saving: false,
      total: 0,
      currentPage: 1,
      pageSize: 20,
      filters: {
        content: '',
        user_id: null
      },
      editDialogVisible: false,
      editForm: {
        id: null,
        content: '',
        username: '',
        createdAt: ''
      },
      editRules: {
        content: [
          { required: true, message: '请输入评论内容', trigger: 'blur' },
          { min: 1, max: 500, message: '评论内容长度在 1 到 500 个字符', trigger: 'blur' }
        ]
      }
    }
  },
  mounted() {
    this.loadComments()
    this.loadAllUsers()
  },
  methods: {
    async loadComments() {
      this.loading = true
      try {
        const params = {
          page: this.currentPage,
          per_page: this.pageSize,
          ...this.filters
        }

        // 将user_id重命名为user_id以匹配后端API
        if (params.user_id) {
          params.user_id = params.user_id
        }

        const response = await commentAPI.getComments(params)
        if (response.data.success) {
          this.comments = response.data.data
          this.total = response.data.total
        }
      } catch (error) {
        this.$message.error('获取评论列表失败')
        console.error('Load comments error:', error)
      } finally {
        this.loading = false
      }
    },

    async loadAllUsers() {
      try {
        const response = await userAPI.getUsers({ per_page: 10000 })
        if (response.data.success) {
          this.allUsers = response.data.data
        }
      } catch (error) {
        console.error('Load users error:', error)
      }
    },

    async refreshComments() {
      await this.loadComments()
      this.$message.success('评论列表已刷新')
    },

    searchComments() {
      this.currentPage = 1
      this.loadComments()
    },

    resetFilters() {
      this.filters = {
        content: '',
        user_id: null
      }
      this.currentPage = 1
      this.loadComments()
    },

    handleSizeChange(val) {
      this.pageSize = val
      this.currentPage = 1
      this.loadComments()
    },

    handleCurrentChange(val) {
      this.currentPage = val
      this.loadComments()
    },

    editComment(comment) {
      this.editForm = { ...comment }
      this.editDialogVisible = true
    },

    async saveComment() {
      try {
        await this.$refs.editFormRef.validate()
      } catch {
        return
      }

      this.saving = true
      try {
        const response = await commentAPI.updateComment(this.editForm.id, {
          content: this.editForm.content
        })

        if (response.data.success) {
          this.$message.success('评论已更新')
          this.editDialogVisible = false
          this.loadComments()
        } else {
          this.$message.error(response.data.message)
        }
      } catch (error) {
        this.$message.error('更新评论失败')
        console.error('Save comment error:', error)
      } finally {
        this.saving = false
      }
    },

    deleteComment(comment) {
      this.$confirm(`确定要删除这条评论吗？评论内容："${comment.content.substring(0, 50)}${comment.content.length > 50 ? '...' : ''}"`, '警告', {
        confirmButtonText: '确定删除',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(async () => {
        try {
          const response = await commentAPI.deleteComment(comment.id)
          if (response.data.success) {
            this.$message.success('评论已删除')
            this.loadComments()
          } else {
            this.$message.error(response.data.message)
          }
        } catch (error) {
            this.$message.error('删除评论失败')
            console.error('Delete comment error:', error)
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

.comment-content {
  max-width: 300px;
  word-break: break-word;
  line-height: 1.4;
}

.post-content {
  max-width: 300px;
  word-break: break-word;
  line-height: 1.4;
  color: #666;
}

.pagination {
  margin-top: 20px;
  text-align: center;
}
</style>
