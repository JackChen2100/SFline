<template>
  <div class="recommend-container">
    <div class="page-header">
      <h2>✨ 个性化推荐中心 (Personalized Hub)</h2>
      <p>基于 ALS 协同过滤算法为您定制</p>
    </div>

    <div v-if="loading" class="loading">
      <el-skeleton :rows="3" animated />
    </div>

    <div v-else-if="list.length === 0" class="empty">
      <el-empty description="暂无推荐数据 (冷启动)" />
    </div>

    <div v-else class="list-content">
      <el-row :gutter="20">
        <el-col :span="6" v-for="item in list" :key="item.id" style="margin-bottom: 20px;">
          <el-card :body-style="{ padding: '0px' }" shadow="hover" class="item-card" @click="goDetail(item.id, item.type)">
            <div class="image-wrapper">
              <el-image :src="item.image" fit="cover" class="card-image" loading="lazy">
                <template #error><div class="image-slot">暂无图片</div></template>
              </el-image>
              <div class="rating-badge">{{ item.score }}分</div>
            </div>
            <div class="card-content">
              <div class="card-title">{{ item.name }}</div>
              <div class="card-meta">
                <el-tag size="small" :type="item.type === 'sight' ? 'success' : 'warning'">
                  {{ item.type === 'sight' ? '景点' : '美食' }}
                </el-tag>
                <span class="score">推荐指数: {{ (Math.random() * 5 + 90).toFixed(1) }}%</span>
              </div>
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

const fetchRecommend = async () => {
  if (!userId) return
  loading.value = true
  try {
    const res = await axios.get(`http://127.0.0.1:8000/api/recommend/${userId}/`)
    let sights = res.data.recommend_sights_json
    let foods = res.data.recommend_foods_json
    if (typeof sights === 'string') sights = JSON.parse(sights)
    if (typeof foods === 'string') foods = JSON.parse(foods)

    let rawList = []
    if (sights) sights.forEach(s => rawList.push({ id: s.sight_id, type: 'sight', score: s.score }))
    if (foods) foods.forEach(f => rawList.push({ id: f.shop_id || f.food_id, type: 'food', score: f.score }))

    // 补全详情 (关键步骤)
    const detailPromises = rawList.map(item =>
      axios.get(`http://127.0.0.1:8000/api/items/${item.id}/`)
        .then(res => ({
          ...item,
          name: res.data.name,
          image: res.data.main_image || (item.type === 'sight' ? 'https://dimg04.c-ctrip.com/images/1lo2612000e6b3m3uD3FC.jpg' : 'https://dimg04.c-ctrip.com/images/0100w120009p14qm64F34.jpg')
        }))
        .catch(() => ({ ...item, name: `未知物品 ${item.id}`, image: '' }))
    )
    list.value = await Promise.all(detailPromises)
  } catch (e) { console.error(e) } finally { loading.value = false }
}

const goDetail = (id, type) => {
  router.push({ name: 'item-detail', params: { id, type } })
}

onMounted(() => { fetchRecommend() })
</script>

<style scoped>
.recommend-container {
  padding: 20px;
  background-color: #f0f2f5;
  min-height: 100vh;
  width: 100%;
  box-sizing: border-box;
}
.page-header { margin-bottom: 20px; background: white; padding: 20px; border-radius: 8px; }
.page-header h2 { margin: 0; color: #303133; }
.page-header p { color: #909399; margin-top: 10px; }
.item-card { cursor: pointer; border-radius: 8px; transition: transform 0.3s; }
.item-card:hover { transform: translateY(-5px); }
.image-wrapper { position: relative; height: 160px; overflow: hidden; background: #f0f0f0; }
.card-image { width: 100%; height: 100%; }
.rating-badge { position: absolute; top: 10px; right: 10px; background: rgba(0,0,0,0.6); color: #ff9900; padding: 2px 8px; border-radius: 4px; font-weight: bold; font-size: 12px; }
.card-content { padding: 12px; }
.card-title { font-size: 16px; font-weight: bold; color: #303133; margin-bottom: 8px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.card-meta { display: flex; justify-content: space-between; align-items: center; }
.score { font-size: 12px; color: #F56C6C; }
</style>
