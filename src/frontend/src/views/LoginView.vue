<template>
  <div class="login-container">
    <div class="login-box">
      <div class="title">
        <h2>✈️ 游食联动</h2>
        <p>Sight-Food Linkage System</p>
      </div>

      <!-- 登录/注册 切换标签 -->
      <div class="tabs">
        <span :class="{ active: isLogin }" @click="isLogin = true">登录</span>
        <span :class="{ active: !isLogin }" @click="isLogin = false">注册</span>
      </div>

      <el-form :model="form" label-width="0" class="form-content">
        <el-form-item>
          <el-input
            v-model="form.username"
            :placeholder="isLogin ? '用户名 / 测试ID (如 100166735)' : '请输入新用户名'"
            prefix-icon="User"
            size="large"
          />
        </el-form-item>
        <el-form-item>
          <el-input
            v-model="form.password"
            type="password"
            :placeholder="isLogin ? '密码 (测试ID可不填)' : '请输入密码'"
            prefix-icon="Lock"
            size="large"
            show-password
          />
        </el-form-item>

        <el-button type="primary" class="login-btn" size="large" @click="handleSubmit" :loading="loading">
          {{ isLogin ? '立即登录' : '立即注册' }}
        </el-button>
      </el-form>

      <div class="tips" v-if="isLogin">
        <p>测试账号: 100166735 (免密) / admin (需密码)</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import axios from 'axios'

const router = useRouter()
const loading = ref(false)
const isLogin = ref(true) // 控制当前是登录还是注册状态
const form = ref({
  username: '',
  password: ''
})

const handleSubmit = async () => {
  const username = form.value.username.trim()
  const password = form.value.password.trim()

  if (!username) return ElMessage.warning('请输入用户名')
  if (!isLogin.value && !password) return ElMessage.warning('注册必须输入密码')

  loading.value = true

  try {
    if (isLogin.value) {
      // --- 登录逻辑 ---
      const res = await axios.post('http://127.0.0.1:8000/api/login/', {
        username: username,
        password: password
      })

      if (res.data.message.includes('成功')) {
        localStorage.setItem('sf_user_id', res.data.user_id)
        // 如果有 Token，存起来
        if (res.data.access) {
          localStorage.setItem('sf_token', res.data.access)
        } else {
          // 测试账号没有 Token，清除旧的以免干扰
          localStorage.removeItem('sf_token')
        }

        ElMessage.success(res.data.message)
        router.push('/')
      }
    } else {
      // --- 注册逻辑 ---
      const res = await axios.post('http://127.0.0.1:8000/api/register/', {
        username: username,
        password: password
      })

      if (res.data.message) {
        ElMessage.success('注册成功，请登录')
        isLogin.value = true // 切换回登录页
        form.value.password = '' // 清空密码
      }
    }
  } catch (error) {
    const msg = error.response?.data?.error || '请求失败'
    ElMessage.error(msg)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-container {
  height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  justify-content: center;
  align-items: center;
}
.login-box {
  width: 400px;
  padding: 40px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 10px 25px rgba(0,0,0,0.2);
  text-align: center;
}
.title h2 { margin: 0; color: #333; font-size: 28px; }
.title p { color: #999; margin: 10px 0 20px; }

.tabs {
  display: flex;
  justify-content: center;
  margin-bottom: 20px;
  border-bottom: 1px solid #eee;
}
.tabs span {
  padding: 10px 20px;
  cursor: pointer;
  font-size: 16px;
  color: #666;
  position: relative;
  transition: all 0.3s;
}
.tabs span.active {
  color: #409EFF;
  font-weight: bold;
}
.tabs span.active::after {
  content: '';
  position: absolute;
  bottom: -1px;
  left: 0;
  width: 100%;
  height: 2px;
  background: #409EFF;
}

.login-btn { width: 100%; margin-top: 10px; font-weight: bold; }
.tips { margin-top: 20px; font-size: 12px; color: #ccc; }
</style>
