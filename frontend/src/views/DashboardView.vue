<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

import http from '../api/http'
import { useAuthStore } from '../stores/auth'
import { formatDateTime, greetingText, todayText } from '../utils/format'

const router = useRouter()
const auth = useAuthStore()

const isAdmin = computed(() => auth.isAdmin)
const loading = ref(false)
const users = ref([])
const logs = ref([])
const greeting = greetingText()
const today = todayText()

const counts = computed(() => {
  const all = users.value
  return {
    total: all.length,
    students: all.filter((item) => item.roleCode === 'STUDENT').length,
    workers: all.filter((item) => item.roleCode === 'WORKER').length,
    admins: all.filter((item) => item.roleCode === 'ADMIN').length,
    disabled: all.filter((item) => item.statusCode === 'DISABLED').length
  }
})

const statCards = computed(() => {
  if (isAdmin.value) {
    return [
      { label: '账号总数', value: counts.value.total, hint: '系统内全部账号', icon: 'User', tone: 'blue' },
      { label: '学生账号', value: counts.value.students, hint: '自主注册的学生', icon: 'Reading', tone: 'green' },
      { label: '维修人员', value: counts.value.workers, hint: '可接收维修工单', icon: 'Tools', tone: 'amber' },
      { label: '管理员', value: counts.value.admins, hint: '拥有平台管理权限', icon: 'UserFilled', tone: 'violet' },
      { label: '已禁用', value: counts.value.disabled, hint: '令牌已全部失效', icon: 'CircleClose', tone: 'red' }
    ]
  }
  return [
    { label: '当前身份', value: auth.role, hint: '由平台管理员分配', icon: 'UserFilled', tone: 'blue' },
    { label: '可访问菜单', value: `${auth.menus.length} 项`, hint: '登录后按角色加载', icon: 'Grid', tone: 'green' },
    { label: '账号状态', value: auth.user?.status || '正常', hint: '状态变化实时生效', icon: 'CircleCheck', tone: 'amber' }
  ]
})

const modules = computed(() => {
  const definitions = [
    {
      id: '01',
      title: '用户与权限管理',
      description: '注册、登录、个人信息、修改密码、账号状态与角色权限',
      icon: 'UserFilled',
      tone: 'blue',
      implemented: true,
      roles: ['STUDENT', 'WORKER', 'ADMIN'],
      path: { ADMIN: '/admin/users', default: '/profile' }
    },
    {
      id: '02',
      title: '设备台账管理',
      description: '设备新增、修改、删除、条件查询与 Excel 批量导入',
      icon: 'Monitor',
      tone: 'green',
      implemented: false,
      roles: ['ADMIN'],
      path: '/devices'
    },
    {
      id: '03',
      title: '报修与工单管理',
      description: '报修、派单、接单、维修记录、验收与状态流转',
      icon: 'Tickets',
      tone: 'amber',
      implemented: false,
      roles: ['STUDENT', 'WORKER', 'ADMIN'],
      path: { ADMIN: '/orders', WORKER: '/worker/orders', STUDENT: '/my-orders' }
    },
    {
      id: '04',
      title: '维修知识库',
      description: '知识条目维护、检索与工单归档生成条目',
      icon: 'Collection',
      tone: 'violet',
      implemented: false,
      roles: ['ADMIN', 'WORKER'],
      path: '/knowledge'
    },
    {
      id: '05',
      title: '统计报表',
      description: '趋势、故障分布、维修时长统计与报表导出',
      icon: 'DataAnalysis',
      tone: 'cyan',
      implemented: false,
      roles: ['ADMIN'],
      path: '/reports'
    },
    {
      id: '06',
      title: '消息通知',
      description: '工单状态变更通知、消息列表与已读处理',
      icon: 'Bell',
      tone: 'red',
      implemented: false,
      roles: ['STUDENT', 'WORKER', 'ADMIN'],
      path: '/messages'
    }
  ]
  return definitions.map((item) => {
    const locked = !item.roles.includes(auth.roleCode)
    const path = typeof item.path === 'string'
      ? item.path
      : item.path[auth.roleCode] || item.path.default
    return {
      ...item,
      locked,
      path,
      status: item.implemented ? '已上线' : '规划中'
    }
  })
})

function openModule(module) {
  if (module.locked) {
    ElMessage.info('当前角色暂未开放该模块')
    return
  }
  router.push(module.path)
}

function goCreate() {
  router.push({ path: '/admin/users', query: { new: '1' } })
}

async function loadAdminData() {
  loading.value = true
  try {
    const [usersResult, logsResult] = await Promise.all([
      http.get('/admin/users'),
      http.get('/admin/logs', { params: { limit: 6 } })
    ])
    users.value = usersResult.data || []
    logs.value = logsResult.data || []
  } catch {
    // 错误提示由 http 拦截器统一展示。
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  if (isAdmin.value) {
    loadAdminData()
  }
})
</script>

