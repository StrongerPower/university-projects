/**
 * Vue 应用入口文件
 */

import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import './style.css'

// 引入Element Plus
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'

const app = createApp(App)

app.use(router)
app.use(ElementPlus)

// 配置全局属性
app.config.globalProperties.$message = {
  success: (msg) => {
    // 使用原生alert作为临时解决方案
    alert('✅ ' + msg)
  },
  error: (msg) => {
    alert('❌ ' + msg)
  },
  info: (msg) => {
    alert('ℹ️ ' + msg)
  },
  warning: (msg) => {
    alert('⚠️ ' + msg)
  }
}

// 添加confirm方法
app.config.globalProperties.$confirm = async (message, title, options = {}) => {
  return new Promise((resolve, reject) => {
    const result = confirm(message)
    if (result) {
      resolve()
    } else {
      reject(new Error('User canceled'))
    }
  })
}

app.mount('#app')
