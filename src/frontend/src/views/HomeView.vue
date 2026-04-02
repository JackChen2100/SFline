<template>
  <div class="home-dashboard">
    <section class="hero-section">
      <div class="hero-copy">
        <span class="eyebrow">景点推荐 + 周边美食联动 + 评论洞察</span>
        <h1>游食智联驾驶舱</h1>
        <p>
          首页把景点、美食、评论热度和真实地图放在同一条决策链路里，
          先看哪里热，再看为什么热，最后直接跳进详情页和联动推荐。
        </p>
      </div>

      <div class="hero-stats">
        <div class="stat-card">
          <span>全站物品数</span>
          <strong>{{ formatCount(summary.total_items) }}</strong>
        </div>
        <div class="stat-card">
          <span>覆盖城市数</span>
          <strong>{{ formatCount(summary.city_count) }}</strong>
        </div>
        <div class="stat-card">
          <span>评论总量</span>
          <strong>{{ formatCount(summary.review_total) }}</strong>
        </div>
        <div class="stat-card">
          <span>带图评论</span>
          <strong>{{ formatCount(summary.image_review_total) }}</strong>
        </div>
      </div>
    </section>

    <section class="section-card">
      <div class="section-header">
        <div>
          <h2>真实地图总览</h2>
          <p>按城市和类型筛选景点、美食点位，直接从地图进入详情页。</p>
        </div>
        <div class="toolbar-row">
          <el-select v-model="selectedCity" clearable placeholder="全部城市" class="toolbar-select">
            <el-option label="全部城市" value="" />
            <el-option v-for="city in cityOptions" :key="city" :label="city" :value="city" />
          </el-select>
          <el-select v-model="selectedType" class="toolbar-select">
            <el-option label="景点 + 美食" value="all" />
            <el-option label="仅景点" value="sight" />
            <el-option label="仅美食" value="food" />
          </el-select>
          <el-button type="primary" plain @click="fetchMapData">刷新地图</el-button>
        </div>
      </div>

      <el-alert
        v-if="!amapKey"
        type="warning"
        show-icon
        :closable="false"
        title="未配置高德地图 Key，首页地图区域暂时无法加载。"
        description="配置 VITE_AMAP_KEY 后，这里会直接展示景点和美食的真实地图分布。"
        class="map-alert"
      />

      <div ref="mapContainer" class="dashboard-map"></div>
      <div class="map-debug" :class="{ error: !!mapError }">
        {{ mapError || mapStatus }}
      </div>
    </section>

    <section class="analysis-grid">
      <el-card shadow="hover" class="chart-card">
        <template #header>
          <div class="card-header">
            <span>热门城市评论热度</span>
            <el-tag effect="plain">城市</el-tag>
          </div>
        </template>
        <div id="chart-city-hotspot" class="chart-box"></div>
      </el-card>

      <el-card shadow="hover" class="chart-card">
        <template #header>
          <div class="card-header">
            <span>美食价格区间</span>
            <el-tag effect="plain" type="warning">消费</el-tag>
          </div>
        </template>
        <div id="chart-price-distribution" class="chart-box"></div>
      </el-card>

      <el-card shadow="hover" class="chart-card">
        <template #header>
          <div class="card-header">
            <span>热门标签词云</span>
            <el-tag effect="plain" type="success">画像</el-tag>
          </div>
        </template>
        <div id="chart-tag-cloud" class="chart-box"></div>
      </el-card>

      <el-card shadow="hover" class="chart-card">
        <template #header>
          <div class="card-header">
            <span>评论最热条目</span>
            <el-tag effect="plain" type="danger">评论</el-tag>
          </div>
        </template>
        <div id="chart-top-comments" class="chart-box"></div>
      </el-card>
    </section>

    <section class="section-card">
      <div class="section-header">
        <div>
          <h2>个性推荐入口</h2>
          <p>真实评分和模型匹配度分开展示，首页也能快速看懂推荐原因。</p>
        </div>
        <el-button type="primary" plain @click="fetchRecommend">刷新推荐</el-button>
      </div>

      <el-row :gutter="18">
        <el-col :span="6" v-for="item in recommendList" :key="`${item.type}-${item.id}`" class="recommend-col">
          <el-card shadow="hover" class="recommend-card" @click="goDetail(item.id, item.type)">
            <div class="recommend-image">
              <el-image :src="item.image" fit="cover">
                <template #error><div class="image-slot">暂无图片</div></template>
              </el-image>
              <div class="match-badge">匹配度 {{ formatMatchScore(item.matchScore) }}</div>
              <div class="type-badge" :class="item.type">{{ item.type === 'sight' ? '景点' : '美食' }}</div>
            </div>
            <div class="recommend-body">
              <div class="recommend-title">{{ item.name }}</div>
              <div class="recommend-subtitle">
                <span>{{ item.cityName || '城市待补充' }}</span>
                <span v-if="item.primaryTag">{{ item.primaryTag }}</span>
              </div>
              <div class="recommend-metrics">
                <span>真实评分 {{ formatScore(item.realScore) }}</span>
                <span>推荐强度 {{ item.matchScore.toFixed(2) }}</span>
              </div>
              <div class="recommend-reason">{{ item.reason }}</div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </section>

    <section class="rank-section">
      <el-row :gutter="20">
        <el-col :span="8">
          <el-card shadow="never" class="rank-card">
            <template #header>
              <div class="card-header">
                <span>热门景点榜</span>
                <el-tag effect="plain" type="success">Top 20</el-tag>
              </div>
            </template>
            <div class="rank-list">
              <div v-for="(item, index) in popularSights" :key="item.sight_id" class="rank-item" @click="goDetail(item.sight_id, 'sight')">
                <span class="rank-index" :class="{ top: index < 3 }">{{ index + 1 }}</span>
                <div class="rank-body">
                  <strong>{{ item.sight_name }}</strong>
                  <span>{{ formatCount(item.comment_count) }} 条评论</span>
                </div>
                <span class="rank-score">{{ formatScore(item.score) }}</span>
              </div>
            </div>
          </el-card>
        </el-col>

        <el-col :span="8">
          <el-card shadow="never" class="rank-card">
            <template #header>
              <div class="card-header">
                <span>热门美食榜</span>
                <el-tag effect="plain" type="warning">Top 20</el-tag>
              </div>
            </template>
            <div class="rank-list">
              <div v-for="(item, index) in popularFoods" :key="item.shop_id" class="rank-item" @click="goDetail(item.shop_id, 'food')">
                <span class="rank-index" :class="{ top: index < 3 }">{{ index + 1 }}</span>
                <div class="rank-body">
                  <strong>{{ item.shop_name }}</strong>
                  <span>{{ item.avg_price ? `人均 ¥${Number(item.avg_price).toFixed(0)}` : '价格待补充' }}</span>
                </div>
                <span class="rank-score">{{ formatScore(item.score) }}</span>
              </div>
            </div>
          </el-card>
        </el-col>

        <el-col :span="8">
          <el-card shadow="never" class="rank-card">
            <template #header>
              <div class="card-header">
                <span>评论最热条目</span>
                <el-tag effect="plain" type="danger">Top 6</el-tag>
              </div>
            </template>
            <div class="hot-item-list">
              <div
                v-for="item in topCommentItems"
                :key="`${item.item_type}-${item.item_id}`"
                class="hot-item"
                @click="goDetail(item.item_id, item.item_type)"
              >
                <div class="hot-item-top">
                  <strong>{{ item.name }}</strong>
                  <el-tag size="small" :type="item.item_type === 'sight' ? 'success' : 'warning'" effect="plain">
                    {{ item.item_type === 'sight' ? '景点' : '美食' }}
                  </el-tag>
                </div>
                <div class="hot-item-meta">
                  <span>{{ item.city_name || '城市待补充' }}</span>
                  <span>{{ formatCount(item.comment_count) }} 条评论</span>
                </div>
                <div class="hot-item-meta">
                  <span>真实评分 {{ formatScore(item.score) }}</span>
                </div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </section>
  </div>
