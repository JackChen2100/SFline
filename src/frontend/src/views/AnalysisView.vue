<template>
  <div class="analysis-container">
    <div class="page-header">
      <h2>📊 数据洞察 (Data Analysis)</h2>
      <p>基于全量数据的深度挖掘与可视化</p>
    </div>

    <el-row :gutter="20">
      <el-col :span="12">
        <el-card shadow="hover" class="chart-card">
          <template #header>☁️ 热门标签词云</template>
          <div id="wordcloud" style="height: 500px;"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover" class="chart-card">
          <template #header>📈 价格区间分布</template>
          <div id="price-dist" style="height: 500px;"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import 'echarts-wordcloud'
import axios from 'axios'

const initCharts = async () => {
  try {
    const res = await axios.get('http://127.0.0.1:8000/api/analysis/')
    const chartWord = echarts.init(document.getElementById('wordcloud'))
    chartWord.setOption({
      tooltip: {},
      series: [{
        type: 'wordCloud',
        gridSize: 2,
        sizeRange: [12, 60],
        rotationRange: [-90, 90],
        shape: 'pentagon',
        width: '100%',
        height: '100%',
        drawOutOfBound: false,
        textStyle: {
          color: () => 'rgb(' + [Math.round(Math.random() * 160), Math.round(Math.random() * 160), Math.round(Math.random() * 160)].join(',') + ')'
        },
        data: res.data
      }]
    })
  } catch (e) { console.error(e) }

  const chartPrice = echarts.init(document.getElementById('price-dist'))
  chartPrice.setOption({
    tooltip: { trigger: 'item' },
    legend: { top: '5%', left: 'center' },
    series: [
      {
        name: '价格区间',
        type: 'pie',
        radius: ['40%', '70%'],
        itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
        data: [
          { value: 1048, name: '0-50元' },
          { value: 735, name: '50-100元' },
          { value: 580, name: '100-200元' },
          { value: 484, name: '200-500元' },
          { value: 300, name: '500元+' }
        ]
      }
    ]
  })
}

onMounted(() => { nextTick(() => { initCharts() }) })
</script>

<style scoped>
.analysis-container {
  padding: 20px;
  background-color: #f0f2f5;
  min-height: 100vh;
}
.page-header {
  margin-bottom: 20px;
  background: white;
  padding: 20px;
  border-radius: 8px;
}
.page-header h2 { margin: 0; color: #303133; }
.page-header p { color: #909399; margin-top: 10px; }
.chart-card { border-radius: 8px; }
</style>
