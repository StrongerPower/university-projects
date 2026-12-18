<template>
  <div id="app">
    <!-- 只在非登录页面显示导航栏 -->
    <header v-if="$route.path !== '/login'" class="app-header">
      <div class="container">
        <div class="header-content">
          <div class="header-left">
            <h1>🍽️ 吃什么</h1>
            <p class="subtitle">智能决策器 - 让选择更简单</p>
          </div>
          <nav class="nav-menu">
            <router-link to="/" class="nav-link">首页</router-link>
            <router-link to="/community" class="nav-link">社区</router-link>
            <router-link to="/meal-planning" class="nav-link">这一顿</router-link>
            <router-link to="/ai-recommendations" class="nav-link">AI推荐</router-link>
            <router-link to="/management" class="nav-link">菜单管理</router-link>
            <router-link to="/profile" class="nav-link">我的</router-link>
          </nav>
        </div>
      </div>
    </header>
    <main>
      <router-view />
    </main>
    <!-- 只在非登录页面显示页脚 -->
    <footer v-if="$route.path !== '/login'" class="app-footer">
      <div class="container">
        <p>© 2025 吃什么决策器 - 课程设计项目</p>
      </div>
    </footer>
  </div>
</template>

<script>
export default {
  name: 'App'
}
</script>

<style scoped>
.app-header {
  background: linear-gradient(135deg, #8b4513 0%, #a0522d 50%, #cd853f 100%);
  padding: 24px 0;
  box-shadow: 0 4px 20px rgba(139, 69, 19, 0.4);
  border-bottom: 3px solid #daa520;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-left {
  text-align: left;
  position: relative;
  padding: 10px 0;
}

.app-header h1 {
  font-size: 42px;
  font-weight: 800;
  color: #fff8dc;
  margin-bottom: 10px;
  text-shadow:
    0 0 12px rgba(218, 165, 32, 0.8),
    0 2px 6px rgba(139, 69, 19, 0.9),
    1px 1px 2px rgba(139, 69, 19, 1);
  letter-spacing: 2px;
  background: linear-gradient(45deg, #fff8dc 0%, #ffe4b5 40%, #ffd700 70%, #daa520 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  position: relative;
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  cursor: pointer;
  filter: drop-shadow(0 0 6px rgba(218, 165, 32, 0.5));
}

.app-header h1:hover {
  transform: translateY(-2px) scale(1.01);
  text-shadow:
    0 0 18px rgba(218, 165, 32, 0.9),
    0 3px 12px rgba(139, 69, 19, 0.95),
    2px 2px 4px rgba(139, 69, 19, 1);
  filter: drop-shadow(0 0 10px rgba(218, 165, 32, 0.6));
}

.app-header h1::before {
  content: '🍽️';
  position: absolute;
  top: -8px;
  left: -45px;
  font-size: 32px;
  transition: all 0.4s ease;
  filter: drop-shadow(0 0 6px rgba(218, 165, 32, 0.4));
}

.app-header h1:hover::before {
  transform: rotate(5deg) scale(1.05);
  filter: drop-shadow(0 0 8px rgba(218, 165, 32, 0.7));
}

.app-header h1::after {
  content: '';
  position: absolute;
  bottom: -8px;
  left: 0;
  width: 100%;
  height: 4px;
  background: linear-gradient(90deg,
    transparent 0%,
    #daa520 15%,
    #ffd700 50%,
    #daa520 85%,
    transparent 100%);
  border-radius: 2px;
  opacity: 0.9;
  box-shadow: 0 0 8px rgba(218, 165, 32, 0.4);
}

.subtitle {
  color: rgba(255, 248, 220, 0.95);
  font-size: 15px;
  font-weight: 500;
  letter-spacing: 1px;
  text-shadow:
    0 0 6px rgba(139, 69, 19, 0.7),
    1px 1px 2px rgba(139, 69, 19, 0.8);
  margin-left: 4px;
  position: relative;
}


.nav-menu {
  display: flex;
  gap: 24px;
}

.nav-link {
  color: #fff8dc;
  text-decoration: none;
  font-size: 16px;
  font-weight: 500;
  padding: 10px 18px;
  border-radius: 20px;
  transition: all 0.3s ease;
  border: 2px solid transparent;
}

.nav-link:hover {
  background: rgba(255, 248, 220, 0.1);
  color: #ffe4b5;
  border-color: rgba(255, 228, 181, 0.5);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(139, 69, 19, 0.3);
}

.nav-link.router-link-active {
  background: linear-gradient(135deg, #daa520 0%, #ffd700 100%);
  color: #8b4513;
  border-color: #daa520;
  font-weight: 600;
  box-shadow: 0 2px 8px rgba(218, 165, 32, 0.4);
}

@media (max-width: 768px) {
  .header-content {
    flex-direction: column;
    gap: 16px;
  }

  .header-left {
    text-align: center;
    padding: 8px 0;
  }

  .app-header h1 {
    font-size: 36px;
  }

  .app-header h1::before {
    left: -35px;
    font-size: 24px;
  }

  .subtitle {
    font-size: 14px;
    margin-left: 0;
  }

  .subtitle::before {
    display: none;
  }

  .nav-menu {
    width: 100%;
    justify-content: center;
  }
}

main {
  min-height: calc(100vh - 200px);
  padding: 40px 0;
}

.app-footer {
  background: linear-gradient(135deg, #8b4513 0%, #a0522d 100%);
  padding: 20px 0;
  text-align: center;
  color: #fff8dc;
  font-size: 14px;
  border-top: 2px solid #daa520;
  box-shadow: 0 -2px 10px rgba(139, 69, 19, 0.2);
}
</style>
