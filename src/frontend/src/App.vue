<template>
  <router-view />
</template>

<style>
html, body, #app {
  height: 100%;
  margin: 0;
  padding: 0;
  width: 100%;
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', '微软雅黑', Arial, sans-serif;
}

/* 强制去除 Element Plus 容器的默认内边距 */
.el-main {
  padding: 0 !important;
  margin: 0 !important;
  width: 100% !important;
  height: 100% !important;
}

/* 让所有页面容器默认全屏 */

.analysis-container,
.linkage-container,
.search-container,
.detail-container,
.home-dashboard,
.recommend-container,
.favorites-container {
  min-height: 100vh;
  width: 100%;
  box-sizing: border-box;
  padding: 20px; /* 保持内部 padding，但容器本身全宽 */
  background-color: #f0f2f5;
}
</style>