</template>

<script setup>
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import * as echarts from 'echarts'
import 'echarts-wordcloud'
import axios from 'axios'
import { useRouter } from 'vue-router'

const router = useRouter()

const dashboard = ref({})
const summary = ref({})
const cityOptions = ref([])
const selectedCity = ref('')
const selectedType = ref('all')
const recommendList = ref([])
const popularSights = ref([])
const popularFoods = ref([])
const topCommentItems = ref([])
const mapContainer = ref(null)

const amapKey = import.meta.env.VITE_AMAP_KEY
const amapSecurityCode = import.meta.env.VITE_AMAP_SECURITY_CODE
const defaultSightImage = 'https://dimg04.c-ctrip.com/images/1lo2612000e6b3m3uD3FC.jpg'
const defaultFoodImage = 'https://dimg04.c-ctrip.com/images/0100w120009p14qm64F34.jpg'
const currentUserId = (localStorage.getItem('sf_user_id') || '').trim()

let cityChart = null
let priceChart = null
let cloudChart = null
let hotChart = null
let amapLoader = null
let mapInstance = null
let mapMarkers = []

const createMarkerHtml = (type, selected = false) => {
  const color = type === 'sight' ? '#22c55e' : '#f59e0b'
  const halo = type === 'sight' ? 'rgba(34,197,94,0.24)' : 'rgba(245,158,11,0.24)'
  const size = selected ? 26 : 22
  return `
    <div style="
      width:${size}px;
      height:${size}px;
      border-radius:50%;
      background:${color};
      border:3px solid rgba(255,255,255,0.95);
      box-shadow:0 0 0 8px ${halo}, 0 10px 20px rgba(15,23,42,0.18);
    "></div>
  `
}
const mapStatus = ref('地图模块待初始化')
const mapError = ref('')

