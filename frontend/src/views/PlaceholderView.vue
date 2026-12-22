<script setup>
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()
</script>

<template>
  <div class="page placeholder-page">
    <section class="surface-card placeholder-card">
      <div class="placeholder-top">
        <span class="placeholder-stage">PHASE {{ route.meta.title ? '01' : '01' }}</span>
        <span class="placeholder-badge">
          <span></span>
          规划中
        </span>
      </div>

      <div class="placeholder-icon">
        <el-icon :size="42">
          <component :is="route.meta.icon || 'Setting'" />
        </el-icon>
      </div>

      <h1>{{ route.meta.title }}</h1>
      <p class="placeholder-module">{{ route.meta.module }}</p>
      <p class="placeholder-desc">
        {{ route.meta.description || '该模块将在后续阶段实现，当前已经为你准备好页面入口与权限框架。' }}
      </p>

      <div class="roadmap-line">
        <div class="roadmap-item done">
          <span class="roadmap-dot"></span>
          <div>
            <strong>01 · 用户与权限管理</strong>
            <small>已上线</small>
          </div>
        </div>
        <span class="roadmap-connector"></span>
        <div class="roadmap-item current">
          <span class="roadmap-dot"></span>
          <div>
            <strong>{{ route.meta.title }}</strong>
            <small>建设中</small>
          </div>
        </div>
      </div>

      <div class="placeholder-actions">
        <el-button type="primary" round @click="router.push('/dashboard')">
          返回工作台
        </el-button>
        <el-button round @click="router.back()">返回上一页</el-button>
      </div>
    </section>
  </div>
</template>

<style scoped>
.placeholder-card {
  padding: 30px 32px 34px;
}

.placeholder-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.placeholder-stage {
  color: #9aabbf;
  font-family: 'Cascadia Code', Consolas, monospace;
  font-size: 10px;
  letter-spacing: 0.16em;
}

.placeholder-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 9px;
  border: 1px solid #e2e8f0;
  border-radius: 999px;
  color: #8494a9;
  font-size: 10.5px;
}

.placeholder-badge span {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #f59e0b;
}

.placeholder-icon {
  display: grid;
  width: 92px;
  height: 92px;
  margin-top: 62px;
  place-items: center;
  border-radius: 26px;
  background: #eff6ff;
  color: #2563eb;
  box-shadow: 0 14px 28px rgba(37, 99, 235, 0.09);
}

.placeholder-card h1 {
  margin: 26px 0 7px;
  color: #172033;
  font-size: 34px;
  font-weight: 800;
  letter-spacing: -0.04em;
}

.placeholder-module {
  margin: 0;
  color: #2563eb;
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.04em;
}

.placeholder-desc {
  max-width: 600px;
  margin: 17px 0 0;
  color: #8291a6;
  font-size: 13px;
  line-height: 1.8;
}

.roadmap-line {
  display: flex;
  align-items: center;
  gap: 12px;
  max-width: 620px;
  margin-top: 37px;
  padding: 17px 18px;
  border: 1px solid #edf3f9;
  border-radius: 14px;
  background: #fbfdff;
}

.roadmap-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.roadmap-item strong,
.roadmap-item small {
  display: block;
}

.roadmap-item strong {
  color: #526276;
  font-size: 11.5px;
  font-weight: 600;
}

.roadmap-item small {
  margin-top: 4px;
  color: #9aa9b9;
  font-size: 10px;
}

.roadmap-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #cbdcf2;
}

.roadmap-item.done .roadmap-dot {
  background: #22c55e;
  box-shadow: 0 0 0 4px rgba(34, 197, 94, 0.11);
}

.roadmap-item.current .roadmap-dot {
  background: #f59e0b;
  box-shadow: 0 0 0 4px rgba(245, 158, 11, 0.11);
}

.roadmap-connector {
  width: 52px;
  height: 1px;
  background: repeating-linear-gradient(
    90deg,
    #cbd9e9 0 4px,
    transparent 4px 8px
  );
}

.placeholder-actions {
  display: flex;
  gap: 9px;
  margin-top: 27px;
}

.placeholder-actions .el-button {
  min-width: 105px;
}
</style>
