<script setup>
import { computed, nextTick, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'

import http from '../api/http'
import { useAuthStore } from '../stores/auth'
import { initialOf } from '../utils/format'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()

const loading = ref(false)
const users = ref([])
const filters = reactive({
  keyword: '',
  role: '',
  status: ''
})
const meta = reactive({
  roles: ['学生', '维修人员', '管理员'],
  skills: ['网络设备', '电脑', '投影', '打印机', '水电设施'],
  statuses: ['正常', '禁用']
})

const createVisible = ref(false)
const createFormRef = ref()
const createLoading = ref(false)
const createForm = reactive({
  username: '',
  name: '',
  employeeNo: '',
  phone: '',
  initialPassword: '',
  role: '维修人员',
  skillTags: []
})

const roleVisible = ref(false)
const roleTarget = ref(null)
const roleLoading = ref(false)
const roleForm = reactive({ role: '' })

const createRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 6, max: 20, message: '用户名长度应为 6-20 位', trigger: 'blur' }
  ],
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  employeeNo: [
    { required: true, message: '请输入工号', trigger: 'blur' },
    { min: 10, max: 12, message: '工号长度应为 10-12 位', trigger: 'blur' }
  ],
  phone: [
    { required: true, message: '请输入联系方式', trigger: 'blur' },
    { pattern: /^1\d{10}$/, message: '请输入 11 位手机号', trigger: 'blur' }
  ],
  initialPassword: [
    { required: true, message: '请输入初始密码', trigger: 'blur' },
    { min: 8, max: 16, message: '初始密码长度应为 8-16 位', trigger: 'blur' }
  ],
  role: [{ required: true, message: '请选择角色类型', trigger: 'change' }]
}

const filteredUsers = computed(() => {
  const keyword = filters.keyword.trim().toLowerCase()
  return users.value.filter((user) => {
    const keywordMatched = !keyword
      || [user.username, user.name, user.phone]
        .some((value) => String(value || '').toLowerCase().includes(keyword))
    const roleMatched = !filters.role || user.role === filters.role
    const statusMatched = !filters.status || user.status === filters.status
    return keywordMatched && roleMatched && statusMatched
  })
})

const summary = computed(() => ({
  total: users.value.length,
  active: users.value.filter((user) => user.statusCode === 'ACTIVE').length,
  disabled: users.value.filter((user) => user.statusCode === 'DISABLED').length
}))

function isSelf(user) {
  return user.id === auth.user?.id
}

function roleClass(roleCode) {
  return {
    'role-admin': roleCode === 'ADMIN',
    'role-worker': roleCode === 'WORKER',
    'role-student': roleCode === 'STUDENT'
  }
}

function resetFilters() {
  filters.keyword = ''
  filters.role = ''
  filters.status = ''
}

async function fetchUsers() {
  loading.value = true
  try {
    const result = await http.get('/admin/users')
    users.value = result.data || []
  } catch {
    // 错误提示由 http 拦截器统一展示。
  } finally {
    loading.value = false
  }
}

async function loadMeta() {
  try {
    const result = await http.get('/meta/options')
    Object.assign(meta, result.data || {})
  } catch {
    // 使用页面内置的默认枚举值即可。
  }
}

function resetCreateForm() {
  createForm.username = ''
  createForm.name = ''
  createForm.employeeNo = ''
  createForm.phone = ''
  createForm.initialPassword = ''
  createForm.role = '维修人员'
  createForm.skillTags = []
}

function openCreate() {
  resetCreateForm()
  createVisible.value = true
  nextTick(() => createFormRef.value?.clearValidate())
}

function onRoleChange() {
  if (createForm.role !== '维修人员') {
    createForm.skillTags = []
  }
}

