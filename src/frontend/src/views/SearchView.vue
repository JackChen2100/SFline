<template>
  <div class="search-container">
    <div class="search-header">
      <h2>🔍 搜索结果: "{{ query }}"</h2>
      <p>共找到 {{ results.length }} 条相关结果</p>
    </div>

    <div v-if="loading" class="loading">
      <el-skeleton :rows="5" animated />
    </div>

    <div v-else-if="results.length === 0" class="empty">
      <el-empty description="未找到相关结果" />
    </div>

    <div v-else class="result-list">
      <el-row :gutter="20">
        <el-col :span="6" v-for="item in results" :key="item.item_id" style="margin-bottom: 20px;">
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
                <span class="city">{{ item.city_name }}</span>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'

const route = useRoute()
const router = useRouter()
const query = ref('')
const results = ref([])
const loading = ref(false)

const doSearch = async () => {
  query.value = route.query.q || ''
  if (!query.value) return

  loading.value = true
  try {
    const res = await axios.get(`http://127.0.0.1:8000/api/items/?search=${query.value}`)
    results.value = res.data
  } catch (e) { console.error(e) } finally { loading.value = false }
}

const goDetail = (id, type) => {
  router.push({ name: 'item-detail', params: { id, type } })
}

watch(() => route.query.q, () => { doSearch() })
onMounted(() => { doSearch() })
</script>

<style scoped>
.search-container {
  padding: 20px;
  background-color: #f0f2f5;
  min-height: 100vh;
}
.search-header {
  margin-bottom: 30px;
  background: white;
  padding: 20px;
  border-radius: 8px;
}
.search-header h2 { margin: 0; color: #303133; }
.search-header p { color: #909399; margin-top: 10px; }
.item-card { cursor: pointer; border-radius: 8px; transition: transform 0.3s; }
.item-card:hover { transform: translateY(-5px); }
.image-wrapper { position: relative; height: 160px; overflow: hidden; background: #f0f0f0; }
.card-image { width: 100%; height: 100%; }
.rating-badge { position: absolute; top: 10px; right: 10px; background: rgba(0,0,0,0.6); color: #ff9900; padding: 2px 8px; border-radius: 4px; font-weight: bold; font-size: 12px; }
.card-content { padding: 12px; }
.card-title { font-size: 16px; font-weight: bold; color: #303133; margin-bottom: 8px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.card-meta { display: flex; justify-content: space-between; align-items: center; }
.city { font-size: 12px; color: #999; }
</style>
