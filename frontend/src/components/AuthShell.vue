<template>
  <div class="auth-page">
    <section class="brand-panel">
      <div class="brand-grid"></div>
      <div class="orb orb-one"></div>
      <div class="orb orb-two"></div>
      <div class="orb orb-three"></div>

      <div class="brand-content">
        <div class="brand-top">
          <div class="brand-mark">
            <el-icon :size="22"><Tools /></el-icon>
          </div>
          <div>
            <strong>校园维修服务平台</strong>
            <span>Campus Repair Service</span>
          </div>
        </div>

        <div class="brand-copy">
          <h1>
            让校园维修
            <span>更简单一点</span>
          </h1>
        </div>
      </div>
    </section>

    <section class="form-panel">
      <div class="form-wrap">
        <slot />
      </div>
    </section>
  </div>
</template>

<style scoped>
.auth-page {
  display: grid;
  grid-template-columns: minmax(0, 1.06fr) minmax(470px, 0.94fr);
  min-height: 100vh;
  background: #fff;
}

.brand-panel {
  position: relative;
  overflow: hidden;
  color: #fff;
  background:
    radial-gradient(circle at 85% 15%, rgba(37, 99, 235, 0.38), transparent 32%),
    radial-gradient(circle at 8% 88%, rgba(14, 165, 233, 0.2), transparent 28%),
    linear-gradient(145deg, #07111f 0%, #0a1b35 48%, #12386f 100%);
}

.brand-grid {
  position: absolute;
  inset: 0;
  opacity: 0.35;
  background-image:
    linear-gradient(rgba(148, 163, 184, 0.12) 1px, transparent 1px),
    linear-gradient(90deg, rgba(148, 163, 184, 0.12) 1px, transparent 1px);
  background-size: 64px 64px;
  mask-image: linear-gradient(to bottom, rgba(0, 0, 0, 0.85), transparent 90%);
}

.orb {
  position: absolute;
  border-radius: 50%;
  border: 1px solid rgba(147, 197, 253, 0.22);
}

.orb-one {
  width: 380px;
  height: 380px;
  right: -150px;
  top: -110px;
}

.orb-two {
  width: 220px;
  height: 220px;
  right: 90px;
  top: 220px;
  background: rgba(37, 99, 235, 0.08);
}

.orb-three {
  width: 520px;
  height: 520px;
  left: -290px;
  bottom: -290px;
}

.brand-content {
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  padding: 58px clamp(42px, 6vw, 92px) 46px;
}

.brand-top {
  display: flex;
  align-items: center;
  gap: 13px;
}

.brand-mark {
  display: grid;
  width: 46px;
  height: 46px;
  place-items: center;
  border: 1px solid rgba(191, 219, 254, 0.25);
  border-radius: 14px;
  background: linear-gradient(145deg, #3b82f6, #1d4ed8);
  box-shadow: 0 12px 28px rgba(37, 99, 235, 0.28);
}

.brand-top strong {
  display: block;
  font-size: 18px;
  letter-spacing: 0.02em;
}

.brand-top span {
  display: block;
  margin-top: 4px;
  color: #93a7c4;
  font-size: 11px;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.brand-copy {
  margin: auto 0;
  max-width: 560px;
}

.brand-copy h1 {
  margin: 0;
  font-size: clamp(42px, 5vw, 68px);
  font-weight: 800;
  line-height: 1.14;
  letter-spacing: -0.05em;
}

.brand-copy h1 span {
  display: block;
  color: #7db2ff;
}

.form-panel {
  display: grid;
  place-items: center;
  padding: 46px clamp(34px, 5vw, 78px);
  background: #fff;
}

.form-wrap {
  width: 100%;
  max-width: 455px;
}

@media (max-width: 1080px) {
  .auth-page {
    grid-template-columns: minmax(0, 0.9fr) minmax(440px, 1.1fr);
  }

  .brand-content {
    padding-right: 38px;
    padding-left: 38px;
  }
}

@media (max-width: 840px) {
  .auth-page {
    display: block;
    background: linear-gradient(160deg, #07111f, #12386f 60%, #eff6ff 60.1%);
  }

  .brand-panel {
    background: transparent;
  }

  .brand-content {
    min-height: auto;
    padding: 30px 30px 34px;
  }

  .brand-copy {
    margin: 48px 0 0;
  }

  .form-panel {
    margin: 0 20px 24px;
    padding: 28px;
    border-radius: 22px;
    box-shadow: 0 16px 40px rgba(15, 23, 42, 0.12);
  }
}
</style>