const formatCount = (value) => {
  const numeric = Number(value)
  if (!Number.isFinite(numeric) || numeric <= 0) return '0'
  return numeric.toLocaleString('zh-CN')
}

const formatScore = (score) => {
  const numeric = Number(score)
  if (!Number.isFinite(numeric) || numeric <= 0) return '暂无'
  return `${numeric.toFixed(1)}分`
}

const formatMatchScore = (score) => {
  const numeric = Number(score)
  if (!Number.isFinite(numeric) || numeric <= 0) return '暂无'
  const percent = Math.min(99, Math.max(70, numeric * 16))
  return `${percent.toFixed(0)}%`
}

const loadAmap = () => {
  if (!amapKey) {
    mapError.value = '未读取到 VITE_AMAP_KEY，请检查前端环境变量。'
    return Promise.resolve(null)
  }
  if (window.AMap) return Promise.resolve(window.AMap)
  if (amapLoader) return amapLoader

  amapLoader = new Promise((resolve, reject) => {
    mapStatus.value = `正在加载高德 JS SDK，当前 Key 片段：${String(amapKey).slice(0, 6)}...`
    if (amapSecurityCode) {
      window._AMapSecurityConfig = { securityJsCode: amapSecurityCode }
    }
    const oldScript = document.getElementById('sf-amap-sdk-home')
    if (oldScript) {
      oldScript.remove()
    }
    const script = document.createElement('script')
    script.id = 'sf-amap-sdk-home'
    script.src = `https://webapi.amap.com/maps?v=2.0&key=${amapKey}&plugin=AMap.Scale,AMap.ToolBar`
    script.async = true
    script.onload = () => {
      mapStatus.value = '高德 JS SDK 加载成功，正在初始化首页地图。'
      resolve(window.AMap)
    }
    script.onerror = () => {
      amapLoader = null
      mapError.value = '高德 SDK 脚本加载失败，请检查网络、代理或浏览器拦截。'
      reject(new Error('amap-load-failed'))
    }
    document.head.appendChild(script)
  })

  return amapLoader
}

const clearMap = () => {
  if (mapMarkers.length) {
    mapMarkers.forEach(marker => marker.setMap(null))
    mapMarkers = []
  }
  if (mapInstance) {
    mapInstance.destroy()
    mapInstance = null
  }
}

