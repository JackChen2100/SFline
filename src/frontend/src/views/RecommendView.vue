<template>
  <div class="recommend-container">
    <div class="page-header">
      <div>
        <h2>个性化推荐中心</h2>
        <p>把真实评分和 ALS 模型匹配度分开展示，推荐理由会更清楚。</p>
      </div>
      <el-tag type="warning" effect="plain">ALS 协同过滤</el-tag>
    </div>

    <div v-if="loading" class="loading">
      <el-skeleton :rows="3" animated />
    </div>

    <div v-else-if="list.length === 0" class="empty">
      <el-empty description="暂无推荐数据，当前账号还没有可用的个性化结果。" />
    </div>

    <div v-else class="list-content">
      <el-row :gutter="20">
        <el-col :span="6" v-for="item in list" :key="`${item.type}-${item.id}`" class="card-col">
          <el-card
            :body-style="{ padding: '0px' }"
            shadow="hover"
            class="item-card"
            @click="goDetail(item.id, item.type)"
          >
            <div class="image-wrapper">
              <el-image :src="item.image" fit="cover" class="card-image" loading="lazy">
                <template #error><div class="image-slot">暂无图片</div></template>
              </el-image>
              <div class="match-badge">匹配度 {{ formatMatchScore(item.matchScore) }}</div>
              <div class="type-badge" :class="item.type">
                {{ item.type === 'sight' ? '景点' : '美食' }}
              </div>
            </div>
            <div class="card-content">
              <div class="card-title">{{ item.name }}</div>
              <div class="card-subtitle">
                <span>{{ item.cityName || '城市待补充' }}</span>
                <span v-if="item.primaryTag">{{ item.primaryTag }}</span>
              </div>
              <div class="card-metrics">
                <div class="metric">
                  <span class="metric-label">真实评分</span>
                  <span class="metric-value highlight">{{ formatRating(item.realScore) }}</span>
                </div>
                <div class="metric">
                  <span class="metric-label">推荐强度</span>
                  <span class="metric-value">{{ item.matchScore.toFixed(2) }}</span>
                </div>
              </div>
              <div class="recommend-reason">{{ item.reason }}</div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'

const router = useRouter()
const list = ref([])
const loading = ref(false)
const userId = (localStorage.getItem('sf_user_id') || '').trim()

const DEFAULT_SIGHT_IMAGE = 'https://dimg04.c-ctrip.com/images/1lo2612000e6b3m3uD3FC.jpg'
const DEFAULT_FOOD_IMAGE = 'https://dimg04.c-ctrip.com/images/0100w120009p14qm64F34.jpg'