<template>
  <div class="page">
    <section class="hero-card">
      <div class="hero-copy">
        <span class="hero-date">{{ today }}</span>
        <h1>{{ greeting }}，{{ auth.displayName }}</h1>
        <p v-if="isAdmin">
          账号与权限管理模块已经上线，当前共有 {{ counts.total }} 个账号在册，
          其中 {{ counts.workers }} 位维修人员、{{ counts.admins }} 位管理员。
        </p>
        <p v-else>
          第一阶段“用户与权限管理”已经可以使用。你当前的菜单与接口权限由角色
          <strong>{{ auth.role }}</strong> 决定。
        </p>
        <div class="hero-tags">
          <span class="hero-tag">身份 · {{ auth.role }}</span>
          <span class="hero-tag">JWT 2 小时有效</span>
          <span class="hero-tag">阶段 01 / 06</span>
        </div>
        <div class="hero-actions">
          <template v-if="isAdmin">
            <el-button type="primary" round @click="goCreate">
              <el-icon><Plus /></el-icon>
              新增账号
            </el-button>
            <el-button round class="ghost-button" @click="router.push('/admin/users')">
              查看账号列表
            </el-button>
          </template>
          <el-button v-else type="primary" round @click="router.push('/profile')">
            完善个人资料
          </el-button>
        </div>
      </div>
      <div class="hero-art" aria-hidden="true">
        <div class="hero-orbit orbit-one"></div>
        <div class="hero-orbit orbit-two"></div>
        <div class="hero-core">
          <el-icon :size="54"><Tools /></el-icon>
        </div>
        <span class="hero-art-label">CRS / 01</span>
      </div>
    </section>

    <section class="stat-grid" :class="{ personal: !isAdmin }" v-loading="loading">
      <div v-for="card in statCards" :key="card.label" class="surface-card stat-card">
        <div class="stat-icon" :class="card.tone">
          <el-icon :size="21"><component :is="card.icon" /></el-icon>
        </div>
        <div class="stat-content">
          <span>{{ card.label }}</span>
          <strong>{{ card.value }}</strong>
          <small>{{ card.hint }}</small>
        </div>
      </div>
    </section>

    <div class="dashboard-grid">
      <section class="surface-card module-panel">
        <div class="panel-head">
          <div>
            <span class="panel-kicker">MODULE ROADMAP</span>
            <h2>平台功能模块</h2>
          </div>
          <span class="panel-note">当前共 {{ modules.length }} 个模块</span>
        </div>
        <div class="module-grid">
          <button
            v-for="item in modules"
            :key="item.id"
            type="button"
            class="module-card"
            :class="{ locked: item.locked, online: item.implemented }"
            @click="openModule(item)"
          >
            <div class="module-top">
              <div class="module-icon" :class="item.tone">
                <el-icon :size="21"><component :is="item.icon" /></el-icon>
              </div>
              <span class="module-number">{{ item.id }}</span>
            </div>
            <div class="module-title-row">
              <h3>{{ item.title }}</h3>
              <el-icon v-if="item.locked" class="lock-icon"><Lock /></el-icon>
            </div>
            <p>{{ item.description }}</p>
            <div class="module-foot">
              <span class="module-status" :class="{ ready: item.implemented }">
                {{ item.status }}
              </span>
              <span class="module-link">
                {{ item.locked ? '暂未开放' : '进入模块' }}
                <el-icon><ArrowRight /></el-icon>
              </span>
            </div>
          </button>
        </div>
      </section>

      <section v-if="isAdmin" class="surface-card side-panel" v-loading="loading">
        <div class="panel-head">
          <div>
            <span class="panel-kicker">AUDIT TRAIL</span>
            <h2>最近操作</h2>
          </div>
          <el-button link type="primary" @click="router.push('/admin/users')">账号管理</el-button>
        </div>
        <div v-if="logs.length" class="log-list">
          <div v-for="log in logs" :key="log.id" class="log-item">
            <span class="log-dot"></span>
            <div class="log-main">
              <div class="log-title">
                <strong>{{ log.action }}</strong>
                <span v-if="log.targetUsername">@{{ log.targetUsername }}</span>
              </div>
              <p>{{ log.detail || '操作人：' + log.operatorName }}</p>
              <small>{{ formatDateTime(log.createdAt) }}</small>
            </div>
          </div>
        </div>
        <el-empty v-else description="暂无操作记录" :image-size="76" />
      </section>

      <section v-else class="surface-card side-panel">
        <div class="panel-head">
          <div>
            <span class="panel-kicker">MY ACCESS</span>
            <h2>我的菜单权限</h2>
          </div>
          <span class="panel-note">按角色加载</span>
        </div>
        <div class="access-list">
          <div v-for="menu in auth.menus" :key="menu.id" class="access-item">
            <span class="access-icon">
              <el-icon><component :is="menu.icon" /></el-icon>
            </span>
            <span class="access-title">{{ menu.title }}</span>
            <span class="access-state" :class="{ ready: menu.implemented }">
              {{ menu.implemented ? '已上线' : '规划中' }}
            </span>
          </div>
        </div>
        <div class="access-tip">
          角色调整后的接口权限立即生效，菜单会在下一次进入系统或刷新页面时按新角色更新。
        </div>
      </section>
    </div>
  </div>
