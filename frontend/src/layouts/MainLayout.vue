<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { useAuthStore } from '../stores/auth'
import { initialOf } from '../utils/format'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const pageTitle = computed(() => route.meta.title || '工作台')
const userInitial = computed(() => initialOf(auth.displayName))

function isActive(path) {
  return route.path === path
}

async function handleCommand(command) {
  if (command === 'profile') {
    router.push('/profile')
  } else if (command === 'password') {
    router.push('/password')
  } else if (command === 'logout') {
    await auth.logout()
    router.replace('/login')
  }
}
</script>

<template>
  <div class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <div class="brand-mark">
          <el-icon :size="20"><Tools /></el-icon>
        </div>
        <div class="brand-text">
          <h1>校园维修</h1>
          <p>Campus Repair</p>
        </div>
      </div>

      <div class="sidebar-caption">功能导航</div>

      <nav class="nav-list">
        <router-link
          v-for="item in auth.menus"
          :key="item.id"
          :to="item.path"
          class="nav-item"
          :class="{ active: isActive(item.path) }"
        >
          <el-icon :size="18"><component :is="item.icon" /></el-icon>
          <span>{{ item.title }}</span>
          <span v-if="!item.implemented" class="soon-tag">规划</span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <div class="footer-progress">
          <div class="footer-progress-head">
            <span>当前阶段</span>
            <b>01 / 06</b>
          </div>
          <div class="progress-track">
            <div class="progress-bar"></div>
          </div>
          <p>用户与权限管理已上线</p>
        </div>
        <div class="sidebar-user">
          <div class="avatar">{{ userInitial }}</div>
          <div class="sidebar-user-text">
            <strong>{{ auth.displayName }}</strong>
            <span>{{ auth.role }}</span>
          </div>
          <el-icon class="sidebar-user-icon"><Setting /></el-icon>
        </div>
      </div>
    </aside>

    <div class="main-column">
      <header class="topbar">
        <div class="topbar-title">
          <span class="topbar-eyebrow">校园维修服务平台</span>
          <h2>{{ pageTitle }}</h2>
        </div>

        <div class="topbar-actions">
          <div class="stage-chip">
            <span class="stage-dot"></span>
            第一阶段 · 已上线
          </div>
          <div class="role-chip">{{ auth.role }}</div>
          <el-dropdown trigger="click" @command="handleCommand">
            <button type="button" class="user-trigger">
              <span class="avatar avatar-small">{{ userInitial }}</span>
              <span class="user-name">{{ auth.displayName }}</span>
              <el-icon :size="14"><ArrowDown /></el-icon>
            </button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon><User /></el-icon>
                  个人中心
                </el-dropdown-item>
                <el-dropdown-item command="password">
                  <el-icon><Lock /></el-icon>
                  修改密码
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  <el-icon><SwitchButton /></el-icon>
                  退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </header>

      <main class="content">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<style scoped>
.app-shell {
  display: flex;
  min-height: 100vh;
  background: var(--canvas);
}

