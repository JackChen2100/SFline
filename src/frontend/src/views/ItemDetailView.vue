<template>
  <div class="detail-container">
    <div class="header-bar">
      <el-page-header @back="goBack" :content="item.name || '物品详情'" />
    </div>

    <div v-if="loading" class="loading-box">
      <el-skeleton :rows="5" animated />
    </div>

    <div v-else class="content-box">
      <!-- 1. 基础信息 -->
      <el-card shadow="never" class="info-card">
        <el-row :gutter="40">
          <el-col :span="10">
            <el-image :src="item.main_image" fit="cover" class="main-image">
              <template #error><div class="image-slot">暂无图片</div></template>
            </el-image>
          </el-col>
          <el-col :span="14">
            <h1 class="title">{{ item.name }}</h1>
            <div class="tags">
              <el-tag v-if="item.item_type === 'sight'" type="success" size="large">景点</el-tag>
              <el-tag v-else type="warning" size="large">美食</el-tag>
              <el-tag v-if="item.tags" effect="plain" size="large" style="margin-left: 10px">{{ item.tags }}</el-tag>
            </div>

            <div class="meta-info">
              <div class="meta-item">
                <span class="label">评分</span>
                <span class="value score">{{ item.score }}分</span>
                <span class="sub">({{ item.comment_count }}评论)</span>
              </div>
              <div class="meta-item">
                <span class="label">地址</span>
                <span class="value">{{ item.address || '暂无地址' }}</span>
              </div>
              <div class="meta-item" v-if="item.price">
                <span class="label">价格</span>
                <span class="value price">¥{{ item.price }}</span>
              </div>
              <div class="meta-item" v-if="item.open_time">
                <span class="label">时间</span>
                <span class="value">{{ item.open_time }}</span>
              </div>
            </div>

            <div class="intro">
              <h3>简介</h3>
              <p>{{ item.intro || '暂无简介' }}</p>
            </div>

            <div class="actions">
              <el-button type="primary" icon="Star" size="large" @click="handleFavorite" :loading="favLoading">
                {{ isFavorited ? '已收藏' : '收藏' }}
              </el-button>
            </div>
          </el-col>
        </el-row>
      </el-card>

      <!-- 2. LBS 地图与美食列表 (仅景点显示) -->
      <div v-if="item.item_type === 'sight'" class="map-section">
        <div class="section-title">
          <h3>🗺️ 周边美食推荐 (LBS)</h3>
          <p>为您推荐 3km 内的优质美食，共找到 {{ nearbyFoods.length }} 家</p>
        </div>

        <!-- 地图容器 -->
        <div v-if="nearbyFoods.length > 0" id="map-container" style="width: 100%; height: 500px; border-radius: 12px; overflow: hidden; border: 1px solid #eee; margin-bottom: 10px;"></div>

        <!-- 美食卡片轮播 -->
        <div v-if="nearbyFoods.length > 0" class="food-carousel">
          <el-carousel :interval="3000" type="card" height="260px" autoplay indicator-position="none">
            <el-carousel-item v-for="(food, index) in nearbyFoods.slice(0, 15)" :key="index">
              <div class="food-card-wrapper" @click="goFoodDetail(food.shop_id)">
                <el-card :body-style="{ padding: '0px' }" shadow="hover" class="food-card">
                  <div class="food-image-wrapper">
                    <el-image :src="food.real_image || 'https://dimg04.c-ctrip.com/images/0100w120009p14qm64F34.jpg'" fit="cover" class="food-image" loading="lazy">
                       <template #placeholder><div class="image-slot">加载中...</div></template>
                    </el-image>
                    <div class="food-dist">{{ (food.dist || food.dist_km).toFixed(2) }}km</div>
                  </div>
                  <div class="food-content">
                    <div class="food-name" :title="food.shop_name">{{ food.shop_name }}</div>
                    <div class="food-meta">
                      <el-tag size="small" type="warning">{{ food.food_type || '美食' }}</el-tag>
                      <span class="food-score">{{ food.food_score || food.score }}分</span>
                    </div>
                    <div class="food-price">人均: ¥{{ food.avg_price || '-' }}</div>
                  </div>
                </el-card>
              </div>
            </el-carousel-item>
          </el-carousel>
        </div>

        <el-empty v-else description="暂无周边美食数据" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'
