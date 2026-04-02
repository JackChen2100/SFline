<template>
  <div class="auth-page">
    <div class="auth-visual">
      <div class="visual-copy">
        <span class="eyebrow">Travel + Food + Data + LBS</span>
        <h1>游食智联</h1>
        <p class="subtitle">把景点推荐、周边美食联动、评论洞察和个性化推荐放进同一个旅游决策入口。</p>
      </div>

      <div class="visual-panels">
        <div class="feature-card">
          <span class="feature-kicker">景点联动</span>
          <strong>看完景点，顺手找到附近值得吃的店</strong>
          <p>不是只告诉你去哪玩，而是连“玩完之后吃什么”也一起给出来。</p>
        </div>
        <div class="feature-row">
          <div class="mini-card">
            <span>个性推荐</span>
            <strong>ALS 推荐结果</strong>
          </div>
          <div class="mini-card">
            <span>评论洞察</span>
            <strong>平台评论 + 用户评论</strong>
          </div>
        </div>
        <div class="signal-strip">
          <div class="signal-item">
            <span>推荐逻辑</span>
            <strong>真实评分与模型强度分开呈现</strong>
          </div>
          <div class="signal-item">
            <span>地图逻辑</span>
            <strong>景点绿色，美食橙色</strong>
          </div>
        </div>
      </div>
    </div>

    <div class="auth-panel">
      <div class="auth-card">
        <div class="auth-header">
          <div>
            <span class="form-kicker">{{ isLogin ? '欢迎回来' : '创建账号' }}</span>
            <h2>{{ isLogin ? '登录游食智联' : '注册新账号' }}</h2>
            <p>{{ isLogin ? '进入数据大屏、联动地图和个性化推荐中心。' : '注册后就可以收藏、评论和体验完整联动流程。' }}</p>
          </div>
        </div>

        <div class="tabs">
          <button type="button" :class="{ active: isLogin }" @click="switchMode(true)">登录</button>
          <button type="button" :class="{ active: !isLogin }" @click="switchMode(false)">注册</button>
        </div>

        <el-form :model="form" label-width="0" class="form-content" @submit.prevent>
          <el-form-item>
            <el-input
              v-model="form.username"
              :placeholder="isLogin ? '用户名 / 测试ID（如 100166735）' : '请输入新用户名'"
              prefix-icon="User"
              size="large"
            />
          </el-form-item>

          <el-form-item>
            <el-input
              v-model="form.password"
              type="password"
              :placeholder="isLogin ? '密码（测试ID可不填）' : '请输入密码'"
              prefix-icon="Lock"
              size="large"
              show-password
              @keyup.enter="handleSubmit"
            />
          </el-form-item>

          <div class="helper-row">
            <span>{{ isLogin ? '测试账号支持免密登录' : '建议密码长度至少 6 位' }}</span>
            <span v-if="isLogin">支持管理员与测试账号双入口</span>
          </div>

          <el-button type="primary" class="auth-btn" size="large" @click="handleSubmit" :loading="loading">
            {{ isLogin ? '进入系统' : '立即注册' }}
          </el-button>
        </el-form>

        <div class="auth-footer">
          <div class="footer-chip">测试账号：100166735（免密）</div>
          <div class="footer-chip">管理员：admin（需密码）</div>
        </div>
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
const isLogin = ref(true)
const form = ref({
  username: '',
  password: ''
})

const switchMode = (loginMode) => {
  isLogin.value = loginMode
  form.value.password = ''
}

