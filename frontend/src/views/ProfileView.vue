<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'

import http from '../api/http'
import { useAuthStore } from '../stores/auth'
import { formatDateTime, initialOf } from '../utils/format'

const auth = useAuthStore()
const formRef = ref()
const saving = ref(false)
const form = reactive({
  name: '',
  phone: ''
})

const user = computed(() => auth.user || {})
const identityNo = computed(() => user.value.studentNo || user.value.employeeNo || '—')

const rules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  phone: [
    { required: true, message: '请输入联系方式', trigger: 'blur' },
    { pattern: /^1\d{10}$/, message: '请输入 11 位手机号', trigger: 'blur' }
  ]
}

function syncForm() {
  form.name = user.value.name || ''
  form.phone = user.value.phone || ''
}

async function submit() {
  try {
    await formRef.value?.validate()
  } catch {
    return
  }

  saving.value = true
  try {
    const result = await http.put('/users/me', {
      name: form.name,
      phone: form.phone
    })
    ElMessage.success(result.message || '修改成功')
    auth.updateUser({ name: form.name, phone: form.phone })
    await auth.fetchMe()
    syncForm()
  } catch {
    // 错误提示由 http 拦截器统一展示。
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  // 登录态和用户信息已由路由守卫与登录接口写入 store，直接同步即可，
  // 避免后台刷新数据覆盖用户正在编辑的表单。
  syncForm()
})
</script>

<template>
  <div class="page">
    <div class="page-header">
      <div>
        <div class="eyebrow">PROFILE & ACCESS</div>
        <h1 class="page-title">个人中心</h1>
        <p class="page-subtitle">查看账号身份与菜单权限，维护姓名和联系方式等个人资料。</p>
      </div>
    </div>

    <div class="profile-grid">
      <section class="surface-card profile-card">
        <div class="profile-cover">
          <div class="cover-shape shape-one"></div>
          <div class="cover-shape shape-two"></div>
          <span class="cover-label">ACCOUNT PROFILE</span>
        </div>
        <div class="profile-main">
          <div class="profile-avatar">{{ initialOf(user.name) }}</div>
          <h2>{{ user.name || '—' }}</h2>
          <p>@{{ user.username || '—' }}</p>
          <span class="role-pill">{{ auth.role }}</span>
        </div>
        <div class="profile-info">
          <div class="info-row">
            <span>账号编号</span>
            <strong>#{{ user.id }}</strong>
          </div>
          <div class="info-row">
            <span>学号 / 工号</span>
            <strong>{{ identityNo }}</strong>
          </div>
          <div class="info-row">
            <span>联系方式</span>
            <strong>{{ user.phone || '—' }}</strong>
          </div>
          <div class="info-row">
            <span>账号状态</span>
            <strong class="status-normal">
              <i></i>
              {{ user.status || '—' }}
            </strong>
          </div>
          <div class="info-row">
            <span>创建时间</span>
            <strong>{{ formatDateTime(user.createdAt) }}</strong>
          </div>
        </div>
        <div class="profile-note">
          用户 ID 从当前登录令牌解析，前端不需要手动传入，避免越权修改他人资料。
        </div>
      </section>

      <section class="surface-card edit-card">
        <div class="card-heading">
          <div>
            <span class="card-kicker">EDIT PROFILE</span>
            <h2>编辑个人资料</h2>
          </div>
          <span class="card-hint">可修改 2 项</span>
        </div>
        <p class="edit-desc">
          依据接口规格，已登录用户只能修改本人姓名和联系方式；用户名、学号 / 工号、角色由管理员维护。
        </p>

        <el-form
          ref="formRef"
          :model="form"
          :rules="rules"
          label-position="top"
          class="profile-form"
        >
          <el-form-item label="姓名" prop="name">
            <el-input v-model="form.name" size="large" placeholder="请输入姓名" maxlength="50">
              <template #prefix>
                <el-icon><User /></el-icon>
              </template>
            </el-input>
          </el-form-item>
          <el-form-item label="联系方式" prop="phone">
            <el-input
              v-model="form.phone"
              size="large"
              placeholder="请输入 11 位手机号"
              maxlength="11"
            >
              <template #prefix>
                <el-icon><Phone /></el-icon>
              </template>
            </el-input>
          </el-form-item>
          <el-button type="primary" size="large" :loading="saving" @click="submit">
            保存修改
          </el-button>
        </el-form>

        <div class="readonly-box">
          <div class="readonly-item">
            <span>登录用户名</span>
            <strong>{{ user.username }}</strong>
          </div>
          <div class="readonly-item">
            <span>当前角色</span>
            <strong>{{ auth.role }}</strong>
          </div>
          <div class="readonly-item">
            <span>令牌有效期</span>
            <strong>2 小时</strong>
          </div>
        </div>
      </section>
    </div>

    <section class="surface-card access-card">
      <div class="card-heading">
        <div>
          <span class="card-kicker">ROLE MENUS</span>
          <h2>当前角色的菜单权限</h2>
        </div>
        <span class="card-hint">{{ auth.menus.length }} 个菜单</span>
      </div>
      <div class="menu-grid">
        <div v-for="menu in auth.menus" :key="menu.id" class="menu-item">
          <span class="menu-icon">
            <el-icon><component :is="menu.icon" /></el-icon>
          </span>
          <span class="menu-text">
            <strong>{{ menu.title }}</strong>
            <small>{{ menu.implemented ? '当前阶段已上线' : '后续阶段建设' }}</small>
          </span>
          <span class="menu-state" :class="{ ready: menu.implemented }">
            {{ menu.implemented ? '可用' : '规划中' }}
          </span>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.profile-grid {
  display: grid;
  grid-template-columns: minmax(290px, 0.85fr) minmax(0, 1.35fr);
  gap: 18px;
  align-items: start;
}