import * as echarts from 'echarts'
import { ElMessage } from 'element-plus'
import { Star } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const loading = ref(true)
const favLoading = ref(false)
const isFavorited = ref(false)
const item = ref({})
const nearbyFoods = ref([])

const goBack = () => { router.back() }

const fetchDetail = async () => {
  try {
    const { id, type } = route.params
    const res = await axios.get(`http://127.0.0.1:8000/api/items/${id}/`)
    item.value = res.data
    if (type === 'sight') fetchNearbyFoods(id)
  } catch (error) { console.error(error) } finally { loading.value = false }
}

const fetchNearbyFoods = async (sightId) => {
  try {
    const res = await axios.get(`http://127.0.0.1:8000/api/mapping/${sightId}/`)
    let foods = res.data.nearby_food_json
    if (typeof foods === 'string') foods = JSON.parse(foods)

    // 排序
    foods.sort((a, b) => (a.dist_km || a.dist) - (b.dist_km || b.dist))
    nearbyFoods.value = foods || []

    if (nearbyFoods.value.length > 0) {
      // 关键修改：先补全坐标，再画图
      await enrichFoods(nearbyFoods.value.slice(0, 20)) // 限制数量，防止请求过多
      nextTick(() => { initMap() })
    }
  } catch (error) { console.warn('No nearby foods') }
}

// 补全美食信息 (图片 + 坐标)
const enrichFoods = async (foods) => {
  const promises = foods.map(food =>
    axios.get(`http://127.0.0.1:8000/api/items/${food.shop_id}/`)
      .then(res => {
        food.real_image = res.data.main_image
        food.lon = res.data.lon // 补全经度
        food.lat = res.data.lat // 补全纬度
      })
      .catch(() => {})
  )
  await Promise.all(promises)
}

const initMap = () => {
  const chartDom = document.getElementById('map-container')
  if (!chartDom) return
  const myChart = echarts.init(chartDom)

  // 景点坐标
  const center = [parseFloat(item.value.lon), parseFloat(item.value.lat)]

  // 构造美食点 (现在应该有坐标了)
  const foodPoints = nearbyFoods.value.map(f => ({
    name: f.shop_name,
    value: [parseFloat(f.lon || 0), parseFloat(f.lat || 0), f.dist || f.dist_km],
    itemStyle: { color: '#E6A23C' },
    score: f.food_score || f.score,
    price: f.avg_price,
    type: f.food_type,
    id: f.shop_id
  }))

  // 过滤无效坐标
  const validPoints = foodPoints.filter(p => p.value[0] !== 0 && p.value[1] !== 0)

  const sightPoint = {
    name: item.value.name,
    value: center,
    itemStyle: { color: '#67C23A', shadowBlur: 10, shadowColor: 'rgba(0,0,0,0.3)' },
    symbolSize: 25,
    label: { show: true, formatter: '{b}', position: 'top', fontWeight: 'bold', fontSize: 14 }
  }

  const option = {
    backgroundColor: '#fcfcfc',
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#eee',
      padding: 10,
      textStyle: { color: '#333' },
      formatter: function (params) {
        if (params.data.value.length > 2) {
          return `
            <div style="min-width: 180px;">
              <div style="font-weight: bold; font-size: 15px; margin-bottom: 5px; color: #333; border-bottom: 1px solid #eee; padding-bottom: 5px;">
                ${params.name}
              </div>
              <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
                <span style="color: #666;">类型:</span>
                <span style="font-weight: bold;">${params.data.type}</span>
              </div>
              <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
                <span style="color: #666;">评分:</span>
                <span style="color: #ff9900; font-weight: bold;">${params.data.score}分</span>
              </div>
              <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
                <span style="color: #666;">人均:</span>
                <span style="color: #F56C6C; font-weight: bold;">¥${params.data.price}</span>
              </div>
              <div style="display: flex; justify-content: space-between; margin-top: 8px; font-size: 12px; color: #999;">
                <span>距离景点:</span>
                <span>${params.data.value[2].toFixed(2)}km</span>
              </div>
            </div>
          `
        }
        return `<div style="font-weight: bold; padding: 5px;">📍 ${params.name} (当前位置)</div>`
      }
    },
    series: [
      {
        name: '位置',
        type: 'scatter',
        coordinateSystem: 'cartesian2d',
        data: [sightPoint, ...validPoints],
        symbolSize: 12,
        itemStyle: { opacity: 0.8 }
      }
    ],
    xAxis: { show: false, scale: true },
    yAxis: { show: false, scale: true }
  }
  myChart.setOption(option)

  myChart.on('click', (params) => {
    if (params.data.id) {
      goFoodDetail(params.data.id)
    }
  })
}