const handleSubmit = async () => {
  const username = form.value.username.trim()
  const password = form.value.password.trim()

  if (!username) {
    return ElMessage.warning(isLogin.value ? '请输入用户名或测试账号' : '请输入新用户名')
  }
  if (!isLogin.value && password.length < 6) {
    return ElMessage.warning('注册密码至少需要 6 位')
  }

  loading.value = true

  try {
    if (isLogin.value) {
      const res = await axios.post('http://127.0.0.1:8000/api/login/', {
        username,
        password
      })

      if (res.data.message?.includes('成功')) {
        localStorage.setItem('sf_user_id', res.data.user_id)
        if (res.data.access) {
          localStorage.setItem('sf_token', res.data.access)
        } else {
          localStorage.removeItem('sf_token')
        }

        ElMessage.success(res.data.message)
        router.push('/')
      }
      return
    }

    const res = await axios.post('http://127.0.0.1:8000/api/register/', {
      username,
      password
    })

    if (res.data.message) {
      ElMessage.success('注册成功，请登录')
      isLogin.value = true
      form.value.password = ''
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
.auth-page {
  min-height: 100vh;
  display: grid;
  grid-template-columns: 1.15fr 0.95fr;
  background:
    radial-gradient(circle at top left, rgba(255, 255, 255, 0.18), transparent 28%),
    radial-gradient(circle at bottom right, rgba(255, 213, 79, 0.16), transparent 24%),
    linear-gradient(135deg, #3558d8 0%, #5f62c9 45%, #7f5fb7 100%);
}

.auth-visual {
  padding: 56px 56px 44px;
  color: #fff;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.eyebrow {
  display: inline-block;
  padding: 7px 14px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.14);
  font-size: 12px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.visual-copy h1 {
  margin: 20px 0 10px;
  font-size: 60px;
  line-height: 1.05;
}

.subtitle {
  margin: 0;
  max-width: 620px;
  line-height: 1.9;
  color: rgba(255, 255, 255, 0.84);
  font-size: 17px;
}

.visual-panels {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.feature-card,
.mini-card,
.signal-strip {
  background: rgba(255, 255, 255, 0.14);
  border: 1px solid rgba(255, 255, 255, 0.16);
  backdrop-filter: blur(16px);
}

.feature-card {
  border-radius: 24px;
  padding: 26px 28px;
}

.feature-kicker,
.mini-card span,
.signal-item span,
.form-kicker {
  display: block;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: rgba(255, 255, 255, 0.72);
  margin-bottom: 10px;
}

.feature-card strong {
  display: block;
  font-size: 26px;
  margin-bottom: 12px;
}

.feature-card p {
  margin: 0;
  color: rgba(255, 255, 255, 0.82);
  line-height: 1.8;
}

.feature-row {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
}

.mini-card {
  border-radius: 20px;
  padding: 20px 22px;
}

.mini-card strong {
  font-size: 18px;
}

.signal-strip {
  border-radius: 20px;
  padding: 18px 22px;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}

.signal-item strong {
  display: block;
  color: #fff;
  line-height: 1.6;
}

.auth-panel {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
}

.auth-card {
  width: min(100%, 500px);
  background: rgba(255, 255, 255, 0.94);
  border-radius: 30px;
  padding: 34px 34px 28px;
  box-shadow: 0 26px 60px rgba(15, 23, 42, 0.18);
  backdrop-filter: blur(18px);
}

.auth-header h2 {
  margin: 8px 0 10px;
  font-size: 34px;
  color: #111827;
}

.auth-header p {
  margin: 0;
  color: #6b7280;
  line-height: 1.8;
}

.form-kicker {
  color: #4f46e5;
  margin-bottom: 0;
}

.tabs {
  margin: 24px 0 24px;
  display: inline-flex;
  gap: 8px;
  background: #eef2ff;
  border-radius: 999px;
  padding: 6px;
}

.tabs button {
  border: none;
  background: transparent;
  min-width: 96px;
  padding: 12px 18px;
  border-radius: 999px;
  font-size: 15px;
  font-weight: 700;
  color: #6366f1;
  cursor: pointer;
  transition: all 0.25s ease;
}

.tabs button.active {
  background: #fff;
  color: #111827;
  box-shadow: 0 10px 24px rgba(99, 102, 241, 0.18);
}

.helper-row {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  color: #94a3b8;
  font-size: 12px;
  margin: 10px 0 16px;
}

.auth-btn {
  width: 100%;
  margin-top: 4px;
  height: 50px;
  border-radius: 16px;
  font-weight: 700;
  font-size: 16px;
}

.auth-footer {
  margin-top: 18px;
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.footer-chip {
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  color: #64748b;
  border-radius: 999px;
  padding: 8px 12px;
  font-size: 12px;
}

@media (max-width: 1080px) {
  .auth-page {
    grid-template-columns: 1fr;
  }

  .auth-visual {
    padding-bottom: 24px;
  }

  .auth-panel {
    padding-top: 0;
  }
}
</style>
