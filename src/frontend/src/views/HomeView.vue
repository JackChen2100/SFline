<template>
  <div class="home-dashboard">
    <!-- 1. 顶部 Banner (全屏宽) -->
    <div class="banner-section">
      <el-carousel height="400px" :interval="3000" arrow="hover" autoplay indicator-position="none">
        <el-carousel-item v-for="(item, index) in banners" :key="index">
          <div class="banner-item" :style="{ backgroundImage: `url(${item.image})` }">
            <div class="banner-mask">
              <div class="banner-content">
                <h1 class="animate-up">{{ item.title }}</h1>
                <p class="animate-up delay-1">Discover the beauty of {{ item.type === 'sight' ? 'Nature' : 'Delicacy' }}</p>
              </div>
            </div>
          </div>
        </el-carousel-item>
      </el-carousel>
    </div>

    <!-- 内容容器 -->
    <div class="content-container">
      <!-- 2. 核心数据概览 -->
      <div class="charts-section">
        <el-row :gutter="24">
          <el-col :span="8">
            <el-card shadow="hover" class="chart-card">
              <template #header>
                <div class="card-header">
                  <span>🔥 热门城市 Top 5</span>
                  <el-tag size="small" effect="plain">热度</el-tag>
                </div>
              </template>
              <div id="chart-city" style="height: 220px;"></div>
            </el-card>
          </el-col>
          <el-col :span="8">
            <el-card shadow="hover" class="chart-card">
              <template #header>
                <div class="card-header">
                  <span>📈 评分分布趋势</span>
                  <el-tag size="small" type="warning" effect="plain">质量</el-tag>
                </div>
              </template>
              <div id="chart-score" style="height: 220px;"></div>
            </el-card>
          </el-col>
          <el-col :span="8">
            <el-card shadow="hover" class="chart-card">
              <template #header>
                <div class="card-header">
                  <span>☁️ 热门标签词云</span>
                  <el-tag size="small" type="success" effect="plain">画像</el-tag>
                </div>
              </template>
              <div id="chart-wordcloud" style="height: 220px;"></div>
            </el-card>
          </el-col>
        </el-row>
      </div>

      <!-- 3. 猜你喜欢 -->
      <div class="section-block">
        <div class="section-header">
          <div class="title-group">
            <h2>✨ 猜你喜欢</h2>
            <span class="subtitle">基于 ALS 协同过滤算法为您定制</span>
          </div>
          <el-button type="primary" plain round @click="fetchRecommend">换一批 <el-icon><Refresh /></el-icon></el-button>
        </div>

        <el-row :gutter="24">
          <el-col :span="6" v-for="item in recommendList" :key="item.id" style="margin-bottom: 24px;">
            <el-card :body-style="{ padding: '0px' }" shadow="hover" class="item-card" @click="goDetail(item.id, item.type)">
              <div class="image-wrapper">
                <el-image :src="item.image" fit="cover" class="card-image" loading="lazy" />
                <div class="rating-badge"><el-icon><StarFilled /></el-icon> {{ item.score }}</div>
                <div class="type-badge" :class="item.type">{{ item.type === 'sight' ? '景点' : '美食' }}</div>
              </div>
              <div class="card-content">
                <div class="card-title" :title="item.name">{{ item.name }}</div>
                <div class="card-meta">
                  <el-tag v-if="item.tags" size="small" effect="light">{{ item.tags.split(',')[0] }}</el-tag>
                  <span class="price" v-if="item.price">¥{{ item.price }}</span>
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>

      <!-- 4. 热门榜单 (Top 20) -->
      <div class="section-block">
        <div class="section-header">
          <div class="title-group">
            <h2>🔥 热门榜单 (Top 20)</h2>
            <span class="subtitle">全站最受欢迎的景点与美食</span>
          </div>
        </div>

        <el-row :gutter="24">
          <!-- 热门景点 -->
          <el-col :span="12">
            <el-card shadow="never" class="list-card">
              <template #header>
                <div class="card-header"><span>🏔️ 热门景点</span></div>
              </template>
              <div class="scroll-list">
                <div v-for="(item, index) in popularSights" :key="item.sight_id" class="list-item" @click="goDetail(item.sight_id, 'sight')">
                  <span class="rank" :class="{'top-3': index < 3}">{{ index + 1 }}</span>
                  <div class="item-content">
                    <span class="name">{{ item.sight_name }}</span>
                    <span class="meta">{{ item.comment_count }}评论</span>
                  </div>
                  <span class="score">{{ item.score }}分</span>
                </div>
              </div>
            </el-card>
          </el-col>

          <!-- 热门美食 -->
          <el-col :span="12">
            <el-card shadow="never" class="list-card">
              <template #header>
                <div class="card-header"><span>🥘 热门美食</span></div>
              </template>
              <div class="scroll-list">
                <div v-for="(item, index) in popularFoods" :key="item.shop_id" class="list-item" @click="goDetail(item.shop_id, 'food')">
                  <span class="rank" :class="{'top-3': index < 3}">{{ index + 1 }}</span>
                  <div class="item-content">
                    <span class="name">{{ item.shop_name }}</span>
                    <span class="meta">{{ item.avg_price ? `¥${item.avg_price}/人` : '暂无价格' }}</span>
                  </div>
                  <span class="score">{{ item.score }}分</span>
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import 'echarts-wordcloud'
import axios from 'axios'
import { useRouter } from 'vue-router'
import { Picture, StarFilled, Refresh } from '@element-plus/icons-vue'

