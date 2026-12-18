<template>
  <div id="app">
    <!-- 登录页面 -->
    <router-view v-if="$route.name === 'login'" />

    <!-- 主应用界面 (登录后显示) -->
    <el-container v-else style="height: 100vh">
      <!-- 侧边栏 -->
      <el-aside width="200px" style="background-color: #304156;">
        <div class="sidebar-header">
          <h2 style="color: white; margin: 20px 0; text-align: center;">
            🍽️ 后台管理
          </h2>
        </div>
        <el-menu
          :default-active="activeMenu"
          class="el-menu-vertical-demo"
          background-color="#304156"
          text-color="#bfcbd9"
          active-text-color="#ffd04b"
          @select="handleMenuSelect"
        >
          <el-menu-item index="dashboard">
            <el-icon><Monitor /></el-icon>
            <span>数据概览</span>
          </el-menu-item>
          <el-menu-item index="users">
            <el-icon><User /></el-icon>
            <span>用户管理</span>
          </el-menu-item>
          <el-menu-item index="recipes">
            <el-icon><Food /></el-icon>
            <span>菜品管理</span>
          </el-menu-item>
          <el-menu-item index="meals">
            <el-icon><DocumentCopy /></el-icon>
            <span>菜单历史</span>
          </el-menu-item>
          <el-menu-item index="posts">
            <el-icon><ChatLineRound /></el-icon>
            <span>社区管理</span>
          </el-menu-item>
          <el-menu-item index="comments">
            <el-icon><ChatDotRound /></el-icon>
            <span>评论管理</span>
          </el-menu-item>
        </el-menu>
      </el-aside>

      <!-- 主内容区域 -->
      <el-container>
        <!-- 头部 -->
        <el-header style="background-color: #409eff; color: white; display: flex; justify-content: space-between; align-items: center; padding: 0 20px;">
          <h3 style="margin: 0;">吃什么决策器 - 后台管理系统</h3>
          <el-button type="danger" @click="logout" size="small">退出登录</el-button>
        </el-header>

        <!-- 主要内容 -->
        <el-main style="padding: 20px;">
          <router-view />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script>
import { Monitor, User, Food, DocumentCopy, ChatLineRound, ChatDotRound } from '@element-plus/icons-vue'

export default {
  name: 'App',
  components: {
    Monitor,
    User,
    Food,
    DocumentCopy,
    ChatLineRound,
    ChatDotRound
  },
  data() {
    return {
      activeMenu: 'dashboard'
    }
  },
  mounted() {
    // 根据当前路由设置活动菜单
    this.activeMenu = this.$route.name || 'dashboard'
  },
  methods: {
    handleMenuSelect(index) {
      this.activeMenu = index
      this.$router.push({ name: index })
    },
    logout() {
      // 清除登录状态并跳转到登录页
      localStorage.removeItem('admin_logged_in')
      localStorage.removeItem('admin_token')
      this.$message.success('已退出登录')
      this.$router.push('/login')
    }
  }
}
</script>

<style>
.sidebar-header {
  border-bottom: 1px solid #475569;
  margin-bottom: 20px;
}

.el-menu-item {
  border-bottom: 1px solid #475569;
}

.el-menu-item:hover {
  background-color: #475569 !important;
}
</style>
