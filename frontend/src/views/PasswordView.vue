<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Key, Lock } from '@element-plus/icons-vue'

import http from '../api/http'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()
const formRef = ref()
const loading = ref(false)
const form = reactive({
  oldPassword: '',
  newPassword: '',
  confirmNewPassword: ''
})

function validateNewPassword(_rule, value, callback) {
  if (!value) {
    callback(new Error('请输入新密码'))
    return
  }
  if (value.length < 8 || value.length > 16) {
    callback(new Error('新密码长度应为 8-16 位'))
    return
  }
  callback()
}

function validateConfirm(_rule, value, callback) {
  if (!value) {
    callback(new Error('请再次输入新密码'))
    return
  }
  if (value !== form.newPassword) {
    callback(new Error('两次输入的新密码不一致'))
    return
  }
  callback()
}

const rules = {
  oldPassword: [{ required: true, message: '请输入原密码', trigger: 'blur' }],
  newPassword: [{ required: true, validator: validateNewPassword, trigger: 'blur' }],
  confirmNewPassword: [{ required: true, validator: validateConfirm, trigger: 'blur' }]
}

async function submit() {
  try {
    await formRef.value?.validate()
  } catch {
    return
  }

  loading.value = true
  try {
    const result = await http.put('/users/me/password', form)
    ElMessage.success(result.message || '密码修改成功，请重新登录')
    auth.clear()
    router.replace({ path: '/login', query: { changed: '1' } })
  } catch {
    // 错误提示由 http 拦截器统一展示。
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="page">
    <div class="page-header">
      <div>
        <div class="eyebrow">ACCOUNT SECURITY</div>
        <h1 class="page-title">修改密码</h1>
        <p class="page-subtitle">修改前需要验证原密码，修改成功后平台会清除你的全部登录会话。</p>
      </div>
    </div>

    <div class="password-grid">
      <section class="security-card">
        <div class="security-icon">
          <el-icon :size="31"><Key /></el-icon>
        </div>
        <h2>账号安全提示</h2>
        <p>密码是账号安全的第一道门。修改密码后，当前设备和其他设备上的令牌都会失效。</p>
        <ul class="security-list">
          <li>
            <span>01</span>
            原密码校验通过后才能修改
          </li>
          <li>
            <span>02</span>
            新密码长度为 8-16 位
          </li>
          <li>
            <span>03</span>
            修改后全部会话立即清除
          </li>
        </ul>
        <div class="security-foot">
          <el-icon><Lock /></el-icon>
          当前登录用户：{{ auth.displayName }}
        </div>
      </section>

      <section class="surface-card password-card">
        <div class="card-heading">
          <div>
            <span class="card-kicker">CHANGE PASSWORD</span>
            <h2>设置新密码</h2>
          </div>
          <span class="card-hint">2 小时令牌</span>
        </div>
        <p class="password-desc">修改成功后需要重新登录，新的登录会话会重新签发访问令牌。</p>

        <el-form
          ref="formRef"
          :model="form"
          :rules="rules"
          label-position="top"
          class="password-form"
        >
          <el-form-item label="原密码" prop="oldPassword">
            <el-input
              v-model="form.oldPassword"
              type="password"
              size="large"
              show-password
              placeholder="请输入当前密码"
              autocomplete="current-password"
            >
              <template #prefix>
                <el-icon><Lock /></el-icon>
              </template>
            </el-input>
          </el-form-item>
          <el-form-item label="新密码" prop="newPassword">
            <el-input
              v-model="form.newPassword"
              type="password"
              size="large"
              show-password
              placeholder="8-16 位"
              autocomplete="new-password"
            >
              <template #prefix>
                <el-icon><Lock /></el-icon>
              </template>
            </el-input>
          </el-form-item>
          <el-form-item label="确认新密码" prop="confirmNewPassword">
            <el-input
              v-model="form.confirmNewPassword"
              type="password"
              size="large"
              show-password
              placeholder="再次输入新密码"
              autocomplete="new-password"
            >
              <template #prefix>
                <el-icon><Lock /></el-icon>
              </template>
            </el-input>
          </el-form-item>
          <el-button type="primary" size="large" :loading="loading" @click="submit">
            保存新密码
          </el-button>
        </el-form>
      </section>
    </div>
  </div>
</template>

<style scoped>
.password-grid {
  display: grid;
  grid-template-columns: minmax(290px, 0.75fr) minmax(0, 1.25fr);
  gap: 18px;
  align-items: start;
}

.security-card {
  position: relative;
  overflow: hidden;
  padding: 31px 29px;
  border-radius: 18px;
  background:
    radial-gradient(circle at 90% 10%, rgba(96, 165, 250, 0.42), transparent 31%),
    linear-gradient(145deg, #0b1b35, #173f7f);
  color: #fff;
  box-shadow: 0 18px 40px rgba(15, 45, 100, 0.18);
}

.security-icon {
  display: grid;
  width: 58px;
  height: 58px;
  place-items: center;
  margin-bottom: 22px;
  border: 1px solid rgba(191, 219, 254, 0.25);
  border-radius: 17px;
  background: rgba(96, 165, 250, 0.2);
  color: #bfdbfe;
}

.security-card h2 {
  margin: 0;
  font-size: 21px;
  font-weight: 800;
}

.security-card > p {
  margin: 12px 0 24px;
  color: #b8cbe7;
  font-size: 12px;
  line-height: 1.8;
}

.security-list {
  display: grid;
  gap: 13px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.security-list li {
  display: flex;
  align-items: flex-start;
  gap: 11px;
  color: #cbd9ed;
  font-size: 11.5px;
  line-height: 1.6;
}

.security-list span {
  color: #7ea9ee;
  font-family: 'Cascadia Code', Consolas, monospace;
  font-size: 10px;
}

.security-foot {
  display: flex;
  align-items: center;
  gap: 7px;
  margin-top: 34px;
  padding-top: 17px;
  border-top: 1px solid rgba(191, 219, 254, 0.14);
  color: #8ca3c2;
  font-size: 10.5px;
}

.password-card {
  padding: 25px;
}

.card-heading {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
}

.card-kicker {
  display: block;
  margin-bottom: 5px;
  color: #91a2b8;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.15em;
}

.card-heading h2 {
  margin: 0;
  color: #172033;
  font-size: 19px;
  font-weight: 700;
}

.card-hint {
  color: #93a2b4;
  font-size: 11px;
}

.password-desc {
  margin: 13px 0 24px;
  color: #8a99ad;
  font-size: 12px;
  line-height: 1.7;
}

.password-form :deep(.el-form-item) {
  margin-bottom: 18px;
}

.password-form :deep(.el-form-item__label) {
  padding-bottom: 6px;
  color: #546278;
  font-size: 12px;
  font-weight: 600;
}

.password-form :deep(.el-input__wrapper) {
  border-radius: 11px;
  background: #fbfdff;
}

.password-form .el-button {
  min-width: 138px;
  margin-top: 4px;
}

@media (max-width: 1100px) {
  .password-grid {
    grid-template-columns: 1fr;
  }
}
</style>
