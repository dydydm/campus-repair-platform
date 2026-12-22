<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowRight, Lock, User } from '@element-plus/icons-vue'

import AuthShell from '../components/AuthShell.vue'
import { useAuthStore } from '../stores/auth'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const formRef = ref()
const loading = ref(false)
const form = reactive({
  username: '',
  password: ''
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const demoAccounts = [
  { label: '管理员', username: 'admin01', password: 'admin123', icon: 'UserFilled', tone: 'blue' },
  { label: '维修人员', username: 'worker01', password: 'worker123', icon: 'Tools', tone: 'green' },
  { label: '学生', username: 'student01', password: 'student123', icon: 'Reading', tone: 'amber' }
]

function fillDemo(account) {
  form.username = account.username
  form.password = account.password
  formRef.value?.clearValidate()
}

async function submit() {
  try {
    await formRef.value?.validate()
  } catch {
    return
  }
  loading.value = true
  try {
    const result = await auth.login(form)
    ElMessage.success(result.message || '登录成功')
    const redirect = typeof route.query.redirect === 'string' && route.query.redirect.startsWith('/')
      ? route.query.redirect
      : '/dashboard'
    router.replace(redirect)
  } catch {
    // 错误提示由 http 拦截器统一展示。
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  if (typeof route.query.username === 'string') {
    form.username = route.query.username
  }

  if (route.query.expired) {
    ElMessage.warning('登录已过期，请重新登录')
  } else if (route.query.changed) {
    ElMessage.success('密码修改成功，请重新登录')
  }

  if (route.query.expired || route.query.changed) {
    const query = { ...route.query }
    delete query.expired
    delete query.changed
    router.replace({ path: '/login', query })
  }
})
</script>

<template>
  <AuthShell>
    <div class="auth-form">
      <div class="form-heading">
        <h2>欢迎回来</h2>
      </div>

      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-position="top"
        class="login-form"
        @submit.prevent="submit"
      >
        <el-form-item label="用户名" prop="username">
          <el-input
            v-model="form.username"
            size="large"
            placeholder="请输入用户名"
            :prefix-icon="User"
            autocomplete="username"
          />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input
            v-model="form.password"
            type="password"
            size="large"
            show-password
            placeholder="请输入密码"
            :prefix-icon="Lock"
            autocomplete="current-password"
          />
        </el-form-item>
        <el-button
          type="primary"
          size="large"
          native-type="submit"
          :loading="loading"
          class="submit-button"
        >
          登录
        </el-button>
      </el-form>

      <div class="demo-panel">
        <div class="demo-head">
          <span>演示账号</span>
          <small>点击即可填入</small>
        </div>
        <button
          v-for="account in demoAccounts"
          :key="account.username"
          type="button"
          class="demo-account"
          @click="fillDemo(account)"
        >
          <span class="demo-icon" :class="account.tone">
            <el-icon><component :is="account.icon" /></el-icon>
          </span>
          <span class="demo-text">
            <strong>{{ account.label }}</strong>
            <small>{{ account.username }} / {{ account.password }}</small>
          </span>
          <el-icon class="demo-arrow"><ArrowRight /></el-icon>
        </button>
      </div>

      <div class="form-footer">
        <span>注册</span><router-link to="/register" class="register-entry">新账号</router-link>
      </div>
    </div>
  </AuthShell>
</template>

<style scoped>
.auth-form {
  animation: page-in 0.35s ease both;
}

.form-heading {
  margin-bottom: 28px;
}

.form-heading h2 {
  margin: 0;
  color: #0f172a;
  font-size: 32px;
  font-weight: 800;
  letter-spacing: -0.035em;
}

.login-form :deep(.el-form-item) {
  margin-bottom: 21px;
}

.login-form :deep(.el-form-item__label) {
  padding-bottom: 6px;
  color: #475569;
  font-size: 12px;
  font-weight: 600;
}

.login-form :deep(.el-input__wrapper) {
  padding: 3px 14px;
  border-radius: 11px;
  background: #fbfdff;
}

.submit-button {
  width: 100%;
  height: 46px;
  margin-top: 5px;
  border-radius: 11px;
  font-size: 14px;
  letter-spacing: 0.05em;
}

.demo-panel {
  margin-top: 34px;
  padding-top: 22px;
  border-top: 1px dashed #e1e9f3;
}

.demo-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 11px;
  color: #64748b;
  font-size: 12px;
  font-weight: 600;
}

.demo-head small {
  color: #94a3b8;
  font-weight: 400;
}

.demo-account {
  display: flex;
  align-items: center;
  width: 100%;
  margin-bottom: 8px;
  padding: 10px 11px;
  border: 1px solid #e8eef6;
  border-radius: 12px;
  background: #fff;
  text-align: left;
  cursor: pointer;
  transition: 0.18s ease;
}

.demo-account:hover {
  border-color: #bfdbfe;
  background: #f8fbff;
  transform: translateX(2px);
}

.demo-icon {
  display: grid;
  flex: none;
  width: 34px;
  height: 34px;
  place-items: center;
  margin-right: 11px;
  border-radius: 10px;
}

.demo-icon.blue {
  background: #eff6ff;
  color: #2563eb;
}

.demo-icon.green {
  background: #ecfdf5;
  color: #059669;
}

.demo-icon.amber {
  background: #fffbeb;
  color: #d97706;
}

.demo-text {
  min-width: 0;
  flex: 1;
}

.demo-text strong,
.demo-text small {
  display: block;
}

.demo-text strong {
  color: #334155;
  font-size: 12.5px;
  font-weight: 600;
}

.demo-text small {
  margin-top: 4px;
  color: #91a0b4;
  font-family: 'Cascadia Code', Consolas, monospace;
  font-size: 10.5px;
}

.demo-arrow {
  color: #b6c4d5;
}

.form-footer {
  margin-top: 27px;
  color: #8492a6;
  font-size: 12.5px;
  text-align: center;
}

.form-footer a {
  margin-left: 4px;
  color: #2563eb;
  font-weight: 600;
}

.form-footer .register-entry {
  margin-left: 0;
}
</style>
