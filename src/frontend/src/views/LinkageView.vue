<template>
  <div class="linkage-page">
    <section class="linkage-shell">
      <aside class="linkage-panel">
        <span class="panel-kicker">真实地图 + 联动筛选</span>
        <h2>游食联动中心</h2>
        <p class="panel-desc">
          这里不只是看分布点位，而是按城市和类型筛选后，直接把景点和美食联动到详情页。
        </p>

        <div class="legend-box">
          <div class="legend-item">
            <span class="legend-dot sight"></span>
            <span>景点</span>
          </div>
          <div class="legend-item">
            <span class="legend-dot food"></span>
            <span>美食</span>
          </div>
        </div>

        <div class="filter-stack">
          <el-select v-model="selectedCity" clearable placeholder="全部城市">
            <el-option label="全部城市" value="" />
            <el-option v-for="city in cityOptions" :key="city" :label="city" :value="city" />
          </el-select>

          <el-select v-model="selectedType">
            <el-option label="景点 + 美食" value="all" />
            <el-option label="仅景点" value="sight" />
            <el-option label="仅美食" value="food" />
          </el-select>

          <el-button type="primary" @click="fetchMapData">刷新联动地图</el-button>
        </div>

        <div class="mini-stats">
          <div class="mini-stat">
            <span>景点点位</span>
            <strong>{{ sightCount }}</strong>
          </div>
          <div class="mini-stat">
            <span>美食点位</span>
            <strong>{{ foodCount }}</strong>
          </div>
        </div>

        <div v-if="selectedItem" class="selection-card">
          <span class="selection-kicker">{{ selectedItem.item_type === 'sight' ? '景点' : '美食' }}</span>
          <h3>{{ selectedItem.name }}</h3>
          <p>{{ selectedItem.city_name || '城市待补充' }}</p>
          <div class="selection-meta">
            <span>评分 {{ formatScore(selectedItem.score) }}</span>
            <span>评论 {{ formatCount(selectedItem.comment_count) }}</span>
          </div>
          <el-button type="primary" plain @click="openDetail(selectedItem)">查看详情</el-button>
        </div>

        <div v-if="hotList.length" class="hot-list">
          <div class="hot-title">当前筛选下的热门条目</div>
          <div
            v-for="item in hotList"
            :key="`${item.item_type}-${item.item_id}`"
            class="hot-row"
            @click="focusItem(item)"
          >
            <span class="hot-badge" :class="item.item_type">{{ item.item_type === 'sight' ? '景' : '食' }}</span>
            <div class="hot-body">
              <strong>{{ item.name }}</strong>
              <span>{{ item.city_name || '城市待补充' }}</span>
            </div>
            <span class="hot-score">{{ formatScore(item.score) }}</span>
          </div>
        </div>
      </aside>

      <section class="map-stage">
        <div class="map-header">
          <div>
            <h3>LBS 游食联动地图</h3>
            <p>景点与美食按不同颜色展示，点击任意点位可以直接跳到详情页。</p>
          </div>
          <el-tag effect="plain">{{ mapError ? '地图异常' : '地图正常' }}</el-tag>
        </div>

        <el-alert
          v-if="!amapKey"
          type="warning"
          show-icon
          :closable="false"
          title="未配置高德地图 Key，联动地图暂时无法加载。"
          description="请补充 VITE_AMAP_KEY 和可选的 VITE_AMAP_SECURITY_CODE。"
          class="map-alert"
        />

        <div ref="mapContainer" class="linkage-map"></div>
        <div class="map-debug" :class="{ error: !!mapError }">
          {{ mapError || mapStatus }}
        </div>
      </section>
    </section>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'

const router = useRouter()
const amapKey = import.meta.env.VITE_AMAP_KEY
const amapSecurityCode = import.meta.env.VITE_AMAP_SECURITY_CODE

const selectedCity = ref('')
const selectedType = ref('all')
const cityOptions = ref([])
const sights = ref([])
const foods = ref([])
const selectedItem = ref(null)
const mapContainer = ref(null)
const mapStatus = ref('联动地图待初始化')
const mapError = ref('')

let amapLoader = null
let mapInstance = null
let mapMarkers = []

const sightCount = computed(() => sights.value.length)
const foodCount = computed(() => foods.value.length)
const hotList = computed(() => {
  const allItems = [...sights.value, ...foods.value]
  return allItems
    .sort((a, b) => Number(b.comment_count || 0) - Number(a.comment_count || 0))
    .slice(0, 8)
})