async function submitCreate() {
  try {
    await createFormRef.value?.validate()
  } catch {
    return
  }

  if (createForm.role === '维修人员' && createForm.skillTags.length === 0) {
    ElMessage.warning('请为维修人员选择技能标签')
    return
  }

  createLoading.value = true
  try {
    const result = await http.post('/admin/users', {
      username: createForm.username,
      name: createForm.name,
      employeeNo: createForm.employeeNo,
      phone: createForm.phone,
      initialPassword: createForm.initialPassword,
      role: createForm.role,
      skillTags: createForm.role === '维修人员' ? createForm.skillTags : []
    })
    ElMessage.success(result.message || '账号创建成功')
    createVisible.value = false
    await fetchUsers()
  } catch {
    // 错误提示由 http 拦截器统一展示。
  } finally {
    createLoading.value = false
  }
}

function openRoleDialog(user) {
  roleTarget.value = user
  roleForm.role = user.role
  roleVisible.value = true
}

async function submitRole() {
  if (!roleTarget.value) return
  roleLoading.value = true
  try {
    const result = await http.patch(`/admin/users/${roleTarget.value.id}/role`, {
      role: roleForm.role
    })
    ElMessage.success(result.message || '角色调整成功')
    roleVisible.value = false
    await fetchUsers()
  } catch {
    // 错误提示由 http 拦截器统一展示。
  } finally {
    roleLoading.value = false
  }
}

async function disableUser(user) {
  try {
    const { value } = await ElMessageBox.prompt(
      '账号禁用后，该用户全部会话将立即失效。可填写操作备注，便于后续审计。',
      `禁用账号：${user.name}`,
      {
        confirmButtonText: '确认禁用',
        cancelButtonText: '取消',
        inputPlaceholder: '操作备注（选填，最多 200 字）',
        inputValidator: (input) => !input || input.length <= 200 || '操作备注不能超过 200 字',
        type: 'warning'
      }
    )
    const result = await http.patch(`/admin/users/${user.id}/disable`, {
      remark: value || null
    })
    ElMessage.success(result.message || '账号已禁用')
    await fetchUsers()
  } catch {
    // 用户取消或接口报错（接口报错由拦截器提示）。
  }
}

async function enableUser(user) {
  try {
    await ElMessageBox.confirm(
      '确认恢复该账号的登录权限？已失效的旧令牌不会恢复，用户需要重新登录。',
      '启用账号',
      {
        confirmButtonText: '确认启用',
        cancelButtonText: '取消',
        type: 'success'
      }
    )
    const result = await http.patch(`/admin/users/${user.id}/enable`)
    ElMessage.success(result.message || '账号已启用')
    await fetchUsers()
  } catch {
    // 用户取消或接口报错（接口报错由拦截器提示）。
  }
}

onMounted(async () => {
  await Promise.all([fetchUsers(), loadMeta()])
  if (route.query.new) {
    openCreate()
    router.replace({ path: route.path })
  }
})
</script>