.sidebar {
  display: flex;
  position: sticky;
  top: 0;
  flex-direction: column;
  flex: none;
  width: 246px;
  height: 100vh;
  padding: 25px 14px 18px;
  border-right: 1px solid rgba(148, 163, 184, 0.11);
  background:
    radial-gradient(circle at 50% -5%, rgba(37, 99, 235, 0.24), transparent 28%),
    linear-gradient(180deg, #0a1120 0%, #0c172a 60%, #08111f 100%);
  color: #cbd5e1;
}

.brand {
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 0 8px;
}

.brand-mark {
  display: grid;
  width: 39px;
  height: 39px;
  place-items: center;
  border-radius: 12px;
  background: linear-gradient(145deg, #3b82f6, #1d4ed8);
  color: #fff;
  box-shadow: 0 10px 22px rgba(37, 99, 235, 0.25);
}

.brand-text h1 {
  margin: 0;
  color: #f8fafc;
  font-size: 17px;
  font-weight: 700;
  letter-spacing: 0.02em;
}

.brand-text p {
  margin: 3px 0 0;
  color: #60728d;
  font-size: 10px;
  letter-spacing: 0.15em;
  text-transform: uppercase;
}

.sidebar-caption {
  margin: 39px 10px 12px;
  color: #5d6e87;
  font-size: 10.5px;
  font-weight: 700;
  letter-spacing: 0.15em;
}

.nav-list {
  flex: 1;
  overflow-y: auto;
  padding: 0 2px;
}

.nav-item {
  display: flex;
  position: relative;
  align-items: center;
  gap: 11px;
  min-height: 43px;
  margin-bottom: 5px;
  padding: 0 12px;
  border: 1px solid transparent;
  border-radius: 11px;
  color: #8797ad;
  font-size: 13.5px;
  transition: 0.18s ease;
}

.nav-item:hover {
  background: rgba(148, 163, 184, 0.08);
  color: #d6e0ee;
}

.nav-item.active {
  border-color: rgba(96, 165, 250, 0.17);
  background: linear-gradient(90deg, rgba(37, 99, 235, 0.3), rgba(37, 99, 235, 0.06));
  color: #fff;
  box-shadow: inset 3px 0 0 #3b82f6;
}

.nav-item.active .el-icon {
  color: #93c5fd;
}

.nav-item .el-icon {
  flex: none;
  color: #75869d;
}

.soon-tag {
  margin-left: auto;
  padding: 2px 7px;
  border-radius: 999px;
  background: rgba(148, 163, 184, 0.1);
  color: #71819a;
  font-size: 10px;
}

.sidebar-footer {
  margin-top: 13px;
  padding-top: 17px;
  border-top: 1px solid rgba(148, 163, 184, 0.12);
}

.footer-progress {
  margin-bottom: 17px;
  padding: 13px 12px;
  border: 1px solid rgba(148, 163, 184, 0.12);
  border-radius: 12px;
  background: rgba(148, 163, 184, 0.04);
}

.footer-progress-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  color: #7788a1;
  font-size: 11px;
}

.footer-progress-head b {
  color: #93c5fd;
  font-family: 'Cascadia Code', Consolas, monospace;
  font-weight: 600;
}

.progress-track {
  height: 4px;
  margin: 10px 0 8px;
  overflow: hidden;
  border-radius: 999px;
  background: rgba(148, 163, 184, 0.13);
}

.progress-bar {
  width: 16.6%;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, #60a5fa, #2563eb);
}

.footer-progress p {
  margin: 0;
  color: #6b7d96;
  font-size: 10.5px;
}

.sidebar-user {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 4px 8px;
}

.sidebar-user-text {
  min-width: 0;
  flex: 1;
}

.sidebar-user-text strong,
.sidebar-user-text span {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.sidebar-user-text strong {
  color: #dbe6f5;
  font-size: 12.5px;
  font-weight: 600;
}

.sidebar-user-text span {
  margin-top: 3px;
  color: #657792;
  font-size: 10.5px;
}

.sidebar-user-icon {
  color: #62748e;
}

.avatar {
  display: grid;
  flex: none;
  width: 38px;
  height: 38px;
  place-items: center;
  border-radius: 12px;
  background: linear-gradient(145deg, #60a5fa, #2563eb);
  color: #fff;
  font-size: 14px;
  font-weight: 700;
  box-shadow: 0 8px 16px rgba(37, 99, 235, 0.18);
}

.avatar-small {
  width: 30px;
  height: 30px;
  border-radius: 9px;
  font-size: 12px;
}

.main-column {
  display: flex;
  min-width: 0;
  flex: 1;
  flex-direction: column;
}

.topbar {
  display: flex;
  position: sticky;
  top: 0;
  z-index: 20;
  align-items: center;
  justify-content: space-between;
  height: 77px;
  padding: 0 31px;
  border-bottom: 1px solid var(--line);
  background: rgba(255, 255, 255, 0.88);
  backdrop-filter: blur(16px);
}

.topbar-eyebrow {
  display: block;
  margin-bottom: 4px;
  color: #93a3b8;
  font-size: 10.5px;
  letter-spacing: 0.12em;
}

.topbar-title h2 {
  margin: 0;
  color: var(--ink);
  font-size: 20px;
  font-weight: 700;
  letter-spacing: -0.01em;
}

.topbar-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.stage-chip {
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 6px 11px;
  border: 1px solid #e2e8f0;
  border-radius: 999px;
  background: #fff;
  color: #64748b;
  font-size: 11px;
}

.stage-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #22c55e;
  box-shadow: 0 0 0 3px rgba(34, 197, 94, 0.12);
}

.role-chip {
  padding: 6px 11px;
  border: 1px solid #dbeafe;
  border-radius: 999px;
  background: #eff6ff;
  color: #1d4ed8;
  font-size: 11.5px;
  font-weight: 600;
}

.user-trigger {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 4px 7px 4px 4px;
  border: none;
  border-radius: 11px;
  background: transparent;
  color: #475569;
  cursor: pointer;
  transition: background 0.18s ease;
}

.user-trigger:hover {
  background: #f1f5f9;
}

.user-name {
  max-width: 110px;
  overflow: hidden;
  color: #334155;
  font-size: 12.5px;
  font-weight: 600;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.content {
  flex: 1;
  min-width: 0;
  padding: 29px 31px 42px;
}

@media (max-width: 1120px) {
  .sidebar {
    width: 218px;
  }

  .topbar,
  .content {
    padding-right: 22px;
    padding-left: 22px;
  }

  .stage-chip {
    display: none;
  }
}
</style>