const formatRating = (score) => {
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

const buildReason = (item) => {
  if (item.type === 'sight') {
    return item.primaryTag
      ? `与你偏好的 ${item.primaryTag} 类景点相近`
      : '根据你的景点行为偏好推荐'
  }
  return item.primaryTag
    ? `与你偏好的 ${item.primaryTag} 类美食相近`
    : '根据你的美食行为偏好推荐'
}

const fetchRecommend = async () => {
  if (!userId) return
  loading.value = true
  try {
    const res = await axios.get(`http://127.0.0.1:8000/api/recommend/${userId}/`)
    let sights = res.data.recommend_sights_json
    let foods = res.data.recommend_foods_json

    if (typeof sights === 'string') sights = JSON.parse(sights)
    if (typeof foods === 'string') foods = JSON.parse(foods)

    const rawList = []
    if (Array.isArray(sights)) {
      sights.forEach(sight => {
        rawList.push({
          id: sight.sight_id,
          type: 'sight',
          matchScore: Number(sight.score) || 0
        })
      })
    }

    if (Array.isArray(foods)) {
      foods.forEach(food => {
        rawList.push({
          id: food.food_id || food.shop_id,
          type: 'food',
          matchScore: Number(food.score) || 0
        })
      })
    }

    const detailPromises = rawList.map(item =>
      axios.get(`http://127.0.0.1:8000/api/items/${item.id}/`)
        .then(detail => {
          const data = detail.data
          const primaryTag = (data.tags || '').split(',').map(tag => tag.trim()).find(Boolean)
          return {
            ...item,
            name: data.name,
            image: data.main_image || (item.type === 'sight' ? DEFAULT_SIGHT_IMAGE : DEFAULT_FOOD_IMAGE),
            realScore: Number(data.score) || 0,
            cityName: data.city_name,
            primaryTag,
            reason: buildReason({ ...item, primaryTag })
          }
        })
        .catch(() => ({
          ...item,
          name: `未知物品 ${item.id}`,
          image: item.type === 'sight' ? DEFAULT_SIGHT_IMAGE : DEFAULT_FOOD_IMAGE,
          realScore: 0,
          cityName: '',
          primaryTag: '',
          reason: '推荐明细暂不可用'
        }))
    )

    list.value = await Promise.all(detailPromises)
  } catch (error) {
    console.error(error)
    list.value = []
  } finally {
    loading.value = false
  }
}

const goDetail = (id, type) => {
  router.push({ name: 'item-detail', params: { id, type } })
}

onMounted(() => {
  fetchRecommend()
})
</script>

<style scoped>
.recommend-container {
  padding: 24px;
  background-color: #f3f6fb;
  min-height: 100vh;
  width: 100%;
  box-sizing: border-box;
}

.page-header {
  margin-bottom: 24px;
  background: linear-gradient(135deg, #ffffff, #f8fbff);
  padding: 22px 24px;
  border-radius: 16px;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  box-shadow: 0 12px 30px rgba(15, 23, 42, 0.06);
}

.page-header h2 {
  margin: 0;
  color: #1f2937;
  font-size: 28px;
}

.page-header p {
  color: #6b7280;
  margin: 10px 0 0;
}

.card-col {
  margin-bottom: 20px;
}

.item-card {
  cursor: pointer;
  border-radius: 16px;
  transition: transform 0.28s ease, box-shadow 0.28s ease;
  border: none;
  overflow: hidden;
}

.item-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 20px 36px rgba(15, 23, 42, 0.12);
}

.image-wrapper {
  position: relative;
  height: 180px;
  overflow: hidden;
  background: #eef2f7;
}

.card-image {
  width: 100%;
  height: 100%;
}

.match-badge {
  position: absolute;
  top: 12px;
  right: 12px;
  background: rgba(17, 24, 39, 0.72);
  color: #fef3c7;
  padding: 4px 10px;
  border-radius: 999px;
  font-weight: 600;
  font-size: 12px;
}

.type-badge {
  position: absolute;
  left: 12px;
  top: 12px;
  padding: 4px 10px;
  border-radius: 999px;
  color: #fff;
  font-size: 12px;
  font-weight: 600;
}

.type-badge.sight {
  background: #16a34a;
}

.type-badge.food {
  background: #d97706;
}

.card-content {
  padding: 16px;
}

.card-title {
  font-size: 16px;
  font-weight: 700;
  color: #111827;
  margin-bottom: 8px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.card-subtitle {
  display: flex;
  justify-content: space-between;
  gap: 8px;
  font-size: 12px;
  color: #6b7280;
  margin-bottom: 14px;
}

.card-metrics {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 12px;
}

.metric {
  background: #f8fafc;
  border-radius: 12px;
  padding: 10px 12px;
}

.metric-label {
  display: block;
  font-size: 12px;
  color: #64748b;
  margin-bottom: 4px;
}

.metric-value {
  font-size: 15px;
  color: #0f172a;
  font-weight: 700;
}

.metric-value.highlight {
  color: #f59e0b;
}

.recommend-reason {
  color: #475569;
  font-size: 13px;
  line-height: 1.6;
  min-height: 42px;
}
</style>