const initCharts = async () => {
  await nextTick()
  cityChart?.dispose()
  priceChart?.dispose()
  cloudChart?.dispose()
  hotChart?.dispose()

  cityChart = echarts.init(document.getElementById('chart-city-hotspot'))
  priceChart = echarts.init(document.getElementById('chart-price-distribution'))
  cloudChart = echarts.init(document.getElementById('chart-tag-cloud'))
  hotChart = echarts.init(document.getElementById('chart-top-comments'))

  const cityHotspots = dashboard.value.city_hotspots || []
  const priceDistribution = dashboard.value.price_distribution || []
  const tagCloud = dashboard.value.tag_cloud || []
  const hotItems = dashboard.value.top_comment_items || []

  cityChart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { top: 20, right: 16, bottom: 30, left: 40 },
    xAxis: {
      type: 'category',
      data: cityHotspots.map(item => item.city_name),
      axisTick: { show: false }
    },
    yAxis: { type: 'value', splitLine: { lineStyle: { type: 'dashed' } } },
    series: [{
      type: 'bar',
      data: cityHotspots.map(item => item.total_comments || 0),
      itemStyle: { color: '#2563eb', borderRadius: [6, 6, 0, 0] },
      barWidth: '46%'
    }]
  })

  priceChart.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0 },
    series: [{
      type: 'pie',
      radius: ['42%', '70%'],
      avoidLabelOverlap: false,
      data: priceDistribution
    }]
  })

  cloudChart.setOption({
    series: [{
      type: 'wordCloud',
      gridSize: 4,
      sizeRange: [12, 38],
      rotationRange: [-30, 30],
      shape: 'circle',
      width: '100%',
      height: '100%',
      textStyle: {
        color: () => ['#2563eb', '#f59e0b', '#16a34a', '#dc2626', '#7c3aed'][Math.floor(Math.random() * 5)]
      },
      data: tagCloud.slice(0, 80)
    }]
  })

  hotChart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { top: 20, right: 16, bottom: 30, left: 90 },
    xAxis: { type: 'value', splitLine: { lineStyle: { type: 'dashed' } } },
    yAxis: {
      type: 'category',
      data: hotItems.map(item => item.name),
      inverse: true,
      axisLabel: {
        formatter: value => (value.length > 10 ? `${value.slice(0, 10)}...` : value)
      }
    },
    series: [{
      type: 'bar',
      data: hotItems.map(item => item.comment_count || 0),
      itemStyle: { color: '#f97316', borderRadius: [0, 6, 6, 0] }
    }]
  })
}

const fetchDashboard = async () => {
  const res = await axios.get('http://127.0.0.1:8000/api/analysis/', {
    params: { mode: 'dashboard' }
  })
  dashboard.value = res.data || {}
  summary.value = res.data?.summary || {}
  topCommentItems.value = res.data?.top_comment_items || []
  await initCharts()
}

const fetchMapData = async () => {
  mapError.value = ''
  const res = await axios.get('http://127.0.0.1:8000/api/map/data/', {
    params: {
      city: selectedCity.value || undefined,
      type: selectedType.value,
      limit: 120
    }
  })

  cityOptions.value = res.data?.cities || []

  if (!mapContainer.value) {
    mapError.value = '首页地图容器未挂载成功。'
    return
  }
  if (!amapKey) return
  const AMap = await loadAmap()
  if (!AMap) return

  clearMap()

  const markers = [
    ...(res.data?.sights || []),
    ...(res.data?.foods || [])
  ].filter(item => item?.lat && item?.lon)

  if (!markers.length) {
    mapError.value = '当前筛选条件下没有可渲染的地图点位。'
    return
  }

  mapInstance = new AMap.Map(mapContainer.value, {
    zoom: 5,
    center: [Number(markers[0].lon), Number(markers[0].lat)],
    mapStyle: 'amap://styles/whitesmoke'
  })
  mapInstance.addControl(new AMap.Scale())
  mapInstance.addControl(new AMap.ToolBar({ position: 'RB' }))

  const infoWindow = new AMap.InfoWindow({ offset: new AMap.Pixel(0, -22) })

  mapMarkers = markers.map(marker => {
    const mapMarker = new AMap.Marker({
      position: [Number(marker.lon), Number(marker.lat)],
      title: marker.name,
      offset: new AMap.Pixel(-11, -11),
      content: createMarkerHtml(marker.item_type)
    })
    mapMarker.setMap(mapInstance)
    mapMarker.on('click', () => {
      infoWindow.setContent(`
        <div style="min-width: 220px; line-height: 1.7;">
          <div style="font-weight: 700; margin-bottom: 6px;">${marker.name}</div>
          <div>类型：${marker.item_type === 'sight' ? '景点' : '美食'}</div>
          <div>城市：${marker.city_name || '待补充'}</div>
          <div>评分：${marker.score ? Number(marker.score).toFixed(1) : '暂无'}</div>
          <div>评论：${Number(marker.comment_count || 0).toLocaleString('zh-CN')}</div>
        </div>
      `)
      infoWindow.open(mapInstance, mapMarker.getPosition())
      goDetail(marker.item_id, marker.item_type)
    })
    return mapMarker
  })

  mapInstance.setFitView(mapMarkers, false, [70, 60, 70, 60])
  mapStatus.value = `首页地图加载完成，共渲染 ${markers.length} 个点位。`
}

