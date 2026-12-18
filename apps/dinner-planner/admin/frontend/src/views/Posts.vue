<template>
  <div class="posts">
    <div class="page-header">
      <h2>社区帖子管理</h2>
      <div>
        <el-tabs v-model="activeTab" @tab-click="handleTabClick">
          <el-tab-pane label="帖子管理" name="posts">
            <template #label>
              <span>📝 帖子管理</span>
            </template>
          </el-tab-pane>
          <el-tab-pane label="评论管理" name="comments">
            <template #label>
              <span>💬 评论管理</span>
            </template>
          </el-tab-pane>
        </el-tabs>
        <el-button @click="refreshData" :loading="loading" style="margin-left: 20px;">
          刷新列表
        </el-button>
      </div>
    </div>

    <!-- 搜索筛选 -->
    <el-card class="filter-card" shadow="never">
      <el-form :inline="true" :model="filters">
        <el-form-item label="帖子内容">
          <el-input
            v-model="filters.content"
            placeholder="输入帖子内容关键词"
            clearable
            style="width: 200px"
          />
        </el-form-item>
        <el-form-item label="用户名">
          <el-input
            v-model="filters.username"
            placeholder="输入用户名"
            clearable
            style="width: 150px"
          />
        </el-form-item>
        <el-form-item label="日期范围">
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            style="width: 300px"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="searchPosts">搜索</el-button>
          <el-button @click="resetFilters">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 帖子列表 -->
    <el-card v-if="activeTab === 'posts'">
      <template #header>
        <div class="table-header">
          <span>帖子列表 (共 {{ postsTotal }} 个帖子)</span>
        </div>
      </template>

      <el-table
        :data="posts"
        style="width: 100%"
        :loading="loading"
        stripe
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column label="帖子内容" min-width="200">
          <template #default="scope">
            <div class="post-content">
              {{ scope.row.content.length > 50 ? scope.row.content.substring(0, 50) + '...' : scope.row.content }}
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="username" label="发布者" width="120" />
        <el-table-column label="菜品数量" width="100">
          <template #default="scope">
            <el-tag type="success">{{ scope.row.recipe_count }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="互动统计" width="150">
          <template #default="scope">
            <div class="interaction-stats">
              <span>👍 {{ scope.row.like_count }}</span>
              <span>💬 {{ scope.row.comment_count }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="createdAt" label="发布时间" width="160">
          <template #default="scope">
            {{ formatDate(scope.row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="180">
          <template #default="scope">
            <el-button
              type="info"
              size="small"
              @click="viewPostDetail(scope.row)"
            >
              详情
            </el-button>
            <el-button
              type="primary"
              size="small"
              @click="editPost(scope.row)"
            >
              编辑
            </el-button>
            <el-button
              type="danger"
              size="small"
              @click="deletePost(scope.row)"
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
          :total="postsTotal"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handlePostsSizeChange"
          @current-change="handlePostsCurrentChange"
        />
      </div>
    </el-card>

    <!-- 评论列表 -->
    <el-card v-if="activeTab === 'comments'">
      <template #header>
        <div class="table-header">
          <span>评论列表 (共 {{ commentsTotal }} 个评论)</span>
        </div>
      </template>

      <!-- 评论筛选 -->
      <el-form :inline="true" :model="commentFilters" style="margin-bottom: 20px;">
        <el-form-item label="用户名">
          <el-input
            v-model="commentFilters.username"
            placeholder="输入用户名"
            clearable
            style="width: 150px"
          />
        </el-form-item>
        <el-form-item label="评论内容">
          <el-input
            v-model="commentFilters.content"
            placeholder="输入评论内容关键词"
            clearable
            style="width: 200px"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="searchComments">搜索</el-button>
          <el-button @click="resetCommentFilters">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table
        :data="comments"
        style="width: 100%"
        :loading="loading"
        stripe
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column label="评论内容" min-width="200">
          <template #default="scope">
            <div class="comment-content">
              {{ scope.row.content.length > 50 ? scope.row.content.substring(0, 50) + '...' : scope.row.content }}
            </div>
          </template>
        </el-table-column>
        <el-table-column label="所属帖子" min-width="150">
          <template #default="scope">
            <div class="post-content">
              {{ scope.row.post_content.length > 30 ? scope.row.post_content.substring(0, 30) + '...' : scope.row.post_content }}
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="username" label="评论者" width="120" />
        <el-table-column label="点赞数" width="80">
          <template #default="scope">
            <el-tag type="warning">{{ scope.row.like_count }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="createdAt" label="评论时间" width="160">
          <template #default="scope">
            {{ formatDate(scope.row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="150">
          <template #default="scope">
            <el-button
              type="info"
              size="small"
              @click="viewCommentDetail(scope.row)"
            >
              详情
            </el-button>
            <el-button
              type="primary"
              size="small"
              @click="editComment(scope.row)"
            >
              编辑
            </el-button>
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

      <!-- 评论分页 -->
      <div class="pagination">
        <el-pagination
          v-model:current-page="commentCurrentPage"
          v-model:page-size="commentPageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="commentsTotal"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleCommentsSizeChange"
          @current-change="handleCommentsCurrentChange"
        />
      </div>
    </el-card>

    <!-- 帖子详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="帖子详情"
      width="900px"
    >
      <div v-if="currentPost">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="发布者">
            {{ currentPost.username }} ({{ currentPost.nickname }})
          </el-descriptions-item>
          <el-descriptions-item label="发布时间">
            {{ formatDate(currentPost.createdAt) }}
          </el-descriptions-item>
          <el-descriptions-item label="最后更新">
            {{ formatDate(currentPost.updatedAt) }}
          </el-descriptions-item>
          <el-descriptions-item label="点赞数">
            {{ currentPost.like_count }}
          </el-descriptions-item>
          <el-descriptions-item label="评论数">
            {{ currentPost.comment_count }}
          </el-descriptions-item>
        </el-descriptions>

        <el-divider>帖子内容</el-divider>
        <div class="post-full-content">
          {{ currentPost.content }}
        </div>

        <el-divider>关联菜品</el-divider>
        <el-table :data="currentPost.recipes" stripe style="width: 100%">
          <el-table-column prop="recipe_name" label="菜品名称" />
          <el-table-column prop="cuisine" label="菜系" width="100" />
          <el-table-column prop="taste" label="口味" width="100" />
          <el-table-column prop="cookTime" label="烹饪时间(分)" width="120" />
        </el-table>
      </div>
    </el-dialog>

    <!-- 编辑帖子对话框 -->
    <el-dialog
      v-model="editDialogVisible"
      title="编辑帖子"
      width="600px"
    >
      <el-form
        ref="editFormRef"
        :model="editForm"
        :rules="editRules"
        label-width="80px"
      >
        <el-form-item label="帖子内容" prop="content">
          <el-input
            v-model="editForm.content"
            type="textarea"
            :rows="6"
            placeholder="输入帖子内容"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="savePost" :loading="saving">
          保存
        </el-button>
      </template>
    </el-dialog>

    <!-- 评论详情对话框 -->
    <el-dialog
      v-model="commentDetailDialogVisible"
      title="评论详情"
      width="700px"
    >
      <div v-if="currentComment">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="评论者">
            {{ currentComment.username }} ({{ currentComment.nickname }})
          </el-descriptions-item>
          <el-descriptions-item label="评论时间">
            {{ formatDate(currentComment.createdAt) }}
          </el-descriptions-item>
          <el-descriptions-item label="点赞数">
            {{ currentComment.like_count }}
          </el-descriptions-item>
        </el-descriptions>

        <el-divider>所属帖子</el-divider>
        <div class="post-full-content">
          {{ currentComment.post_content }}
        </div>

        <el-divider>评论内容</el-divider>
        <div class="comment-full-content">
          {{ currentComment.content }}
        </div>
      </div>
    </el-dialog>

    <!-- 编辑评论对话框 -->
    <el-dialog
      v-model="editCommentDialogVisible"
      title="编辑评论"
      width="600px"
    >
      <el-form
        ref="editCommentFormRef"
        :model="editCommentForm"
        :rules="editCommentRules"
        label-width="80px"
      >
        <el-form-item label="评论内容" prop="content">
          <el-input
            v-model="editCommentForm.content"
            type="textarea"
            :rows="4"
            placeholder="输入评论内容"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="editCommentDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveComment" :loading="saving">
          保存
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { postAPI, commentAPI } from '../services/api'

export default {
  name: 'Posts',
  data() {
    return {
      activeTab: 'posts',
      posts: [],
      comments: [],
      loading: false,
      saving: false,
      postsTotal: 0,
      commentsTotal: 0,
      currentPage: 1,
      commentCurrentPage: 1,
      pageSize: 20,
      commentPageSize: 20,
      filters: {
        content: '',
        username: ''
      },
      commentFilters: {
        content: '',
        username: ''
      },
      dateRange: [],
      detailDialogVisible: false,
      editDialogVisible: false,
      commentDetailDialogVisible: false,
      editCommentDialogVisible: false,
      currentPost: null,
      currentComment: null,
      editForm: {
        id: null,
        content: ''
      },
      editCommentForm: {
        id: null,
        content: ''
      },
      editRules: {
        content: [
          { required: true, message: '请输入帖子内容', trigger: 'blur' },
          { min: 1, max: 1000, message: '内容长度在 1 到 1000 个字符', trigger: 'blur' }
        ]
      },
      editCommentRules: {
        content: [
          { required: true, message: '请输入评论内容', trigger: 'blur' },
          { min: 1, max: 500, message: '内容长度在 1 到 500 个字符', trigger: 'blur' }
        ]
      }
    }
  },
  mounted() {
    this.loadData()
  },
  methods: {
    handleTabClick() {
      this.loadData()
    },

    async loadData() {
      if (this.activeTab === 'posts') {
        await this.loadPosts()
      } else if (this.activeTab === 'comments') {
        await this.loadComments()
      }
    },

    async refreshData() {
      await this.loadData()
      this.$message.success('数据已刷新')
    },

    async loadPosts() {
      this.loading = true
      try {
        const params = {
          page: this.currentPage,
          per_page: this.pageSize,
          ...this.filters
        }

        if (this.dateRange && this.dateRange.length === 2) {
          params.start_date = this.dateRange[0]
          params.end_date = this.dateRange[1]
        }

        const response = await postAPI.getPosts(params)
        if (response.data.success) {
          this.posts = response.data.data
          this.postsTotal = response.data.total
        }
      } catch (error) {
        this.$message.error('获取帖子列表失败')
        console.error('Load posts error:', error)
      } finally {
        this.loading = false
      }
    },

    async refreshPosts() {
      await this.loadPosts()
      this.$message.success('帖子列表已刷新')
    },

    searchPosts() {
      this.currentPage = 1
      this.loadPosts()
    },

    resetFilters() {
      this.filters = {
        content: '',
        username: ''
      }
      this.dateRange = []
      this.currentPage = 1
      this.loadPosts()
    },

    handlePostsSizeChange(val) {
      this.pageSize = val
      this.currentPage = 1
      this.loadPosts()
    },

    handlePostsCurrentChange(val) {
      this.currentPage = val
      this.loadPosts()
    },

    viewPostDetail(post) {
      this.currentPost = post
      this.detailDialogVisible = true
    },

    editPost(post) {
      this.editForm = {
        id: post.id,
        content: post.content
      }
      this.editDialogVisible = true
    },

    async savePost() {
      try {
        await this.$refs.editFormRef.validate()
      } catch {
        return
      }

      this.saving = true
      try {
        const response = await postAPI.updatePost(this.editForm.id, {
          content: this.editForm.content
        })

        if (response.data.success) {
          this.$message.success('帖子已更新')
          this.editDialogVisible = false
          this.loadPosts()
        } else {
          this.$message.error(response.data.message)
        }
      } catch (error) {
        this.$message.error('更新帖子失败')
        console.error('Save post error:', error)
      } finally {
        this.saving = false
      }
    },

    deletePost(post) {
      this.$confirm(
        `确定要删除帖子 "${post.content.substring(0, 20)}..." 吗？此操作将删除帖子及其所有评论和点赞记录。`,
        '警告',
        {
          confirmButtonText: '确定删除',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(async () => {
        try {
          const response = await postAPI.deletePost(post.id)
          if (response.data.success) {
            this.$message.success('帖子已删除')
            this.loadPosts()
          } else {
            this.$message.error(response.data.message)
          }
        } catch (error) {
          this.$message.error('删除帖子失败')
          console.error('Delete post error:', error)
        }
      }).catch(() => {
        // 用户取消删除
      })
    },

    // 评论管理方法
    async loadComments() {
      this.loading = true
      try {
        const params = {
          page: this.commentCurrentPage,
          per_page: this.commentPageSize,
          ...this.commentFilters
        }

        const response = await commentAPI.getComments(params)
        if (response.data.success) {
          this.comments = response.data.data
          this.commentsTotal = response.data.total
        }
      } catch (error) {
        this.$message.error('获取评论列表失败')
        console.error('Load comments error:', error)
      } finally {
        this.loading = false
      }
    },

    searchComments() {
      this.commentCurrentPage = 1
      this.loadComments()
    },

    resetCommentFilters() {
      this.commentFilters = {
        content: '',
        username: ''
      }
      this.commentCurrentPage = 1
      this.loadComments()
    },

    handleCommentsSizeChange(val) {
      this.commentPageSize = val
      this.commentCurrentPage = 1
      this.loadComments()
    },

    handleCommentsCurrentChange(val) {
      this.commentCurrentPage = val
      this.loadComments()
    },

    viewCommentDetail(comment) {
      this.currentComment = comment
      this.commentDetailDialogVisible = true
    },

    editComment(comment) {
      this.editCommentForm = {
        id: comment.id,
        content: comment.content
      }
      this.editCommentDialogVisible = true
    },

    async saveComment() {
      try {
        await this.$refs.editCommentFormRef.validate()
      } catch {
        return
      }

      this.saving = true
      try {
        const response = await commentAPI.updateComment(this.editCommentForm.id, {
          content: this.editCommentForm.content
        })

        if (response.data.success) {
          this.$message.success('评论已更新')
          this.editCommentDialogVisible = false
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
      this.$confirm(`确定要删除评论 "${comment.content.substring(0, 20)}..." 吗？`, '警告', {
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

.post-content {
  max-width: 300px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.interaction-stats {
  display: flex;
  gap: 15px;
}

.interaction-stats span {
  font-size: 14px;
}

.post-full-content {
  padding: 15px;
  background: #f8f9fa;
  border-radius: 8px;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
}

.comment-content {
  max-width: 250px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.ingredients-display {
  display: flex;
  flex-wrap: wrap;
}

.ingredients-display .el-tag {
  margin: 5px;
}

.pagination {
  margin-top: 20px;
  text-align: center;
}
</style>