const router = useRouter()
const loading = ref(false)
const banners = ref([]) // 动态 Banner
const recommendList = ref([])
const popularSights = ref([])
const popularFoods = ref([])

// 初始化图表 (保持不变)
const initCharts = async () => {
  const chartCity = echarts.init(document.getElementById('chart-city'))
  chartCity.setOption({
    tooltip: { trigger: 'axis' },
    grid: { top: '15%', bottom: '10%', left: '10%', right: '10%' },
    xAxis: { type: 'category', data: ['北京', '上海', '成都', '三亚', '西安'], axisLine: { show: false }, axisTick: { show: false } },
    yAxis: { type: 'value', splitLine: { lineStyle: { type: 'dashed' } } },
    series: [{ data: [120, 200, 150, 80, 70], type: 'bar', itemStyle: { color: '#409EFF', borderRadius: [4, 4, 0, 0] }, barWidth: '30%' }]
  })

  const chartScore = echarts.init(document.getElementById('chart-score'))
  chartScore.setOption({
    tooltip: { trigger: 'axis' },
    grid: { top: '15%', bottom: '10%', left: '10%', right: '10%' },
    xAxis: { type: 'category', data: ['1分', '2分', '3分', '4分', '5分'] },
    yAxis: { type: 'value', splitLine: { lineStyle: { type: 'dashed' } } },
    series: [{ data: [5, 10, 30, 150, 300], type: 'line', smooth: true, areaStyle: { color: 'rgba(64, 158, 255, 0.1)' }, itemStyle: { color: '#409EFF' } }]
  })

  try {
    const res = await axios.get('http://127.0.0.1:8000/api/analysis/')
    const chartWord = echarts.init(document.getElementById('chart-wordcloud'))
    chartWord.setOption({
      series: [{
        type: 'wordCloud',
        gridSize: 2,
        sizeRange: [12, 40],
        rotationRange: [-45, 90],
        shape: 'circle',
        width: '100%',
        height: '100%',
        textStyle: {
          color: () => 'rgb(' + [Math.round(Math.random() * 160), Math.round(Math.random() * 160), Math.round(Math.random() * 160)].join(',') + ')'
        },
        data: res.data
      }]
    })
  } catch (e) { console.error(e) }
}

// 获取推荐数据
const fetchRecommend = async () => {
  const userId = (localStorage.getItem('sf_user_id') || '').trim()
  if (!userId) return

  loading.value = true
  try {
    const res = await axios.get(`http://127.0.0.1:8000/api/recommend/${userId}/`)
    let sights = res.data.recommend_sights_json
    let foods = res.data.recommend_foods_json
    if (typeof sights === 'string') sights = JSON.parse(sights)
    if (typeof foods === 'string') foods = JSON.parse(foods)

    let rawList = []
    if (sights) sights.slice(0, 4).forEach(s => rawList.push({ id: s.sight_id, type: 'sight', score: s.score }))
    if (foods) foods.slice(0, 4).forEach(f => rawList.push({ id: f.shop_id || f.food_id, type: 'food', score: f.score }))

    const detailPromises = rawList.map(item =>
      axios.get(`http://127.0.0.1:8000/api/items/${item.id}/`)
        .then(res => ({
          ...item,
          name: res.data.name,
          image: res.data.main_image || (item.type === 'sight' ? 'https://dimg04.c-ctrip.com/images/1lo2612000e6b3m3uD3FC.jpg' : 'https://dimg04.c-ctrip.com/images/0100w120009p14qm64F34.jpg'),
          price: res.data.price,
          tags: res.data.tags
        }))
        .catch(() => ({ ...item, name: `未知物品 ${item.id}`, image: '', tags: '' }))
    )
    recommendList.value = await Promise.all(detailPromises)
  } catch (e) { console.error(e) } finally { loading.value = false }
}

