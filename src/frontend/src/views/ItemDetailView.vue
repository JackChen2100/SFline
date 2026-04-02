<template>
  <div class="detail-container">
    <div class="header-bar">
      <el-page-header @back="goBack" :content="item.name || '物品详情'" />
    </div>

    <div v-if="loading" class="loading-box">
      <el-skeleton :rows="6" animated />
    </div>

    <div v-else class="content-box">
      <el-card shadow="never" class="info-card">
        <el-row :gutter="36">
          <el-col :span="10">
            <el-image :src="item.main_image" fit="cover" class="main-image">
              <template #error><div class="image-slot">暂无图片</div></template>
            </el-image>
          </el-col>
          <el-col :span="14">
            <div class="title-row">
              <h1 class="title">{{ item.name }}</h1>
              <el-tag :type="item.item_type === 'sight' ? 'success' : 'warning'" effect="dark">
                {{ item.item_type === 'sight' ? '景点' : '美食' }}
              </el-tag>
            </div>

            <div class="tag-list">
              <el-tag v-if="item.city_name" effect="plain">{{ item.city_name }}</el-tag>
              <el-tag v-for="tag in displayTags" :key="tag" effect="plain" class="tag-item">{{ tag }}</el-tag>
            </div>

            <div class="summary-grid">
              <div class="summary-item">
                <span class="summary-label">真实评分</span>
                <strong class="summary-value highlight">{{ formatScore(item.score) }}</strong>
              </div>
              <div class="summary-item">
                <span class="summary-label">评论总量</span>
                <strong class="summary-value">{{ formatCount(reviewSummary.review_count || item.comment_count) }}</strong>
              </div>
              <div class="summary-item" v-if="item.price">
                <span class="summary-label">{{ item.item_type === 'food' ? '人均价格' : '参考价格' }}</span>
                <strong class="summary-value price">¥{{ Number(item.price).toFixed(0) }}</strong>
              </div>
              <div class="summary-item">
                <span class="summary-label">最近更新</span>
                <strong class="summary-value">{{ formatTime(reviewSummary.latest_review_time) }}</strong>
              </div>
            </div>

            <div class="meta-info">
              <div class="meta-item">
                <span class="label">地址</span>
                <span class="value">{{ item.address || '暂无地址' }}</span>
              </div>
              <div class="meta-item" v-if="item.open_time">
                <span class="label">时间</span>
                <span class="value">{{ item.open_time }}</span>
              </div>
              <div class="meta-item" v-if="item.signature_dishes && item.item_type === 'food'">
                <span class="label">招牌</span>
                <span class="value">{{ item.signature_dishes }}</span>
              </div>
            </div>

            <div class="intro">
              <h3>简介</h3>
              <p>{{ item.intro || '暂无简介' }}</p>
            </div>

            <div class="actions">
              <el-button type="primary" size="large" @click="handleFavorite" :loading="favLoading">
                {{ isFavorited ? '取消收藏' : '加入收藏' }}
              </el-button>
            </div>
          </el-col>
        </el-row>
      </el-card>

      <section class="section-card">
        <div class="section-header">
          <div>
            <h3>{{ item.item_type === 'sight' ? '真地图周边美食联动' : '店铺位置与周边环境' }}</h3>
            <p>
              <template v-if="item.item_type === 'sight'">
                以景点为中心展示附近餐厅，支持点击地图点位和下方卡片联动跳转。
              </template>
              <template v-else>
                用真实地图展示当前餐厅位置，后面可以继续扩展周边景点和路线能力。
              </template>
            </p>
          </div>
          <el-tag v-if="mappingUpdateTime" effect="plain">LBS 更新时间 {{ formatTime(mappingUpdateTime) }}</el-tag>
        </div>

        <el-alert
          v-if="!amapKey"
          type="warning"
          show-icon
          :closable="false"
          title="未配置高德地图 Key，真实地图区域暂时无法加载。"
          description="在前端环境变量中补充 VITE_AMAP_KEY 和可选的 VITE_AMAP_SECURITY_CODE 后，这里会切换为真实地图。"
          class="map-alert"
        />

        <div ref="mapContainer" class="real-map"></div>
        <div class="map-debug" :class="{ error: !!mapError }">
          {{ mapError || mapStatus }}
        </div>

        <el-row v-if="item.item_type === 'sight' && nearbyFoods.length" :gutter="18" class="nearby-list">
          <el-col :span="8" v-for="food in nearbyFoods.slice(0, 9)" :key="food.id" class="nearby-card-col">
            <el-card shadow="hover" class="nearby-card" @click="goDetail(food.id, 'food')">
              <div class="nearby-image">
                <el-image :src="food.main_image || defaultFoodImage" fit="cover">
                  <template #error><div class="image-slot">暂无图片</div></template>
                </el-image>
                <span class="distance-badge">{{ formatDistance(food.distance_km) }}</span>
              </div>
              <div class="nearby-body">
                <div class="nearby-name">{{ food.name }}</div>
                <div class="nearby-meta">
                  <span>{{ food.food_type || '美食' }}</span>
                  <span>评分 {{ formatScore(food.score) }}</span>
                </div>
                <div class="nearby-meta">
                  <span>人均 {{ food.price ? `¥${Number(food.price).toFixed(0)}` : '暂无' }}</span>
                  <span>{{ food.address || item.city_name || '城市待补充' }}</span>
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>

        <el-empty
          v-else-if="item.item_type === 'sight'"
          description="当前景点还没有可用的周边餐厅映射数据。"
        />
      </section>

      <section class="section-card">
        <div class="section-header">
          <div>
            <h3>评论与游客反馈</h3>
            <p>平台爬取评论和用户评论会在这里汇总展示，方便你做体验判断。</p>
          </div>
          <el-radio-group v-model="reviewSource" size="small" @change="handleReviewFilterChange">
            <el-radio-button label="all">全部</el-radio-button>
            <el-radio-button label="crawler">平台评论</el-radio-button>
            <el-radio-button label="user">用户评论</el-radio-button>
          </el-radio-group>
        </div>

        <div class="review-summary-grid">
          <div class="review-summary-item">
            <span>评论总数</span>
            <strong>{{ formatCount(reviewSummary.review_count) }}</strong>
          </div>
          <div class="review-summary-item">
            <span>平均评分</span>
            <strong class="highlight">{{ formatScore(reviewSummary.avg_rating) }}</strong>
          </div>
          <div class="review-summary-item">
            <span>带图评论</span>
            <strong>{{ formatCount(reviewSummary.image_review_count) }}</strong>
          </div>
          <div class="review-summary-item">
            <span>最近评论</span>
            <strong>{{ formatTime(reviewSummary.latest_review_time) }}</strong>
          </div>
        </div>

        <div v-if="hotKeywords.length" class="keyword-row">
          <el-tag v-for="keyword in hotKeywords" :key="keyword.name || keyword" effect="plain" class="keyword-tag">
            {{ keyword.name || keyword }}
            <span v-if="keyword.value"> · {{ keyword.value }}</span>
          </el-tag>
        </div>

        <div v-if="highlightComments.length" class="bubble-section">
          <div class="bubble-title">精选短评</div>
          <div class="bubble-wall">
            <div
              v-for="bubble in highlightComments.slice(0, 10)"
              :key="bubble.id || `${bubble.user_id}-${bubble.publish_time}`"
              class="comment-bubble"
            >
              <div class="bubble-header">
                <span class="bubble-user">{{ bubble.user_nick || bubble.user_id || '匿名用户' }}</span>
                <span class="bubble-rating">{{ formatScore(bubble.rating) }}</span>
              </div>
              <div class="bubble-content">{{ bubble.content }}</div>
            </div>
          </div>
        </div>

        <el-card shadow="never" class="composer-card">
          <div class="composer-title">写下你的评价</div>
          <div class="composer-row">
            <el-rate v-model="reviewForm.rating" :max="5" allow-half />
            <span class="composer-tip">支持景点和美食两类评论</span>
          </div>
          <el-input
            v-model="reviewForm.content"
            type="textarea"
            :rows="4"
            maxlength="500"
            show-word-limit
            placeholder="写一点真实体验，比如交通、景色、口味、服务或避坑建议。"
          />
          <div class="composer-actions">
            <el-button type="primary" :loading="submitLoading" @click="submitReview">发布评论</el-button>
          </div>
        </el-card>

        <div class="review-toolbar">
          <el-select v-model="reviewSort" size="small" style="width: 140px" @change="handleReviewFilterChange">
            <el-option label="最新优先" value="latest" />
            <el-option label="评分优先" value="rating" />
          </el-select>
        </div>

        <div v-loading="reviewLoading" class="review-list">
          <div
            v-for="review in reviewList"
            :key="`${review.source}-${review.id}`"
            class="review-item"
          >
            <div class="review-avatar">
              <el-avatar :src="review.user_image">{{ (review.user_nick || review.user_id || '匿').slice(0, 1) }}</el-avatar>
            </div>
            <div class="review-body">
              <div class="review-head">
                <div class="review-user">
                  <strong>{{ review.user_nick || review.user_id || '匿名用户' }}</strong>
                  <el-tag size="small" :type="review.source === 'crawler' ? 'success' : 'primary'" effect="plain">
                    {{ review.source === 'crawler' ? '平台评论' : '用户评论' }}
                  </el-tag>
                </div>
                <div class="review-extra">
                  <span>{{ formatScore(review.rating) }}</span>
                  <span>{{ formatTime(review.publish_time) }}</span>
                </div>
              </div>
              <p class="review-content">{{ review.content }}</p>
              <div v-if="review.image_urls?.length" class="review-images">
                <el-image
                  v-for="image in review.image_urls.slice(0, 4)"
                  :key="image"
                  :src="image"
                  fit="cover"
                  class="review-image"
                  preview-teleported
                  :preview-src-list="review.image_urls"
                />
              </div>
              <div v-if="review.source === 'user' && review.user_id === currentUserId" class="review-actions">
                <el-button type="danger" link @click="deleteReview(review.id)">删除</el-button>
              </div>
            </div>
          </div>

          <el-empty v-if="!reviewLoading && !reviewList.length" description="当前筛选条件下还没有评论。" />
        </div>

        <div class="pagination-row">
          <el-pagination
            background
            layout="prev, pager, next"
            :current-page="reviewPage"
            :page-size="reviewPageSize"
            :total="reviewTotal"
            @current-change="handlePageChange"
          />
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()