.profile-card {
  overflow: hidden;
}

.profile-cover {
  position: relative;
  height: 104px;
  overflow: hidden;
  background:
    radial-gradient(circle at 80% 20%, rgba(96, 165, 250, 0.55), transparent 35%),
    linear-gradient(120deg, #0b1b35, #1e40af);
}

.cover-shape {
  position: absolute;
  border: 1px solid rgba(191, 219, 254, 0.3);
  border-radius: 50%;
}

.shape-one {
  width: 170px;
  height: 170px;
  right: -45px;
  top: -80px;
}

.shape-two {
  width: 90px;
  height: 90px;
  right: 38px;
  top: 28px;
}

.cover-label {
  position: absolute;
  left: 22px;
  bottom: 17px;
  color: rgba(219, 234, 254, 0.6);
  font-family: 'Cascadia Code', Consolas, monospace;
  font-size: 9.5px;
  letter-spacing: 0.16em;
}

.profile-main {
  position: relative;
  padding: 0 22px 20px;
  text-align: center;
}

.profile-avatar {
  display: grid;
  width: 78px;
  height: 78px;
  margin: -40px auto 12px;
  place-items: center;
  border: 4px solid #fff;
  border-radius: 24px;
  background: linear-gradient(145deg, #60a5fa, #2563eb);
  color: #fff;
  font-size: 25px;
  font-weight: 800;
  box-shadow: 0 12px 25px rgba(37, 99, 235, 0.23);
}

.profile-main h2 {
  margin: 0;
  color: #172033;
  font-size: 21px;
  font-weight: 800;
}

.profile-main p {
  margin: 5px 0 12px;
  color: #97a6b8;
  font-family: 'Cascadia Code', Consolas, monospace;
  font-size: 11px;
}

.role-pill {
  display: inline-block;
  padding: 5px 11px;
  border: 1px solid #dbeafe;
  border-radius: 999px;
  background: #eff6ff;
  color: #1d4ed8;
  font-size: 11px;
  font-weight: 600;
}

.profile-info {
  padding: 3px 22px 13px;
}

.info-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding: 12px 0;
  border-top: 1px solid #f0f4f8;
  font-size: 11.5px;
}

.info-row span {
  color: #93a1b2;
}

.info-row strong {
  color: #48566a;
  font-weight: 600;
  text-align: right;
}

.status-normal {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  color: #059669 !important;
}

.status-normal i {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #10b981;
}

.profile-note {
  margin: 0 22px 22px;
  padding: 11px 12px;
  border-radius: 10px;
  background: #f8fbff;
  color: #8fa0b5;
  font-size: 10.5px;
  line-height: 1.65;
}

.edit-card {
  padding: 24px;
}

.card-heading {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 14px;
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

.edit-desc {
  margin: 13px 0 23px;
  color: #8a99ad;
  font-size: 12px;
  line-height: 1.7;
}

.profile-form :deep(.el-form-item) {
  margin-bottom: 19px;
}

.profile-form :deep(.el-form-item__label) {
  padding-bottom: 6px;
  color: #546278;
  font-size: 12px;
  font-weight: 600;
}

.profile-form :deep(.el-input__wrapper) {
  border-radius: 11px;
  background: #fbfdff;
}

.profile-form .el-button {
  min-width: 125px;
}

.readonly-box {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
  margin-top: 25px;
  padding-top: 20px;
  border-top: 1px dashed #e4ebf3;
}

.readonly-item {
  padding: 11px;
  border-radius: 10px;
  background: #f8fafc;
}

.readonly-item span,
.readonly-item strong {
  display: block;
}

.readonly-item span {
  color: #97a6b7;
  font-size: 10px;
}

.readonly-item strong {
  margin-top: 5px;
  color: #4d5c71;
  font-size: 11.5px;
  font-weight: 600;
}

.access-card {
  margin-top: 18px;
  padding: 23px;
}

.menu-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
  margin-top: 17px;
}

.menu-item {
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 11px;
  border: 1px solid #eef3f8;
  border-radius: 11px;
  background: #fbfdff;
}

.menu-icon {
  display: grid;
  flex: none;
  width: 29px;
  height: 29px;
  place-items: center;
  border-radius: 8px;
  background: #eff6ff;
  color: #3b82f6;
}

.menu-text {
  min-width: 0;
  flex: 1;
}

.menu-text strong,
.menu-text small {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.menu-text strong {
  color: #45546a;
  font-size: 11.5px;
  font-weight: 600;
}

.menu-text small {
  margin-top: 4px;
  color: #a0aebe;
  font-size: 9.5px;
}

.menu-state {
  color: #a5b1c1;
  font-size: 10px;
}

.menu-state.ready {
  color: #059669;
}

@media (max-width: 1100px) {
  .profile-grid {
    grid-template-columns: 1fr;
  }

  .menu-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
</style>