</template>

<style scoped>
.hero-card {
  display: flex;
  position: relative;
  overflow: hidden;
  min-height: 238px;
  padding: 34px 38px;
  border-radius: 22px;
  background:
    radial-gradient(circle at 84% 15%, rgba(96, 165, 250, 0.4), transparent 26%),
    linear-gradient(118deg, #0b1b35 0%, #11366d 55%, #1d4ed8 100%);
  color: #fff;
  box-shadow: 0 18px 44px rgba(15, 45, 100, 0.18);
}

.hero-copy {
  position: relative;
  z-index: 1;
  max-width: 780px;
}

.hero-date {
  color: #9ebeff;
  font-size: 12px;
  letter-spacing: 0.04em;
}

.hero-copy h1 {
  margin: 12px 0 10px;
  font-size: 30px;
  font-weight: 800;
  letter-spacing: -0.035em;
}

.hero-copy p {
  max-width: 700px;
  margin: 0;
  color: #c1d5f5;
  font-size: 13.5px;
  line-height: 1.8;
}

.hero-copy p strong {
  color: #fff;
}

.hero-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 17px;
}

.hero-tag {
  padding: 5px 10px;
  border: 1px solid rgba(147, 197, 253, 0.24);
  border-radius: 999px;
  background: rgba(15, 23, 42, 0.16);
  color: #cfe0fe;
  font-size: 11px;
}

.hero-actions {
  display: flex;
  gap: 10px;
  margin-top: 23px;
}

.hero-actions .el-button {
  border-color: rgba(191, 219, 254, 0.35);
  background: #fff;
  color: #1d4ed8;
}

.hero-actions .el-button--primary {
  border-color: #60a5fa;
  background: #3b82f6;
  color: #fff;
}

.hero-actions .ghost-button {
  border-color: rgba(191, 219, 254, 0.35);
  background: rgba(255, 255, 255, 0.09);
  color: #fff;
}

.hero-art {
  position: absolute;
  right: 44px;
  top: 50%;
  width: 250px;
  height: 250px;
  transform: translateY(-50%);
}

.hero-orbit {
  position: absolute;
  border: 1px solid rgba(147, 197, 253, 0.28);
  border-radius: 50%;
}

.orbit-one {
  inset: 0;
}

.orbit-two {
  inset: 37px;
  background: rgba(37, 99, 235, 0.12);
}

.hero-core {
  display: grid;
  position: absolute;
  inset: 78px;
  place-items: center;
  border: 1px solid rgba(191, 219, 254, 0.28);
  border-radius: 28px;
  background: linear-gradient(145deg, rgba(96, 165, 250, 0.5), rgba(37, 99, 235, 0.28));
  box-shadow: 0 18px 40px rgba(15, 23, 42, 0.22);
  color: #dbeafe;
  transform: rotate(-10deg);
}

.hero-art-label {
  position: absolute;
  right: 4px;
  bottom: 6px;
  color: rgba(191, 219, 254, 0.55);
  font-family: 'Cascadia Code', Consolas, monospace;
  font-size: 10px;
  letter-spacing: 0.2em;
}

.stat-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 14px;
  margin: 18px 0;
}

.stat-grid.personal {
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.stat-card {
  display: flex;
  align-items: flex-start;
  gap: 13px;
  min-height: 118px;
  padding: 18px;
}

.stat-icon {
  display: grid;
  flex: none;
  width: 42px;
  height: 42px;
  place-items: center;
  border-radius: 13px;
}

.stat-icon.blue,
.module-icon.blue {
  background: #eff6ff;
  color: #2563eb;
}

.stat-icon.green,
.module-icon.green {
  background: #ecfdf5;
  color: #059669;
}

.stat-icon.amber,
.module-icon.amber {
  background: #fffbeb;
  color: #d97706;
}

.stat-icon.violet,
.module-icon.violet {
  background: #f5f3ff;
  color: #7c3aed;
}

.stat-icon.red,
.module-icon.red {
  background: #fef2f2;
  color: #dc2626;
}

.module-icon.cyan {
  background: #ecfeff;
  color: #0891b2;
}

.stat-content {
  min-width: 0;
}

.stat-content span,
.stat-content strong,
.stat-content small {
  display: block;
}

.stat-content span {
  color: #7f8fa4;
  font-size: 12px;
}

.stat-content strong {
  margin: 6px 0 4px;
  overflow: hidden;
  color: #0f172a;
  font-size: 25px;
  font-weight: 800;
  letter-spacing: -0.03em;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.stat-content small {
  color: #9aa9ba;
  font-size: 10.5px;
  line-height: 1.4;
}

.dashboard-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.55fr) minmax(280px, 0.85fr);
  gap: 18px;
  align-items: start;
}

