<template>
  <div class="linkage-container">
    <div id="full-map" style="width: 100%; height: 100%;"></div>

    <div class="map-control">
      <h3>🌍 全域游食分布图</h3>
      <p>绿色：景点 | 黄色：美食</p>
      <p style="font-size: 12px; color: #999;">点击圆点查看详情</p>
    </div>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import * as echarts from 'echarts'
import axios from 'axios'
import { useRouter } from 'vue-router'

const router = useRouter()

const initMap = async () => {
  try {
    const res = await axios.get('http://127.0.0.1:8000/api/map/data/')
    const { sights, foods } = res.data

    const chart = echarts.init(document.getElementById('full-map'))

    const option = {
      backgroundColor: '#f0f2f5',
      tooltip: {
        trigger: 'item',
        formatter: (params) => {
          const type = params.seriesName === '景点' ? '景点' : '美食'
          return `
            <div style="padding: 5px;">
              <div style="font-weight: bold; margin-bottom: 5px;">${params.name}</div>
              <div>类型: ${type}</div>
              <div>评分: ${params.data.score}分</div>
            </div>
          `
        }
      },
      legend: { data: ['景点', '美食'], left: 'right', top: '20px' },
      xAxis: { show: false, min: 'dataMin', max: 'dataMax' },
      yAxis: { show: false, min: 'dataMin', max: 'dataMax' },
      series: [
        {
          name: '景点',
          type: 'scatter',
          symbolSize: 15,
          itemStyle: { color: '#67C23A', opacity: 0.8, shadowBlur: 10, shadowColor: 'rgba(0,0,0,0.2)' },
          data: sights.map(s => ({ name: s.name, value: [s.lon, s.lat], id: s.item_id, score: s.score }))
        },
        {
          name: '美食',
          type: 'scatter',
          symbolSize: 8,
          itemStyle: { color: '#E6A23C', opacity: 0.6 },
          data: foods.map(f => ({ name: f.name, value: [f.lon, f.lat], id: f.item_id, score: f.score }))
        }
      ]
    }

    chart.setOption(option)

    chart.on('click', (params) => {
      const type = params.seriesName === '景点' ? 'sight' : 'food'
      router.push({ name: 'item-detail', params: { id: params.data.id, type } })
    })

    window.addEventListener('resize', () => chart.resize())

  } catch (e) { console.error(e) }
}

onMounted(() => { initMap() })
</script>

<style scoped>
.linkage-container {
  position: relative;
  height: calc(100vh - 60px); /* 减去顶部导航高度 */
  width: 100%;
}
.map-control {
  position: absolute;
  top: 20px;
  left: 20px;
  background: rgba(255, 255, 255, 0.95);
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
  z-index: 10;
}
</style>