const buildReason = (item) => {
  if (item.type === 'sight') {
    return item.primaryTag ? `与你偏好的 ${item.primaryTag} 类景点相近` : '根据景点兴趣偏好推荐'
  }
  return item.primaryTag ? `与你偏好的 ${item.primaryTag} 类美食相近` : '根据美食兴趣偏好推荐'
}

const fetchRecommend = async () => {
  if (!currentUserId) {
    recommendList.value = []
    return
  }

  const res = await axios.get(`http://127.0.0.1:8000/api/recommend/${currentUserId}/`)
  let sights = res.data.recommend_sights_json
  let foods = res.data.recommend_foods_json
  if (typeof sights === 'string') sights = JSON.parse(sights)
  if (typeof foods === 'string') foods = JSON.parse(foods)

  const rawList = []
  if (Array.isArray(sights)) {
    sights.slice(0, 4).forEach(sight => rawList.push({
      id: sight.sight_id,
      type: 'sight',
      matchScore: Number(sight.score) || 0
    }))
  }
  if (Array.isArray(foods)) {
    foods.slice(0, 4).forEach(food => rawList.push({
      id: food.food_id || food.shop_id,
      type: 'food',
      matchScore: Number(food.score) || 0
    }))
  }

  recommendList.value = await Promise.all(
    rawList.map(item =>
      axios.get(`http://127.0.0.1:8000/api/items/${item.id}/`)
        .then(detail => {
          const data = detail.data
          const primaryTag = (data.tags || '').split(',').map(tag => tag.trim()).find(Boolean)
          return {
            ...item,
            name: data.name,
            image: data.main_image || (item.type === 'sight' ? defaultSightImage : defaultFoodImage),
            realScore: Number(data.score) || 0,
            cityName: data.city_name,
            primaryTag,
            reason: buildReason({ ...item, primaryTag })
          }
        })
        .catch(() => ({
          ...item,
          name: `未知物品 ${item.id}`,
          image: item.type === 'sight' ? defaultSightImage : defaultFoodImage,
          realScore: 0,
          cityName: '',
          primaryTag: '',
          reason: '推荐明细暂不可用'
        }))
    )
  )
}

const fetchPopular = async () => {
  const [sightRes, foodRes] = await Promise.all([
    axios.get('http://127.0.0.1:8000/api/popular/sights/'),
    axios.get('http://127.0.0.1:8000/api/popular/foods/')
  ])
  popularSights.value = sightRes.data || []
  popularFoods.value = foodRes.data || []
}

const goDetail = (id, type) => {
  router.push({ name: 'item-detail', params: { id, type } })
}

watch([selectedCity, selectedType], () => {
  fetchMapData()
})

onMounted(async () => {
  await Promise.all([
    fetchDashboard(),
    fetchPopular(),
    fetchRecommend()
  ])
  await fetchMapData()
})

onBeforeUnmount(() => {
  cityChart?.dispose()
  priceChart?.dispose()
  cloudChart?.dispose()
  hotChart?.dispose()
  clearMap()
})
</script>

<style scoped>
.home-dashboard {
  min-height: 100vh;
  background: #f3f6fb;
  padding: 24px;
}

.hero-section {
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  gap: 20px;
  margin-bottom: 24px;
}

.hero-copy,
.hero-stats,
.section-card,
.chart-card,
.rank-card {
  background: #fff;
  border-radius: 18px;
  box-shadow: 0 16px 36px rgba(15, 23, 42, 0.06);
}

