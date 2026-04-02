<template>
  <el-container class="layout-container">
    <!-- 左侧侧边栏 -->
    <el-aside width="220px" class="aside">
      <div class="logo-area">
        <el-icon :size="24" color="#409EFF"><Promotion /></el-icon>
        <span class="logo-text">游食智联</span>
      </div>

      <el-menu
        :default-active="activeMenu"
        class="el-menu-vertical"
        background-color="#ffffff"
        text-color="#606266"
        active-text-color="#409EFF"
        router
      >
        <el-menu-item index="/">
          <el-icon><DataBoard /></el-icon>
          <span>数据大屏</span>
        </el-menu-item>
        <el-menu-item index="/analysis">
          <el-icon><PieChart /></el-icon>
          <span>数据分析</span>
        </el-menu-item>
        <el-menu-item index="/linkage">
          <el-icon><Connection /></el-icon>
          <span>游食联动</span>
        </el-menu-item>
        <el-menu-item index="/recommend">
          <el-icon><Star /></el-icon>
          <span>个性推荐</span>
        </el-menu-item>

        <el-divider content-position="center" style="margin: 10px 0">个人中心</el-divider>

        <el-menu-item index="/favorites">
          <el-icon><Collection /></el-icon>
          <span>我的收藏</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <!-- 右侧主体 -->
    <el-container>
      <!-- 顶部导航栏 -->
      <el-header class="header">
        <div class="header-left">
          <h3 class="page-title">{{ pageTitle }}</h3>
        </div>

        <div class="header-right">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索城市、景点、美食..."
            prefix-icon="Search"
            class="search-input"
            @keyup.enter="handleSearch"
            clearable
          />
          <div class="user-profile">
            <el-avatar :size="32" src="https://cube.elemecdn.com/0/88/03b0d39583f48206768a7534e55bcpng.png" />
            <span class="username">User {{ userId }}</span>
            <el-button type="text" @click="logout">退出</el-button>
          </div>
        </div>
      </el-header>

      <!-- 内容区域 -->
      <el-main class="main-content">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  Promotion, DataBoard, PieChart, Star,
  Connection, Collection, Search
} from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()

const activeMenu = computed(() => route.path)
const searchKeyword = ref('')
const userId = localStorage.getItem('sf_user_id') || 'Guest'

const pageTitle = computed(() => {
  switch (route.path) {
    case '/': return '全域旅游数据大屏'
    case '/analysis': return '评论与消费分析'
    case '/linkage': return 'LBS 游食联动地图'
    case '/recommend': return '个性化推荐中心'
    default: return '游食智联系统'
  }
})

const handleSearch = () => {
  if (searchKeyword.value.trim()) {
    // 跳转到搜索页 (需要创建 SearchResultView)
    // 暂时先跳到首页并传参，或者弹窗显示
    // 这里我们简单点，直接跳转到 /search
    router.push({ name: 'search', query: { q: searchKeyword.value } })
  }
}

const logout = () => {
  localStorage.removeItem('sf_user_id')
  router.push('/login')
}
</script>

<style scoped>
.layout-container {
  height: 100vh;
  background-color: #f5f7fa;
}

.aside {
  background-color: white;
  border-right: 1px solid #e6e6e6;
  display: flex;
  flex-direction: column;
  box-shadow: 2px 0 8px rgba(0,0,0,0.05);
  z-index: 10;
}

.logo-area {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  border-bottom: 1px solid #f0f0f0;
  background: linear-gradient(to right, #ffffff, #f9f9f9);
}

.logo-text {
  font-size: 20px;
  font-weight: bold;
  color: #409EFF;
  letter-spacing: 1px;
}

.el-menu-vertical {
  border-right: none;
  flex: 1;
}

.header {
  background-color: white;
  border-bottom: 1px solid #e6e6e6;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 30px;
  height: 60px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.05);
}

.page-title {
  margin: 0;
  font-size: 18px;
  color: #303133;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 20px;
}

.search-input {
  width: 300px;
}

.user-profile {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
}

.username {
  font-size: 14px;
  color: #606266;
}

.main-content {
  padding: 0; /* 全屏铺满 */
  overflow-y: auto;
}

/* 路由切换动画 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