.module-panel,
.side-panel {
  padding: 22px;
}

.panel-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 18px;
}

.panel-kicker {
  display: block;
  margin-bottom: 5px;
  color: #8da0ba;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.15em;
}

.panel-head h2 {
  margin: 0;
  color: #172033;
  font-size: 18px;
  font-weight: 700;
}

.panel-note {
  color: #8b9bb0;
  font-size: 11px;
}

.module-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.module-card {
  width: 100%;
  min-height: 178px;
  padding: 16px;
  border: 1px solid #e8eef6;
  border-radius: 14px;
  background: #fbfdff;
  text-align: left;
  cursor: pointer;
  transition: 0.2s ease;
}

.module-card:hover {
  border-color: #bfdbfe;
  background: #fff;
  box-shadow: 0 12px 24px rgba(37, 99, 235, 0.08);
  transform: translateY(-2px);
}

.module-card.locked {
  background: #fafbfc;
}

.module-card.locked:hover {
  border-color: #e2e8f0;
  box-shadow: none;
  transform: none;
}

.module-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.module-icon {
  display: grid;
  width: 38px;
  height: 38px;
  place-items: center;
  border-radius: 11px;
}

.module-number {
  color: #c4d0df;
  font-family: 'Cascadia Code', Consolas, monospace;
  font-size: 11px;
}

.module-title-row {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 13px;
}

.module-title-row h3 {
  margin: 0;
  color: #253248;
  font-size: 14px;
  font-weight: 700;
}

.lock-icon {
  color: #b4c0cf;
}

.module-card p {
  min-height: 37px;
  margin: 7px 0 13px;
  color: #8a99ad;
  font-size: 11.5px;
  line-height: 1.6;
}

.module-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 10px;
  border-top: 1px solid #eef3f8;
}

.module-status {
  color: #a0aebe;
  font-size: 10.5px;
}

.module-status.ready {
  color: #059669;
}

.module-link {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  color: #3b82f6;
  font-size: 10.5px;
}

.module-card.locked .module-link {
  color: #9aa7b7;
}

.log-list {
  display: grid;
  gap: 2px;
}

.log-item {
  display: flex;
  gap: 10px;
  padding: 11px 0;
  border-bottom: 1px solid #f0f4f9;
}

.log-item:last-child {
  border-bottom: none;
}

.log-dot {
  flex: none;
  width: 7px;
  height: 7px;
  margin-top: 5px;
  border-radius: 50%;
  background: #60a5fa;
  box-shadow: 0 0 0 4px #eff6ff;
}

.log-main {
  min-width: 0;
}

.log-title {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 7px;
}

.log-title strong {
  color: #344256;
  font-size: 12.5px;
}

.log-title span {
  color: #2563eb;
  font-size: 11.5px;
}

.log-main p {
  margin: 5px 0 4px;
  color: #8b9bb0;
  font-size: 11.5px;
  line-height: 1.5;
}

.log-main small {
  color: #b1bdcc;
  font-size: 10px;
}

.access-list {
  display: grid;
  gap: 8px;
}

.access-item {
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 10px 11px;
  border-radius: 10px;
  background: #f8fafc;
}

.access-icon {
  display: grid;
  width: 27px;
  height: 27px;
  place-items: center;
  border-radius: 8px;
  background: #eaf2ff;
  color: #3b82f6;
}

.access-title {
  flex: 1;
  color: #425168;
  font-size: 12px;
}

.access-state {
  color: #a2afbf;
  font-size: 10.5px;
}

.access-state.ready {
  color: #059669;
}

.access-tip {
  margin-top: 16px;
  padding: 12px;
  border-radius: 10px;
  background: #f8fbff;
  color: #8a9bb1;
  font-size: 11.5px;
  line-height: 1.7;
}

@media (max-width: 1180px) {
  .stat-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }

  .hero-art {
    opacity: 0.45;
    right: -20px;
  }

  .dashboard-grid {
    grid-template-columns: 1fr;
  }
}
</style>
