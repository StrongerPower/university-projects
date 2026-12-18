<template>
  <div class="dashboard">
    <h2>数据概览</h2>

    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stats-card">
          <div class="stats-content">
            <div class="stats-icon">
              <el-icon size="32" color="#409eff"><User /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-number">{{ stats.user_count }}</div>
              <div class="stats-label">总用户数</div>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card class="stats-card">
          <div class="stats-content">
            <div class="stats-icon">
              <el-icon size="32" color="#67c23a"><Food /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-number">{{ stats.recipe_count }}</div>
              <div class="stats-label">总菜品数</div>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card class="stats-card">
          <div class="stats-content">
            <div class="stats-icon">
              <el-icon size="32" color="#e6a23c"><DocumentCopy /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-number">{{ stats.meal_count }}</div>
              <div class="stats-label">菜单历史</div>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card class="stats-card">
          <div class="stats-content">
            <div class="stats-icon">
              <el-icon size="32" color="#f56c6c"><ChatLineRound /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-number">{{ stats.post_count }}</div>
              <div class="stats-label">社区帖子</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 系统信息 -->
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>系统状态</span>
            </div>
          </template>
          <div class="system-info">
            <p><strong>数据库状态:</strong> <el-tag type="success">正常</el-tag></p>
            <p><strong>后端服务:</strong> <el-tag type="success">运行中</el-tag></p>
            <p><strong>前端服务:</strong> <el-tag type="success">运行中</el-tag></p>
            <p><strong>最后更新:</strong> {{ new Date().toLocaleString() }}</p>
          </div>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>快速操作</span>
            </div>
          </template>
          <div class="quick-actions">
            <el-button type="primary" @click="$router.push('/users')">用户管理</el-button>
            <el-button type="success" @click="$router.push('/recipes')">菜品管理</el-button>
            <el-button type="warning" @click="$router.push('/posts')">社区管理</el-button>
            <el-button type="info" @click="refreshStats">刷新统计</el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script>
import { User, Food, DocumentCopy, ChatLineRound } from '@element-plus/icons-vue'
import { statsAPI } from '../services/api'

export default {
  name: 'Dashboard',
  components: {
    User,
    Food,
    DocumentCopy,
    ChatLineRound
  },
  data() {
    return {
      stats: {
        user_count: 0,
        recipe_count: 0,
        meal_count: 0,
        post_count: 0,
        comment_count: 0,
        like_count: 0
      }
    }
  },
  mounted() {
    this.loadStats()
  },
  methods: {
    async loadStats() {
      try {
        const response = await statsAPI.getStats()
        if (response.data.success) {
          this.stats = response.data.data
        }
      } catch (error) {
        this.$message.error('获取统计信息失败')
        console.error('Stats error:', error)
      }
    },
    async refreshStats() {
      await this.loadStats()
      this.$message.success('统计信息已刷新')
    }
  }
}
</script>

<style scoped>
.dashboard h2 {
  margin-bottom: 20px;
  color: #303133;
}

.stats-row {
  margin-bottom: 20px;
}

.stats-card {
  height: 120px;
}

.stats-content {
  display: flex;
  align-items: center;
  height: 100%;
}

.stats-icon {
  margin-right: 15px;
}

.stats-info {
  flex: 1;
}

.stats-number {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 5px;
}

.stats-label {
  font-size: 14px;
  color: #909399;
}

.system-info p {
  margin: 10px 0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.quick-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.quick-actions .el-button {
  flex: 1;
  min-width: 120px;
}
</style>