<template>
  <div class="page">
    <div class="page-header">
      <div>
        <div class="eyebrow">USER & ACCESS MANAGEMENT</div>
        <h1 class="page-title">账号管理</h1>
        <p class="page-subtitle">
          管理平台账号、账号状态与角色。角色决定菜单与接口权限，禁用账号会立即使其全部令牌失效。
        </p>
      </div>
      <el-button type="primary" size="large" round @click="openCreate">
        <el-icon><Plus /></el-icon>
        新增账号
      </el-button>
    </div>

    <div class="summary-row">
      <div class="surface-card mini-stat">
        <span>账号总数</span>
        <strong>{{ summary.total }}</strong>
        <small>全部系统账号</small>
      </div>
      <div class="surface-card mini-stat">
        <span>正常账号</span>
        <strong class="success">{{ summary.active }}</strong>
        <small>可正常登录</small>
      </div>
      <div class="surface-card mini-stat">
        <span>禁用账号</span>
        <strong class="danger">{{ summary.disabled }}</strong>
        <small>令牌已失效</small>
      </div>
      <div class="surface-card mini-note">
        <div class="mini-note-icon">
          <el-icon><InfoFilled /></el-icon>
        </div>
        <div>
          <strong>角色权限说明</strong>
          <p>管理员维护账号与设备；维修人员处理工单；学生提交报修。</p>
        </div>
      </div>
    </div>

    <section class="surface-card list-card">
      <div class="list-head">
        <div>
          <span class="list-kicker">ACCOUNTS</span>
          <h2>账号列表</h2>
          <p>当前满足条件 {{ filteredUsers.length }} 个账号</p>
        </div>
        <div class="filters">
          <el-input
            v-model="filters.keyword"
            class="filter-search"
            placeholder="搜索用户名 / 姓名 / 手机号"
            clearable
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
          <el-select v-model="filters.role" class="filter-select" placeholder="角色" clearable>
            <el-option v-for="item in meta.roles" :key="item" :label="item" :value="item" />
          </el-select>
          <el-select v-model="filters.status" class="filter-select" placeholder="状态" clearable>
            <el-option v-for="item in meta.statuses" :key="item" :label="item" :value="item" />
          </el-select>
          <el-button round @click="resetFilters">
            <el-icon><Refresh /></el-icon>
            重置
          </el-button>
        </div>
      </div>

      <el-table
        v-loading="loading"
        :data="filteredUsers"
        row-key="id"
        class="account-table"
        empty-text="没有找到符合条件的账号"
      >
        <el-table-column label="用户" min-width="220">
          <template #default="{ row }">
            <div class="user-cell">
              <span class="user-avatar" :class="roleClass(row.roleCode)">
                {{ initialOf(row.name) }}
              </span>
              <span class="user-info">
                <strong>{{ row.name }}</strong>
                <small>@{{ row.username }}</small>
              </span>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="角色" width="113">
          <template #default="{ row }">
            <span class="role-pill" :class="roleClass(row.roleCode)">{{ row.role }}</span>
          </template>
        </el-table-column>

        <el-table-column label="学号 / 工号" width="142">
          <template #default="{ row }">
            <div class="credential-cell">
              <span>{{ row.studentNo || row.employeeNo || '—' }}</span>
              <small>{{ row.studentNo ? '学号' : row.employeeNo ? '工号' : '未登记' }}</small>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="联系方式" width="136">
          <template #default="{ row }">
            <span class="phone-text">{{ row.phone }}</span>
          </template>
        </el-table-column>

        <el-table-column label="技能标签" min-width="185">
          <template #default="{ row }">
            <div v-if="row.skillTags?.length" class="skill-tags">
              <span v-for="tag in row.skillTags.slice(0, 3)" :key="tag" class="skill-tag">
                {{ tag }}
              </span>
              <span v-if="row.skillTags.length > 3" class="skill-more">
                +{{ row.skillTags.length - 3 }}
              </span>
            </div>
            <span v-else class="empty-value">—</span>
          </template>
        </el-table-column>

        <el-table-column label="状态" width="91">
          <template #default="{ row }">
            <span class="status-text" :class="row.statusCode === 'ACTIVE' ? 'active' : 'disabled'">
              <span class="status-dot"></span>
              {{ row.status }}
            </span>
          </template>
        </el-table-column>

        <el-table-column label="操作" width="186" fixed="right">
          <template #default="{ row }">
            <div class="row-actions">
              <el-button
                v-if="row.statusCode === 'ACTIVE' && !isSelf(row)"
                link
                type="danger"
                @click="disableUser(row)"
              >
                禁用
              </el-button>
              <el-button
                v-if="row.statusCode === 'DISABLED'"
                link
                type="success"
                @click="enableUser(row)"
              >
                启用
              </el-button>
              <span v-if="isSelf(row)" class="self-mark">当前账号</span>
              <el-button link type="primary" @click="openRoleDialog(row)">调整角色</el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </section>

    <el-dialog v-model="createVisible" title="新增账号" width="650px">
      <el-form
        ref="createFormRef"
        :model="createForm"
        :rules="createRules"
        label-position="top"
        class="create-form"
      >
        <div class="dialog-grid">
          <el-form-item label="用户名" prop="username">
            <el-input v-model="createForm.username" placeholder="6-20 位，登录时使用" />
          </el-form-item>
          <el-form-item label="姓名" prop="name">
            <el-input v-model="createForm.name" placeholder="请输入姓名" />
          </el-form-item>
          <el-form-item label="工号" prop="employeeNo">
            <el-input v-model="createForm.employeeNo" placeholder="10-12 位工号" />
          </el-form-item>
          <el-form-item label="联系方式" prop="phone">
            <el-input v-model="createForm.phone" placeholder="11 位手机号" maxlength="11" />
          </el-form-item>
          <el-form-item label="初始密码" prop="initialPassword">
            <el-input
              v-model="createForm.initialPassword"
              type="password"
              show-password
              placeholder="8-16 位"
              autocomplete="new-password"
            />
          </el-form-item>
          <el-form-item label="角色类型" prop="role">
            <el-select v-model="createForm.role" class="full-width" @change="onRoleChange">
              <el-option label="维修人员" value="维修人员" />
              <el-option label="管理员" value="管理员" />
            </el-select>
          </el-form-item>
        </div>
        <el-form-item
          v-if="createForm.role === '维修人员'"
          label="技能标签"
          prop="skillTags"
          required
        >
          <el-select
            v-model="createForm.skillTags"
            multiple
            collapse-tags
            collapse-tags-tooltip
            placeholder="至少选择一项技能"
            class="full-width"
          >
            <el-option v-for="tag in meta.skills" :key="tag" :label="tag" :value="tag" />
          </el-select>
        </el-form-item>
        <p class="dialog-hint">
          账号创建后角色与权限按所选角色生效；维修人员创建时必须填写技能标签。
        </p>
      </el-form>
      <template #footer>
        <el-button round @click="createVisible = false">取消</el-button>
        <el-button type="primary" round :loading="createLoading" @click="submitCreate">
          创建账号
        </el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="roleVisible" title="调整角色" width="430px">
      <div class="role-dialog-target">
        <span class="user-avatar" :class="roleClass(roleTarget?.roleCode)">
          {{ initialOf(roleTarget?.name) }}
        </span>
        <div>
          <strong>{{ roleTarget?.name }}</strong>
          <small>当前角色：{{ roleTarget?.role }}</small>
        </div>
      </div>
      <el-form label-position="top">
        <el-form-item label="新角色">
          <el-select v-model="roleForm.role" class="full-width">
            <el-option v-for="item in meta.roles" :key="item" :label="item" :value="item" />
          </el-select>
        </el-form-item>
      </el-form>
      <p class="dialog-hint">
        角色调整后，接口权限立即按新角色生效；该用户下次进入系统或刷新页面时，菜单会按新角色重新加载。
      </p>
      <template #footer>
        <el-button round @click="roleVisible = false">取消</el-button>
        <el-button type="primary" round :loading="roleLoading" @click="submitRole">
          保存角色
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.summary-row {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 0.75fr)) minmax(280px, 1.5fr);
  gap: 14px;
  margin-bottom: 18px;
}

