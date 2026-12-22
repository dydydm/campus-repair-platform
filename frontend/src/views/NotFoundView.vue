<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()
</script>

<template>
  <div class="page not-found">
    <div class="not-found-code">404</div>
    <h1>这个页面暂时找不到</h1>
    <p>你访问的地址可能已经变更，或者对应的功能尚未开放。</p>
    <el-button type="primary" round @click="router.push('/dashboard')">返回工作台</el-button>
  </div>
</template>

<style scoped>
.not-found {
  display: grid;
  min-height: 55vh;
  place-items: center;
  align-content: center;
  text-align: center;
}

.not-found-code {
  color: #dce8f7;
  font-family: 'Cascadia Code', Consolas, monospace;
  font-size: 120px;
  font-weight: 800;
  line-height: 1;
  letter-spacing: -0.08em;
}

.not-found h1 {
  margin: 10px 0 8px;
  color: #243248;
  font-size: 23px;
}

.not-found p {
  margin: 0 0 25px;
  color: #8a99ad;
  font-size: 13px;
}
</style>