const loading = ref(true)
const favLoading = ref(false)
const submitLoading = ref(false)
const reviewLoading = ref(false)

const item = ref({})
const isFavorited = ref(false)
const mapContainer = ref(null)
const nearbyFoods = ref([])
const mappingUpdateTime = ref('')

const reviewSummary = ref({})
const highlightComments = ref([])
const hotKeywords = ref([])
const reviewList = ref([])
const reviewPage = ref(1)
const reviewPageSize = ref(6)
const reviewTotal = ref(0)
const reviewSource = ref('all')
const reviewSort = ref('latest')

const reviewForm = ref({
  rating: 5,
  content: ''
})

const defaultFoodImage = 'https://dimg04.c-ctrip.com/images/0100w120009p14qm64F34.jpg'
const currentUserId = (localStorage.getItem('sf_user_id') || '').trim()
const amapKey = import.meta.env.VITE_AMAP_KEY
const amapSecurityCode = import.meta.env.VITE_AMAP_SECURITY_CODE

let amapLoader = null
let mapInstance = null
let mapMarkers = []
const mapStatus = ref('地图模块待初始化')
const mapError = ref('')

const createMarkerHtml = (type, selected = false) => {
  const color = type === 'sight' ? '#22c55e' : '#f59e0b'
  const halo = type === 'sight' ? 'rgba(34,197,94,0.26)' : 'rgba(245,158,11,0.26)'
  const size = selected ? 28 : 22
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

const displayTags = computed(() => {
  const tags = String(item.value.tags || '')
    .split(',')
    .map(tag => tag.trim())
    .filter(Boolean)
  return tags.slice(0, 3)
})

const goBack = () => {
  router.back()
}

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

const formatDistance = (value) => {
  const numeric = Number(value)
  if (!Number.isFinite(numeric) || numeric <= 0) return '距离待补充'
  return `${numeric.toFixed(2)}km`
}

const formatTime = (value) => {
  if (!value) return '暂无'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return '暂无'
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit'
  })
}