.mini-stat {
  padding: 17px 19px;
}

.mini-stat span,
.mini-stat strong,
.mini-stat small {
  display: block;
}

.mini-stat span {
  color: #8a9ab0;
  font-size: 11.5px;
}

.mini-stat strong {
  margin: 6px 0 4px;
  color: #172033;
  font-size: 26px;
  font-weight: 800;
  letter-spacing: -0.03em;
}

.mini-stat strong.success {
  color: #059669;
}

.mini-stat strong.danger {
  color: #dc2626;
}

.mini-stat small {
  color: #a6b3c2;
  font-size: 10.5px;
}

.mini-note {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 17px 19px;
}

.mini-note-icon {
  display: grid;
  flex: none;
  width: 37px;
  height: 37px;
  place-items: center;
  border-radius: 11px;
  background: #eff6ff;
  color: #2563eb;
}

.mini-note strong {
  color: #3c4b61;
  font-size: 12px;
}

.mini-note p {
  margin: 4px 0 0;
  color: #8b9aaf;
  font-size: 11px;
  line-height: 1.55;
}

.list-card {
  padding: 21px 21px 6px;
}

.list-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 14px;
}

.list-kicker {
  display: block;
  margin-bottom: 5px;
  color: #91a2b8;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.15em;
}

.list-head h2 {
  margin: 0;
  color: #172033;
  font-size: 19px;
  font-weight: 700;
}