// 获取热门数据并生成 Banner
const fetchPopular = async () => {
  try {
    const resSights = await axios.get('http://127.0.0.1:8000/api/popular/sights/')
    popularSights.value = resSights.data
    const resFoods = await axios.get('http://127.0.0.1:8000/api/popular/foods/')
    popularFoods.value = resFoods.data

    // 生成动态 Banner (取所有 Top 20 景点和 Top 20 美食)
    const newBanners = []
    if (resSights.data.length > 0) {
      resSights.data.forEach(s => {
        if (s.main_image) newBanners.push({ image: s.main_image, title: s.sight_name, type: 'sight' })
      })
    }
    if (resFoods.data.length > 0) {
      resFoods.data.forEach(f => {
        if (f.main_image) newBanners.push({ image: f.main_image, title: f.shop_name, type: 'food' })
      })
    }
    // 如果没有图片，用默认图兜底
    if (newBanners.length === 0) {
      newBanners.push({ image: 'https://dimg04.c-ctrip.com/images/0106e1200084yx6se1E6E.jpg', title: '探索城市之美', type: 'sight' })
    }
    banners.value = newBanners

  } catch (e) { console.error(e) }
}

const goDetail = (id, type) => {
  router.push({ name: 'item-detail', params: { id, type } })
}

onMounted(() => {
  nextTick(() => { initCharts() })
  fetchRecommend()
  fetchPopular()
})
</script>

<style scoped>
.home-dashboard {
  min-height: 100vh;
  background-color: #f0f2f5;
}
.banner-section {
  position: relative;
  margin-bottom: -60px;
  z-index: 1;
}
.banner-item {
  height: 100%;
  background-size: cover;
  background-position: center;
}
.banner-mask {
  height: 100%;
  background: rgba(0, 0, 0, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
}
.banner-content {
  text-align: center;
  color: white;
}
.banner-content h1 {
  font-size: 48px;
  margin-bottom: 10px;
  text-shadow: 0 4px 8px rgba(0,0,0,0.3);
}
.banner-content p {
  font-size: 20px;
  opacity: 0.9;
}
.content-container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 20px 40px;
  position: relative;
  z-index: 2;
}
.charts-section {
  margin-bottom: 40px;
}
.chart-card {
  border-radius: 12px;
  border: none;
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: bold;
  font-size: 16px;
}
.section-block {
  margin-bottom: 40px;
}
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  margin-bottom: 20px;
}
.section-header h2 {
  font-size: 28px;
  color: #303133;
  margin: 0;
}
.subtitle {
  font-size: 14px;
  color: #909399;
  margin-left: 10px;
}
.item-card {
  border-radius: 12px;
  border: none;
  transition: all 0.3s;
  overflow: hidden;
}
.item-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 12px 24px rgba(0,0,0,0.1);
}
.image-wrapper {
  height: 200px;
  position: relative;
  overflow: hidden;
}
.card-image {
  width: 100%;
  height: 100%;
  transition: transform 0.5s;
}
.item-card:hover .card-image {
  transform: scale(1.1);
}
.rating-badge {
  position: absolute;
  bottom: 10px;
  right: 10px;
  background: rgba(255, 255, 255, 0.9);
  color: #ff9900;
  padding: 4px 8px;
  border-radius: 20px;
  font-weight: bold;
  font-size: 13px;
  display: flex;
  align-items: center;
  gap: 4px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}
.type-badge {
  position: absolute;
  top: 10px;
  left: 10px;
  padding: 4px 10px;
  border-radius: 4px;
  color: white;
  font-size: 12px;
  font-weight: bold;
}
.type-badge.sight { background: #67C23A; }
.type-badge.food { background: #E6A23C; }
.card-content {
  padding: 16px;
  background: white;
}
.card-title {
  font-size: 18px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 8px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.card-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.price {
  color: #F56C6C;
  font-weight: bold;
  font-size: 16px;
}
.list-card {
  border-radius: 12px;
  border: none;
}
.scroll-list {
  max-height: 500px;
  overflow-y: auto;
}
.list-item {
  display: flex;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
  cursor: pointer;
}
.list-item:hover {
  background: #f5f7fa;
}
.rank {
  width: 24px;
  height: 24px;
  line-height: 24px;
  text-align: center;
  background: #f0f2f5;
  border-radius: 4px;
  margin-right: 12px;
  font-size: 12px;
  color: #909399;
  font-weight: bold;
}
.top-3 {
  background: #ff6b6b;
  color: white;
}
.item-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
.item-content .name {
  font-size: 14px;
  color: #303133;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.item-content .meta {
  font-size: 12px;
  color: #909399;
  margin-top: 2px;
}
.score {
  font-size: 14px;
  color: #ff9900;
  font-weight: bold;
  margin-left: 10px;
}
/* 动画 */
.animate-up {
  animation: fadeInUp 0.8s ease-out forwards;
  opacity: 0;
  transform: translateY(20px);
}
.delay-1 {
  animation-delay: 0.2s;
}
@keyframes fadeInUp {
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