const normalizeKeywords = (keywords) => {
  if (!Array.isArray(keywords)) return []
  return keywords
    .map(keyword => {
      if (typeof keyword === 'string') return { name: keyword }
      if (keyword && typeof keyword === 'object') return keyword
      return null
    })
    .filter(Boolean)
    .slice(0, 8)
}

const loadAmap = () => {
  if (!amapKey) {
    mapError.value = '未读取到 VITE_AMAP_KEY，请检查 .env.development.local 或 PowerShell 环境变量。'
    return Promise.resolve(null)
  }
  if (window.AMap) return Promise.resolve(window.AMap)
  if (amapLoader) return amapLoader

  amapLoader = new Promise((resolve, reject) => {
    mapStatus.value = `正在加载高德 JS SDK，当前 Key 片段：${String(amapKey).slice(0, 6)}...`
    if (amapSecurityCode) {
      window._AMapSecurityConfig = { securityJsCode: amapSecurityCode }
    }
    const oldScript = document.getElementById('sf-amap-sdk')
    if (oldScript) {
      oldScript.remove()
    }
    const script = document.createElement('script')
    script.id = 'sf-amap-sdk'
    script.src = `https://webapi.amap.com/maps?v=2.0&key=${amapKey}&plugin=AMap.Scale,AMap.ToolBar`
    script.async = true
    script.onload = () => {
      mapStatus.value = '高德 JS SDK 加载成功，正在初始化地图。'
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

const renderRealMap = async (payload) => {
  clearMap()
  mapError.value = ''
  if (!payload) {
    mapError.value = '地图接口未返回有效数据。'
    return
  }
  if (!mapContainer.value) {
    mapError.value = '地图容器未挂载成功。'
    return
  }
  if (!amapKey) return

  try {
    const AMap = await loadAmap()
    if (!AMap) return

    const validMarkers = (payload.markers || []).filter(marker => marker?.lat && marker?.lon)
    if (!validMarkers.length) {
      mapError.value = '当前条目缺少可用经纬度，无法绘制真实地图。'
      return
    }

    const centerMarker = validMarkers[0]
    mapInstance = new AMap.Map(mapContainer.value, {
      zoom: payload.item?.item_type === 'sight' ? 13 : 15,
      center: [Number(centerMarker.lon), Number(centerMarker.lat)],
      mapStyle: 'amap://styles/whitesmoke'
    })

    mapInstance.addControl(new AMap.Scale())
    mapInstance.addControl(new AMap.ToolBar({ position: 'RB' }))

    const infoWindow = new AMap.InfoWindow({ offset: new AMap.Pixel(0, -24) })

    mapMarkers = validMarkers.map(marker => {
      const mapMarker = new AMap.Marker({
        position: [Number(marker.lon), Number(marker.lat)],
        title: marker.name,
        offset: new AMap.Pixel(marker.item_type === 'sight' ? -14 : -11, marker.item_type === 'sight' ? -14 : -11),
        content: createMarkerHtml(marker.item_type, marker.item_type === 'sight'),
        label: {
          content: `<div class="amap-marker-label">${marker.name}</div>`,
          direction: 'top'
        }
      })

      mapMarker.setMap(mapInstance)
      mapMarker.on('click', () => {
        infoWindow.setContent(`
          <div style="min-width: 220px; line-height: 1.7;">
            <div style="font-weight: 700; font-size: 15px; margin-bottom: 6px;">${marker.name}</div>
            <div>类型：${marker.item_type === 'sight' ? '景点' : '美食'}</div>
            <div>评分：${marker.score ? Number(marker.score).toFixed(1) : '暂无'}</div>
            ${marker.distance_km ? `<div>距离：${Number(marker.distance_km).toFixed(2)}km</div>` : ''}
            ${marker.price ? `<div>人均：¥${Number(marker.price).toFixed(0)}</div>` : ''}
            ${marker.food_type ? `<div>菜系：${marker.food_type}</div>` : ''}
          </div>
        `)
        infoWindow.open(mapInstance, mapMarker.getPosition())

        if (marker.item_type === 'food' && item.value.item_type === 'sight') {
          const selected = nearbyFoods.value.find(food => food.id === marker.id)
          if (selected) {
            const listIndex = nearbyFoods.value.findIndex(food => food.id === marker.id)
            if (listIndex > 0) {
              nearbyFoods.value = [
                selected,
                ...nearbyFoods.value.filter(food => food.id !== marker.id)
              ]
            }
          }
        }
      })

      return mapMarker
    })

    mapInstance.setFitView(mapMarkers, false, [80, 60, 80, 60])
    mapStatus.value = `地图加载完成，共渲染 ${validMarkers.length} 个点位。`
  } catch (error) {
    console.error(error)
    amapLoader = null
    mapError.value = `地图初始化失败：${error?.message || '未知错误'}`
  }
}

const resolveTarget = () => {
  const itemId = String(route.params.id || '').trim()
  const itemType = String(route.params.type || item.value.item_type || '').trim()
  return { itemId, itemType }
}

const fetchItemDetail = async () => {
  const { itemId } = resolveTarget()
  if (!itemId) {
    throw new Error('missing-item-id')
  }

  const res = await axios.get(`http://127.0.0.1:8000/api/items/${itemId}/`)
  item.value = res.data

  if (!route.params.type && res.data?.item_type) {
    router.replace({
      name: 'item-detail',
      params: { id: itemId, type: res.data.item_type }
    })
  }

  return {
    itemId,
    itemType: String(res.data?.item_type || route.params.type || '').trim()
  }
}

const fetchFavoriteState = async () => {
  if (!currentUserId) {
    isFavorited.value = false
    return
  }
  const res = await axios.get('http://127.0.0.1:8000/api/favorites/', {
    params: { user_id: currentUserId }
  })
  isFavorited.value = Array.isArray(res.data)
    ? res.data.some(favorite => String(favorite.item_id) === String(item.value.item_id))
    : false
}

const fetchMapPayload = async (target) => {
  const itemId = target?.itemId || resolveTarget().itemId
  const itemType = target?.itemType || resolveTarget().itemType
  if (!itemId || !itemType) return

  const res = await axios.get(`http://127.0.0.1:8000/api/map/item/${itemType}/${itemId}/`)
  const payload = res.data

  if (itemType === 'sight') {
    nearbyFoods.value = (payload.markers || [])
      .filter(marker => marker.item_type === 'food')
      .sort((a, b) => Number(a.distance_km || 0) - Number(b.distance_km || 0))
    mappingUpdateTime.value = payload.mapping_update_time || ''
  } else {
    nearbyFoods.value = []
    mappingUpdateTime.value = ''
  }

  await nextTick()
  await renderRealMap(payload)
}

const fetchReviewSummary = async (target) => {
  const itemId = target?.itemId || resolveTarget().itemId
  const itemType = target?.itemType || resolveTarget().itemType
  if (!itemId || !itemType) return

  const res = await axios.get(`http://127.0.0.1:8000/api/reviews/${itemType}/${itemId}/summary/`)
  reviewSummary.value = res.data || {}
  hotKeywords.value = normalizeKeywords(res.data?.keyword_json)
}

const fetchReviewHighlights = async (target) => {
  const itemId = target?.itemId || resolveTarget().itemId
  const itemType = target?.itemType || resolveTarget().itemType
  if (!itemId || !itemType) return

  const res = await axios.get(`http://127.0.0.1:8000/api/reviews/${itemType}/${itemId}/highlights/`)
  highlightComments.value = Array.isArray(res.data?.bubble_comments) ? res.data.bubble_comments : []
  if (!hotKeywords.value.length) {
    hotKeywords.value = normalizeKeywords(res.data?.hot_keywords)
  }
}

const fetchReviewList = async (target) => {
  const itemId = target?.itemId || resolveTarget().itemId
  const itemType = target?.itemType || resolveTarget().itemType
  if (!itemId || !itemType) {
    reviewList.value = []
    reviewTotal.value = 0
    return
  }

  reviewLoading.value = true
  try {
    const res = await axios.get(`http://127.0.0.1:8000/api/reviews/${itemType}/${itemId}/`, {
      params: {
        page: reviewPage.value,
        page_size: reviewPageSize.value,
        source: reviewSource.value,
        sort: reviewSort.value
      }
    })
    reviewList.value = res.data?.results || []
    reviewTotal.value = Number(res.data?.count || 0)
  } finally {
    reviewLoading.value = false
  }
}

const handleFavorite = async () => {
  if (!currentUserId) {
    ElMessage.warning('请先登录后再收藏。')
    return
  }

  favLoading.value = true
  try {
    if (isFavorited.value) {
      await axios.delete('http://127.0.0.1:8000/api/favorites/', {
        params: {
          user_id: currentUserId,
          item_id: item.value.item_id
        }
      })
      ElMessage.success('已取消收藏')
      isFavorited.value = false
    } else {
      await axios.post('http://127.0.0.1:8000/api/favorites/', {
        user_id: currentUserId,
        item_id: item.value.item_id,
        item_type: item.value.item_type
      })
      ElMessage.success('收藏成功')
      isFavorited.value = true
    }
  } catch (error) {
    console.error(error)
    ElMessage.error('收藏操作失败，请稍后重试')
  } finally {
    favLoading.value = false
  }
}

const submitReview = async () => {
  if (!currentUserId) {
    ElMessage.warning('请先登录后再发表评论。')
    return
  }
  if (!reviewForm.value.content.trim()) {
    ElMessage.warning('评论内容不能为空。')
    return
  }

  submitLoading.value = true
  try {
    await axios.post('http://127.0.0.1:8000/api/reviews/', {
      user_id: currentUserId,
      item_id: item.value.item_id,
      item_type: item.value.item_type,
      rating: reviewForm.value.rating,
      content: reviewForm.value.content.trim()
    })
    reviewForm.value.content = ''
    reviewForm.value.rating = 5
    reviewPage.value = 1
    ElMessage.success('评论已发布')
    await Promise.all([
      fetchReviewSummary(),
      fetchReviewHighlights(),
      fetchReviewList()
    ])
  } catch (error) {
    console.error(error)
    ElMessage.error('评论发布失败，请稍后重试')
  } finally {
    submitLoading.value = false
  }
}

const deleteReview = async (reviewId) => {
  try {
    await axios.delete(`http://127.0.0.1:8000/api/reviews/${reviewId}/`, {
      params: { user_id: currentUserId }
    })
    ElMessage.success('评论已删除')
    await Promise.all([
      fetchReviewSummary(),
      fetchReviewHighlights(),
      fetchReviewList()
    ])
  } catch (error) {
    console.error(error)
    ElMessage.error('删除失败，请稍后重试')
  }
}

const handleReviewFilterChange = () => {
  reviewPage.value = 1
  fetchReviewList()
}

const handlePageChange = (page) => {
  reviewPage.value = page
  fetchReviewList()
}

const loadPage = async () => {
  loading.value = true
  reviewPage.value = 1
  mapError.value = ''
  mapStatus.value = '地图模块待初始化'
  clearMap()
  try {
    const target = await fetchItemDetail()
    await Promise.all([
      fetchFavoriteState(),
      fetchReviewSummary(target),
      fetchReviewHighlights(target),
      fetchReviewList(target)
    ])
    loading.value = false
    await nextTick()
    await fetchMapPayload(target)
  } catch (error) {
    console.error(error)
    ElMessage.error('详情数据加载失败')
  } finally {
    loading.value = false
  }
}

const goDetail = (id, type) => {
  router.push({ name: 'item-detail', params: { id, type } })
}

watch(
  () => route.fullPath,
  () => {
    loadPage()
  }
)

onMounted(() => {
  loadPage()
})

onBeforeUnmount(() => {
  clearMap()
})
</script>

<style scoped>
.detail-container {
  background: #f3f6fb;
  min-height: 100vh;
  padding-bottom: 40px;
}

.header-bar {
  background: #fff;
  padding: 16px 32px;
  box-shadow: 0 10px 30px rgba(15, 23, 42, 0.04);
  margin-bottom: 20px;
}

.content-box {
  max-width: 1260px;
  margin: 0 auto;
  padding: 0 20px;
}

.info-card,
.section-card {
  border-radius: 18px;
  border: none;
  margin-bottom: 24px;
  box-shadow: 0 16px 34px rgba(15, 23, 42, 0.06);
}

.section-card {
  background: #fff;
  padding: 24px;
}

.main-image {
  width: 100%;
  height: 420px;
  border-radius: 14px;
  background: #eef2f7;
}

.title-row {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 14px;
}

.title {
  margin: 0;
  font-size: 34px;
  color: #111827;
}

.tag-list {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 20px;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
  margin-bottom: 24px;
}

.summary-item {
  background: #f8fafc;
  border-radius: 14px;
  padding: 14px 16px;
}

.summary-label {
  display: block;
  color: #64748b;
  font-size: 13px;
  margin-bottom: 8px;
}

.summary-value {
  color: #0f172a;
  font-size: 20px;
  font-weight: 700;
}

.summary-value.highlight {
  color: #f59e0b;
}

.summary-value.price {
  color: #ef4444;
}

.meta-info {
  margin-bottom: 20px;
}

.meta-item {
  display: flex;
  margin-bottom: 10px;
  line-height: 1.7;
}

.label {
  width: 64px;
  color: #64748b;
  font-weight: 600;
}

.value {
  color: #334155;
  flex: 1;
}

.intro {
  color: #475569;
  line-height: 1.8;
}

.intro h3 {
  margin-bottom: 10px;
  color: #111827;
}

.actions {
  margin-top: 24px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
  margin-bottom: 18px;
}

.section-header h3 {
  margin: 0 0 6px;
  color: #111827;
  font-size: 24px;
}

.section-header p {
  margin: 0;
  color: #64748b;
}

.map-alert {
  margin-bottom: 16px;
}

.real-map {
  width: 100%;
  height: 460px;
  border-radius: 16px;
  overflow: hidden;
  background: linear-gradient(135deg, #f8fafc, #eef2ff);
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

.nearby-list {
  margin-top: 20px;
}

.nearby-card-col {
  margin-bottom: 18px;
}

.nearby-card {
  border-radius: 16px;
  border: none;
  overflow: hidden;
  cursor: pointer;
}

.nearby-image {
  position: relative;
  height: 170px;
  background: #eef2f7;
}

.nearby-image :deep(.el-image) {
  width: 100%;
  height: 100%;
}

.distance-badge {
  position: absolute;
  right: 12px;
  bottom: 12px;
  background: rgba(15, 23, 42, 0.75);
  color: #fff;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 12px;
}

.nearby-body {
  padding: 14px;
}

.nearby-name {
  font-size: 16px;
  font-weight: 700;
  color: #111827;
  margin-bottom: 10px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.nearby-meta {
  display: flex;
  justify-content: space-between;
  gap: 8px;
  font-size: 13px;
  color: #64748b;
  margin-bottom: 6px;
}

.review-summary-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 18px;
}

.review-summary-item {
  background: #f8fafc;
  border-radius: 14px;
  padding: 16px;
}

.review-summary-item span {
  display: block;
  font-size: 13px;
  color: #64748b;
  margin-bottom: 10px;
}

.review-summary-item strong {
  font-size: 22px;
  color: #0f172a;
}

.review-summary-item .highlight {
  color: #f59e0b;
}

.keyword-row {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 18px;
}

.keyword-tag {
  margin-right: 0;
}

.bubble-section {
  margin-bottom: 20px;
}

.bubble-title {
  font-size: 16px;
  font-weight: 700;
  color: #111827;
  margin-bottom: 12px;
}

.bubble-wall {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.comment-bubble {
  width: calc(33.333% - 8px);
  min-height: 120px;
  border-radius: 18px;
  padding: 16px;
  background: linear-gradient(135deg, #fff7ed, #fffbeb);
  border: 1px solid #fde68a;
  box-shadow: 0 10px 24px rgba(245, 158, 11, 0.08);
}

.bubble-header {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  font-size: 13px;
  margin-bottom: 10px;
}

.bubble-user {
  color: #92400e;
  font-weight: 700;
}

.bubble-rating {
  color: #b45309;
  font-weight: 700;
}

.bubble-content {
  color: #7c2d12;
  line-height: 1.7;
  font-size: 13px;
}

.composer-card {
  border-radius: 16px;
  margin-bottom: 20px;
  background: #fcfdff;
}

.composer-title {
  font-size: 18px;
  font-weight: 700;
  color: #111827;
  margin-bottom: 14px;
}

.composer-row {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-bottom: 14px;
}

.composer-tip {
  color: #64748b;
  font-size: 13px;
}

.composer-actions {
  margin-top: 14px;
  display: flex;
  justify-content: flex-end;
}

.review-toolbar {
  display: flex;
  justify-content: flex-end;
  margin-bottom: 14px;
}

.review-item {
  display: flex;
  gap: 14px;
  padding: 18px 0;
  border-bottom: 1px solid #e5e7eb;
}

.review-avatar {
  flex-shrink: 0;
}

.review-body {
  flex: 1;
}

.review-head {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: center;
  margin-bottom: 8px;
}

.review-user {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.review-extra {
  display: flex;
  align-items: center;
  gap: 14px;
  color: #64748b;
  font-size: 13px;
}

.review-content {
  margin: 0 0 12px;
  color: #334155;
  line-height: 1.8;
}

.review-images {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.review-image {
  width: 88px;
  height: 88px;
  border-radius: 12px;
  overflow: hidden;
}

.review-actions {
  margin-top: 8px;
}

.pagination-row {
  display: flex;
  justify-content: center;
  margin-top: 18px;
}

@media (max-width: 992px) {
  .summary-grid,
  .review-summary-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .comment-bubble {
    width: calc(50% - 6px);
  }
}
</style>