.list-head p {
  margin: 5px 0 0;
  color: #94a3b4;
  font-size: 11px;
}

.filters {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 8px;
}

.filter-search {
  width: 245px;
}

.filter-select {
  width: 112px;
}

.account-table {
  width: 100%;
}

.user-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.user-avatar {
  display: grid;
  flex: none;
  width: 34px;
  height: 34px;
  place-items: center;
  border-radius: 10px;
  font-size: 12px;
  font-weight: 700;
}

.user-avatar.role-admin {
  background: #eef2ff;
  color: #4f46e5;
}

.user-avatar.role-worker {
  background: #ecfdf5;
  color: #059669;
}

.user-avatar.role-student {
  background: #eff6ff;
  color: #2563eb;
}

.user-info {
  min-width: 0;
}

.user-info strong,
.user-info small {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.user-info strong {
  color: #2f3d52;
  font-size: 12.5px;
  font-weight: 600;
}

.user-info small {
  margin-top: 4px;
  color: #9aa8b9;
  font-family: 'Cascadia Code', Consolas, monospace;
  font-size: 10px;
}

.role-pill {
  display: inline-block;
  padding: 4px 9px;
  border-radius: 999px;
  font-size: 10.5px;
  font-weight: 600;
}

.role-pill.role-admin {
  background: #eef2ff;
  color: #4f46e5;
}

.role-pill.role-worker {
  background: #ecfdf5;
  color: #059669;
}

.role-pill.role-student {
  background: #eff6ff;
  color: #2563eb;
}

.credential-cell span,
.credential-cell small {
  display: block;
}

.credential-cell span {
  color: #526277;
  font-size: 11.5px;
}

.credential-cell small {
  margin-top: 3px;
  color: #a6b4c3;
  font-size: 9.5px;
}

.phone-text {
  color: #5a6a80;
  font-size: 11.5px;
}

.skill-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.skill-tag {
  padding: 3px 7px;
  border-radius: 6px;
  background: #f1f5f9;
  color: #64748b;
  font-size: 10px;
}

.skill-more {
  color: #9ca9b9;
  font-size: 10px;
  line-height: 22px;
}

.empty-value {
  color: #b1bdca;
}

.status-text {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 11.5px;
}

.status-text.active {
  color: #059669;
}

.status-text.disabled {
  color: #dc2626;
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: currentColor;
  box-shadow: 0 0 0 3px rgba(22, 163, 74, 0.1);
}

.status-text.disabled .status-dot {
  box-shadow: 0 0 0 3px rgba(220, 38, 38, 0.1);
}

.row-actions {
  display: flex;
  align-items: center;
  gap: 6px;
  white-space: nowrap;
}

.row-actions .el-button {
  margin-left: 0;
  font-size: 11.5px;
}

.self-mark {
  color: #9aa8b8;
  font-size: 10.5px;
}

.dialog-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0 18px;
}

.full-width {
  width: 100%;
}

.create-form :deep(.el-form-item),
.role-dialog-target + .el-form .el-form-item {
  margin-bottom: 15px;
}

.create-form :deep(.el-form-item__label) {
  padding-bottom: 5px;
  color: #526178;
  font-size: 12px;
  font-weight: 600;
}

.dialog-hint {
  margin: 2px 0 0;
  color: #95a3b5;
  font-size: 11px;
  line-height: 1.65;
}

.role-dialog-target {
  display: flex;
  align-items: center;
  gap: 11px;
  margin-bottom: 20px;
  padding: 13px;
  border-radius: 12px;
  background: #f8fafc;
}

.role-dialog-target strong,
.role-dialog-target small {
  display: block;
}

.role-dialog-target strong {
  color: #344256;
  font-size: 12.5px;
}

.role-dialog-target small {
  margin-top: 4px;
  color: #8a9aae;
  font-size: 10.5px;
}

@media (max-width: 1150px) {
  .summary-row {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .list-head {
    align-items: flex-start;
    flex-direction: column;
  }

  .filters {
    justify-content: flex-start;
  }
}
</style>
