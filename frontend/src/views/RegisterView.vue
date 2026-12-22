<script setup>
import { nextTick, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Lock, Phone, Postcard, Reading, Tools, User, UserFilled } from '@element-plus/icons-vue'

import http from '../api/http'
import AuthShell from '../components/AuthShell.vue'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()

const formRef = ref()
const loading = ref(false)
const roleOptions = [
  { value: '学生', icon: Reading },
  { value: '维修人员', icon: Tools }
]
const skills = ref(['网络设备', '电脑', '投影', '打印机', '水电设施'])

const form = reactive({
  role: '学生',
  username: '',
  name: '',
  studentNo: '',
  employeeNo: '',
  phone: '',
  password: '',
  confirmPassword: '',
  skillTags: []
})

function validatePassword(_rule, value, callback) {
  if (!value) {
    callback(new Error('请输入密码'))
    return
  }
  if (!/^.{8,16}$/.test(value) || !/[A-Za-z]/.test(value) || !/\d/.test(value)) {
    callback(new Error('密码须为 8-16 位且同时包含字母和数字'))
    return
  }
  callback()
}

function validateConfirm(_rule, value, callback) {
  if (!value) {
    callback(new Error('请再次输入密码'))
    return
  }
  if (value !== form.password) {
    callback(new Error('两次输入的密码不一致'))
    return
  }
  callback()
}

const commonRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 6, max: 20, message: '用户名长度应为 6-20 位', trigger: 'blur' }
  ],
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  phone: [
    { required: true, message: '请输入联系方式', trigger: 'blur' },
    { pattern: /^1\d{10}$/, message: '请输入 11 位手机号', trigger: 'blur' }
  ],
  password: [{ required: true, validator: validatePassword, trigger: 'blur' }],
  confirmPassword: [{ required: true, validator: validateConfirm, trigger: 'blur' }]
}

const rules = {
  ...commonRules,
  studentNo: [
    { required: true, message: '请输入学号', trigger: 'blur' },
    { min: 10, max: 12, message: '学号长度应为 10-12 位', trigger: 'blur' }
  ],
  employeeNo: [
    { required: true, message: '请输入工号', trigger: 'blur' },
    { min: 10, max: 12, message: '工号长度应为 10-12 位', trigger: 'blur' }
  ],
  skillTags: [
    {
      required: true,
      type: 'array',
      message: '请选择技能标签',
      trigger: 'change'
    }
  ]
}

function selectRole(role) {
  if (form.role === role) return
  form.role = role
  if (role === '学生') {
    form.employeeNo = ''
    form.skillTags = []
  } else {
    form.studentNo = ''
  }
  nextTick(() => formRef.value?.clearValidate())
}

async function submit() {
  try {
    await formRef.value?.validate()
  } catch {
    return
  }

  if (form.role === '维修人员' && form.skillTags.length === 0) {
    ElMessage.warning('请选择技能标签')
    return
  }

  loading.value = true
  try {
    const username = form.username.trim()
    const result = await auth.register({
      role: form.role,
      username,
      password: form.password,
      confirmPassword: form.confirmPassword,
      name: form.name.trim(),
      studentNo: form.role === '学生' ? form.studentNo.trim() : null,
      employeeNo: form.role === '维修人员' ? form.employeeNo.trim() : null,
      phone: form.phone.trim(),
      skillTags: form.role === '维修人员' ? form.skillTags : []
    })
    ElMessage.success(result.message || '注册成功')
    router.push({ path: '/login', query: { username } })
  } catch {
    // 错误提示由 http 拦截器统一展示。
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  try {
    const result = await http.get('/meta/options')
    if (Array.isArray(result.data?.skills)) {
      skills.value = result.data.skills
    }
  } catch {
    // 使用内置技能标签兜底。
  }
})
</script>