const formatScore = (score) => {
  const numeric = Number(score)
  if (!Number.isFinite(numeric) || numeric <= 0) return '暂无'
  return `${numeric.toFixed(1)}分`
}

const formatCount = (value) => {
  const numeric = Number(value)
  if (!Number.isFinite(numeric) || numeric <= 0) return '0'
  return numeric.toLocaleString('zh-CN')
}

const createMarkerHtml = (type, selected = false) => {
  const color = type === 'sight' ? '#22c55e' : '#f59e0b'
  const halo = type === 'sight' ? 'rgba(34,197,94,0.26)' : 'rgba(245,158,11,0.26)'
  const size = selected ? 30 : 22
  return `
    <div style="
      width:${size}px;
      height:${size}px;
      border-radius:50%;
      background:${color};
      border:3px solid rgba(255,255,255,0.96);
      box-shadow:0 0 0 8px ${halo}, 0 10px 24px rgba(15,23,42,0.18);
    "></div>
  `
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
    const oldScript = document.getElementById('sf-amap-sdk-linkage')
    if (oldScript) {
      oldScript.remove()
    }
    const script = document.createElement('script')
    script.id = 'sf-amap-sdk-linkage'
    script.src = `https://webapi.amap.com/maps?v=2.0&key=${amapKey}&plugin=AMap.Scale,AMap.ToolBar`
    script.async = true
    script.onload = () => {
      mapStatus.value = '高德 JS SDK 加载成功，正在初始化联动地图。'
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

const openDetail = (item) => {
  router.push({ name: 'item-detail', params: { id: item.item_id, type: item.item_type } })
}

const focusItem = async (item) => {
  selectedItem.value = item
  if (!mapInstance) return
  mapInstance.setCenter([Number(item.lon), Number(item.lat)])
  mapInstance.setZoom(item.item_type === 'sight' ? 11 : 13)
  await renderMap()
}

const renderMap = async () => {
  mapError.value = ''
  clearMap()

  if (!mapContainer.value) {
    mapError.value = '联动地图容器未挂载成功。'
    return
  }
  if (!amapKey) return

  const AMap = await loadAmap()
  if (!AMap) return

  const markers = [...sights.value, ...foods.value].filter(item => item?.lat && item?.lon)
  if (!markers.length) {
    mapError.value = '当前筛选条件下没有可展示的景点或美食点位。'
    return
  }

  const centerSource = selectedItem.value || markers[0]
  mapInstance = new AMap.Map(mapContainer.value, {
    zoom: 5,
    center: [Number(centerSource.lon), Number(centerSource.lat)],
    mapStyle: 'amap://styles/whitesmoke'
  })
  mapInstance.addControl(new AMap.Scale())
  mapInstance.addControl(new AMap.ToolBar({ position: 'RB' }))

  const infoWindow = new AMap.InfoWindow({ offset: new AMap.Pixel(0, -24) })

  mapMarkers = markers.map(item => {
    const isSelected = selectedItem.value
      ? selectedItem.value.item_id === item.item_id && selectedItem.value.item_type === item.item_type
      : false

    const marker = new AMap.Marker({
      position: [Number(item.lon), Number(item.lat)],
      title: item.name,
      offset: new AMap.Pixel(isSelected ? -15 : -11, isSelected ? -15 : -11),
      content: createMarkerHtml(item.item_type, isSelected)
    })

    marker.setMap(mapInstance)
    marker.on('click', () => {
      selectedItem.value = item
      infoWindow.setContent(`
        <div style="min-width:220px; line-height:1.7;">
          <div style="font-weight:700; margin-bottom:6px;">${item.name}</div>
          <div>类型：${item.item_type === 'sight' ? '景点' : '美食'}</div>
          <div>城市：${item.city_name || '待补充'}</div>
          <div>评分：${item.score ? Number(item.score).toFixed(1) : '暂无'}</div>
          <div>评论：${Number(item.comment_count || 0).toLocaleString('zh-CN')}</div>
        </div>
      `)
      infoWindow.open(mapInstance, marker.getPosition())
      renderMap()
    })
    return marker
  })

  mapInstance.setFitView(mapMarkers, false, [80, 60, 80, 60])
  mapStatus.value = `联动地图加载完成，共渲染 ${markers.length} 个点位。`
}

const fetchMapData = async () => {
  const res = await axios.get('http://127.0.0.1:8000/api/map/data/', {
    params: {
      city: selectedCity.value || undefined,
      type: selectedType.value,
      limit: 240
    }
  })

  sights.value = (res.data?.sights || []).map(item => ({ ...item, item_type: 'sight' }))
  foods.value = (res.data?.foods || []).map(item => ({ ...item, item_type: 'food' }))
  cityOptions.value = res.data?.cities || []

  const allItems = [...sights.value, ...foods.value]
  if (!selectedItem.value || !allItems.some(item => item.item_id === selectedItem.value.item_id && item.item_type === selectedItem.value.item_type)) {
    selectedItem.value = allItems[0] || null
  }

  await renderMap()
}

watch([selectedCity, selectedType], () => {
  fetchMapData()
})

onMounted(() => {
  fetchMapData()
})

onBeforeUnmount(() => {
  clearMap()
})
</script>

<style scoped>
.linkage-page {
  min-height: calc(100vh - 60px);
  background: #f3f6fb;
  padding: 24px;
}

.linkage-shell {
  display: grid;
  grid-template-columns: 360px 1fr;
  gap: 22px;
  align-items: stretch;
}

.linkage-panel,
.map-stage {
  background: #fff;
  border-radius: 22px;
  box-shadow: 0 18px 36px rgba(15, 23, 42, 0.06);
}

.linkage-panel {
  padding: 24px;
}

.panel-kicker {
  display: inline-block;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: #2563eb;
  margin-bottom: 10px;
}

.linkage-panel h2 {
  margin: 0 0 10px;
  color: #111827;
  font-size: 32px;
}

.panel-desc {
  margin: 0 0 18px;
  color: #64748b;
  line-height: 1.8;
}

.legend-box {
  display: flex;
  gap: 16px;
  padding: 14px 16px;
  border-radius: 16px;
  background: #f8fafc;
  margin-bottom: 18px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #334155;
  font-weight: 600;
}

.legend-dot {
  width: 14px;
  height: 14px;
  border-radius: 50%;
}

.legend-dot.sight {
  background: #22c55e;
}

.legend-dot.food {
  background: #f59e0b;
}

.filter-stack {
  display: grid;
  gap: 12px;
  margin-bottom: 18px;
}

.mini-stats {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 18px;
}

.mini-stat {
  background: #f8fafc;
  border-radius: 16px;
  padding: 14px;
}

.mini-stat span {
  display: block;
  color: #64748b;
  font-size: 12px;
  margin-bottom: 8px;
}

.mini-stat strong {
  color: #111827;
  font-size: 26px;
}

.selection-card {
  padding: 18px;
  border-radius: 18px;
  background: linear-gradient(135deg, #eff6ff, #f8fafc);
  border: 1px solid #dbeafe;
  margin-bottom: 18px;
}

.selection-kicker {
  display: inline-block;
  font-size: 12px;
  color: #2563eb;
  margin-bottom: 8px;
}

.selection-card h3 {
  margin: 0 0 6px;
  font-size: 22px;
  color: #111827;
}

.selection-card p {
  margin: 0 0 10px;
  color: #64748b;
}

.selection-meta {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
  color: #475569;
  margin-bottom: 14px;
  font-size: 13px;
}

.hot-title {
  font-size: 15px;
  font-weight: 700;
  color: #111827;
  margin-bottom: 10px;
}

.hot-row {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 0;
  border-bottom: 1px solid #eef2f7;
  cursor: pointer;
}

.hot-badge {
  width: 26px;
  height: 26px;
  border-radius: 50%;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 12px;
  font-weight: 700;
}

.hot-badge.sight {
  background: #22c55e;
}

.hot-badge.food {
  background: #f59e0b;
}

.hot-body {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
  overflow: hidden;
}

.hot-body strong {
  color: #111827;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.hot-body span {
  color: #64748b;
  font-size: 12px;
}

.hot-score {
  color: #f59e0b;
  font-weight: 700;
}

.map-stage {
  padding: 24px;
}

.map-header {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
  margin-bottom: 16px;
}

.map-header h3 {
  margin: 0 0 6px;
  font-size: 28px;
  color: #111827;
}

.map-header p {
  margin: 0;
  color: #64748b;
}

.map-alert {
  margin-bottom: 16px;
}

.linkage-map {
  width: 100%;
  height: calc(100vh - 170px);
  min-height: 640px;
  border-radius: 18px;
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

@media (max-width: 1200px) {
  .linkage-shell {
    grid-template-columns: 1fr;
  }

  .linkage-map {
    height: 70vh;
    min-height: 520px;
  }
}
</style>