const handleFavorite = async () => {
  const userId = localStorage.getItem('sf_user_id')
  if (!userId) {
    ElMessage.warning('请先登录')
    return
  }

  favLoading.value = true
  try {
    await axios.post('http://127.0.0.1:8000/api/favorites/', {
      user_id: userId,
      item_id: item.value.item_id,
      item_type: item.value.item_type
    })
    ElMessage.success('收藏成功！请去“我的收藏”查看')
    isFavorited.value = true
  } catch (e) {
    console.error(e)
    ElMessage.error('收藏失败，请重试')
  } finally {
    favLoading.value = false
  }
}

const goFoodDetail = (shopId) => {
  router.push({ name: 'item-detail', params: { id: shopId, type: 'food' } })
}

onMounted(() => { fetchDetail() })
</script>

<style scoped>
.detail-container {
  background-color: #f0f2f5;
  min-height: 100vh;
  padding-bottom: 40px;
}
.header-bar {
  background: white;
  padding: 15px 40px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
  margin-bottom: 20px;
}
.content-box {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}
.info-card {
  border-radius: 12px;
  border: none;
}
.main-image {
  width: 100%;
  height: 400px;
  border-radius: 8px;
  background: #f0f0f0;
}
.title { margin: 0 0 15px; font-size: 32px; color: #303133; }
.meta-info { margin: 25px 0; padding: 20px; background: #f9f9f9; border-radius: 8px; }
.meta-item { display: flex; margin-bottom: 10px; font-size: 16px; }
.meta-item .label { width: 60px; color: #909399; font-weight: bold; }
.meta-item .value { color: #303133; flex: 1; }
.score { color: #ff9900; font-weight: bold; font-size: 20px; }
.price { color: #F56C6C; font-weight: bold; font-size: 20px; }
.sub { font-size: 14px; color: #999; margin-left: 5px; }
.intro { margin-top: 30px; line-height: 1.8; color: #606266; font-size: 16px; }
.map-section { margin-top: 40px; }
.section-title h3 { font-size: 24px; margin: 0 0 5px; }
.section-title p { color: #909399; margin-bottom: 20px; }

/* 轮播卡片样式 */
.food-carousel {
  margin-top: 0; /* 紧贴地图 */
}
.food-card-wrapper {
  height: 100%;
  cursor: pointer;
}
.food-card {
  border-radius: 8px;
  height: 100%;
}
.food-image-wrapper {
  height: 140px;
  position: relative;
  overflow: hidden;
}
.food-image {
  width: 100%;
  height: 100%;
}
.food-dist {
  position: absolute;
  bottom: 5px;
  right: 5px;
  background: rgba(0,0,0,0.6);
  color: white;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 12px;
}
.food-content {
  padding: 10px;
}
.food-name {
  font-weight: bold;
  color: #333;
  margin-bottom: 5px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.food-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 5px;
}
.food-score {
  color: #ff9900;
  font-weight: bold;
}
.food-price {
  color: #F56C6C;
  font-size: 13px;
}
</style>