<template>
  <AuthShell>
    <div class="auth-form">
      <div class="form-heading">
        <h2>注册新账号</h2>
      </div>

      <div class="role-picker">
        <span class="role-picker-label">身份</span>
        <div class="role-options">
          <button
            v-for="option in roleOptions"
            :key="option.value"
            type="button"
            class="role-option"
            :class="{ active: form.role === option.value }"
            :aria-pressed="form.role === option.value"
            @click="selectRole(option.value)"
          >
            <el-icon :size="18"><component :is="option.icon" /></el-icon>
            <span>{{ option.value }}</span>
          </button>
        </div>
      </div>

      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-position="top"
        class="register-form"
        @submit.prevent="submit"
      >
        <el-form-item label="用户名" prop="username">
          <el-input
            v-model="form.username"
            size="large"
            placeholder="6-20 位，登录时使用"
            :prefix-icon="User"
            autocomplete="username"
          />
        </el-form-item>

        <div class="form-grid">
          <el-form-item label="姓名" prop="name">
            <el-input
              v-model="form.name"
              size="large"
              placeholder="请输入姓名"
              :prefix-icon="UserFilled"
            />
          </el-form-item>
          <el-form-item v-if="form.role === '学生'" label="学号" prop="studentNo">
            <el-input
              v-model="form.studentNo"
              size="large"
              placeholder="10-12 位学号"
              :prefix-icon="Postcard"
            />
          </el-form-item>
          <el-form-item v-else label="工号" prop="employeeNo">
            <el-input
              v-model="form.employeeNo"
              size="large"
              placeholder="10-12 位工号"
              :prefix-icon="Postcard"
            />
          </el-form-item>
        </div>

        <el-form-item label="联系方式" prop="phone">
          <el-input
            v-model="form.phone"
            size="large"
            placeholder="请输入 11 位手机号"
            :prefix-icon="Phone"
            maxlength="11"
          />
        </el-form-item>

        <el-form-item
          v-if="form.role === '维修人员'"
          label="技能标签"
          prop="skillTags"
        >
          <el-select
            v-model="form.skillTags"
            multiple
            collapse-tags
            collapse-tags-tooltip
            placeholder="选择技能标签（可多选）"
            class="full-width"
          >
            <el-option v-for="tag in skills" :key="tag" :label="tag" :value="tag" />
          </el-select>
        </el-form-item>

        <div class="form-grid">
          <el-form-item label="密码" prop="password">
            <el-input
              v-model="form.password"
              type="password"
              size="large"
              show-password
              placeholder="8-16 位，含字母和数字"
              :prefix-icon="Lock"
              autocomplete="new-password"
            />
          </el-form-item>
          <el-form-item label="确认密码" prop="confirmPassword">
            <el-input
              v-model="form.confirmPassword"
              type="password"
              size="large"
              show-password
              placeholder="再次输入密码"
              :prefix-icon="Lock"
              autocomplete="new-password"
            />
          </el-form-item>
        </div>

        <el-button
          type="primary"
          size="large"
          native-type="submit"
          :loading="loading"
          class="submit-button"
        >
          注册
        </el-button>
      </el-form>

      <div class="form-footer">
        <span>已有账号？</span>
        <router-link to="/login">返回登录</router-link>
      </div>
    </div>
  </AuthShell>
</template>

<style scoped>
.auth-form {
  animation: page-in 0.35s ease both;
}

.form-heading {
  margin-bottom: 18px;
}

.form-heading h2 {
  margin: 0;
  color: #0f172a;
  font-size: 32px;
  font-weight: 800;
  letter-spacing: -0.035em;
}

.role-picker {
  margin-bottom: 19px;
}

.role-picker-label {
  display: block;
  margin-bottom: 7px;
  color: #546278;
  font-size: 12px;
  font-weight: 600;
}

.role-options {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}

.role-option {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 7px;
  height: 43px;
  border: 1px solid #dfe8f3;
  border-radius: 11px;
  background: #fbfdff;
  color: #64748b;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: 0.18s ease;
}

.role-option:hover {
  border-color: #bfdbfe;
  background: #f8fbff;
  color: #1d4ed8;
}

.role-option.active {
  border-color: #2563eb;
  background: #eff6ff;
  color: #1d4ed8;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.08);
}

.register-form :deep(.el-form-item) {
  margin-bottom: 16px;
}

.register-form :deep(.el-form-item__label) {
  padding-bottom: 5px;
  color: #546278;
  font-size: 12px;
  font-weight: 600;
}

.register-form :deep(.el-input__wrapper) {
  padding: 3px 13px;
  border-radius: 11px;
  background: #fbfdff;
}

.form-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px;
}

.full-width {
  width: 100%;
}

.submit-button {
  width: 100%;
  height: 46px;
  margin-top: 6px;
  border-radius: 11px;
  font-size: 14px;
  letter-spacing: 0.05em;
}

.form-footer {
  margin-top: 23px;
  color: #8492a6;
  font-size: 12.5px;
  text-align: center;
}

.form-footer a {
  margin-left: 4px;
  color: #2563eb;
  font-weight: 600;
}

@media (max-width: 520px) {
  .form-grid {
    grid-template-columns: 1fr;
    gap: 0;
  }
}
</style>
