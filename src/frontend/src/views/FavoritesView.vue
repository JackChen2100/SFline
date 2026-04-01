<template>
  <div class="favorites-container">
    <div class="page-header">
      <h2>❤️ 我的收藏 (My Favorites)</h2>
      <p>您收藏的景点与美食</p>
    </div>

    <div v-if="loading" class="loading">
      <el-skeleton :rows="3" animated />
    </div>

    <div v-else-if="list.length === 0" class="empty">
      <el-empty description="暂无收藏" />
    </div>

    <div v-else class="list-content">
      <el-row :gutter="20">
        <el-col :span="6" v-for="item in list" :key="item.item_id" style="margin-bottom: 20px;">
          <el-card :body-style="{ padding: '0px' }" shadow="hover" class="item-card" @click="goDetail(item.item_id, item.item_type)">
            <div class="image-wrapper">
              <el-image :src="item.main_image" fit="cover" class="card-image" loading="lazy">
                <template #error><div class="image-slot">暂无图片</div></template>
              </el-image>
              <div class="rating-badge">{{ item.score }}分</div>
            </div>
            <div class="card-content">
              <div class="card-title">{{ item.name }}</div>
              <div class="card-meta">
                <el-tag size="small" :type="item.item_type === 'sight' ? 'success' : 'warning'">
                  {{ item.item_type === 'sight' ? '景点' : '美食' }}
                </el-tag>
                <el-button type="danger" link size="small" @click.stop="removeFavorite(item.item_id)">取消收藏</el-button>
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
import { ElMessage } from 'element-plus'

const router = useRouter()
const list = ref([])
const loading = ref(false)
const userId = (localStorage.getItem('sf_user_id') || '').trim()

const fetchFavorites = async () => {
  if (!userId) return
  loading.value = true
  try {
    const res = await axios.get(`http://127.0.0.1:8000/api/favorites/?user_id=${userId}`)
    list.value = res.data
  } catch (e) { console.error(e) } finally { loading.value = false }
}

const removeFavorite = async (itemId) => {
  try {
    await axios.delete(`http://127.0.0.1:8000/api/favorites/?user_id=${userId}&item_id=${itemId}`)
    ElMessage.success('已取消收藏')
    fetchFavorites() // 刷新列表
  } catch (e) { ElMessage.error('操作失败') }
}

const goDetail = (id, type) => {
  router.push({ name: 'item-detail', params: { id, type } })
}

onMounted(() => { fetchFavorites() })
</script>

<style scoped>
.favorites-container {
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
</style>