.hero-copy {
  padding: 28px;
  background: linear-gradient(135deg, #0f172a, #1d4ed8);
  color: #fff;
}

.eyebrow {
  display: inline-block;
  font-size: 13px;
  padding: 6px 12px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.14);
  margin-bottom: 16px;
}

.hero-copy h1 {
  margin: 0 0 14px;
  font-size: 38px;
}

.hero-copy p {
  margin: 0;
  color: rgba(255, 255, 255, 0.86);
  line-height: 1.8;
  max-width: 700px;
}

.hero-stats {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
  padding: 18px;
}

.stat-card {
  background: #f8fafc;
  border-radius: 16px;
  padding: 18px;
}

.stat-card span {
  display: block;
  font-size: 13px;
  color: #64748b;
  margin-bottom: 10px;
}

.stat-card strong {
  font-size: 28px;
  color: #0f172a;
}

.section-card {
  padding: 24px;
  margin-bottom: 24px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
  margin-bottom: 16px;
}

.section-header h2 {
  margin: 0 0 6px;
  color: #111827;
}

.section-header p {
  margin: 0;
  color: #64748b;
}

.toolbar-row {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.toolbar-select {
  width: 160px;
}

.map-alert {
  margin-bottom: 16px;
}

.dashboard-map {
  width: 100%;
  height: 480px;
  border-radius: 16px;
  overflow: hidden;
  background: linear-gradient(135deg, #f8fafc, #e0e7ff);
  border: 1px solid #e2e8f0;
}

.map-debug {
  margin-top: 10px;
  font-size: 13px;
  color: #64748b;
}

.map-debug.error {
  color: #dc2626;
}

.analysis-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px;
  margin-bottom: 24px;
}

.chart-card {
  border: none;
}

.chart-box {
  height: 280px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 700;
  color: #111827;
}

.recommend-col {
  margin-bottom: 18px;
}

.recommend-card {
  border-radius: 16px;
  border: none;
  overflow: hidden;
  cursor: pointer;
}

.recommend-image {
  position: relative;
  height: 210px;
  background: #eef2f7;
}

.recommend-image :deep(.el-image) {
  width: 100%;
  height: 100%;
}

.match-badge,
.type-badge {
  position: absolute;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
}

.match-badge {
  top: 12px;
  right: 12px;
  background: rgba(15, 23, 42, 0.76);
  color: #fef3c7;
}

.type-badge {
  left: 12px;
  top: 12px;
  color: #fff;
}

.type-badge.sight {
  background: #16a34a;
}

.type-badge.food {
  background: #d97706;
}

.recommend-body {
  padding: 16px;
}

.recommend-title {
  font-size: 17px;
  font-weight: 700;
  color: #111827;
  margin-bottom: 8px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.recommend-subtitle,
.recommend-metrics {
  display: flex;
  justify-content: space-between;
  gap: 8px;
  font-size: 13px;
  color: #64748b;
  margin-bottom: 10px;
}

.recommend-reason {
  color: #475569;
  font-size: 13px;
  line-height: 1.7;
  min-height: 42px;
}

.rank-section {
  margin-bottom: 24px;
}

.rank-card {
  border: none;
}

.rank-list,
.hot-item-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.rank-item,
.hot-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 0;
  border-bottom: 1px solid #eef2f7;
  cursor: pointer;
}

.rank-index {
  width: 26px;
  height: 26px;
  border-radius: 8px;
  background: #e2e8f0;
  color: #475569;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 700;
}

.rank-index.top {
  background: #ef4444;
  color: #fff;
}

.rank-body {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
  overflow: hidden;
}

.rank-body strong,
.hot-item strong {
  color: #111827;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.rank-body span,
.hot-item-meta {
  color: #64748b;
  font-size: 13px;
}

.rank-score {
  color: #f59e0b;
  font-weight: 700;
}

.hot-item {
  display: block;
  padding: 14px 0;
}

.hot-item-top,
.hot-item-meta {
  display: flex;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 6px;
}

@media (max-width: 1200px) {
  .hero-section,
  .analysis-grid {
    grid-template-columns: 1fr;
  }
}
</style>
