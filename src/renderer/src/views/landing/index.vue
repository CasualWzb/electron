<template>
  <div class="landing">
    <div class="grid grid-animation"></div>
    <div class="glow glow-animation"></div>
    <div class="content">
      <h1 class="title title-animation">离境退税自动开单系统</h1>
      <p class="subtitle subtitle-animation">云游智行</p>
      <el-button :size="'large'" type="primary" class="start-btn btn-animation" @click="start"
        >开始处理</el-button
      >
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
const router = useRouter()
const start = () => {
  router.push('/wizard')
}
</script>

<style scoped>
.landing {
  position: relative;
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #0f172a;
  /* 首页主色改为 #34f0dc，使主按钮同步为该色 */
  --el-color-primary: #34f0dc;
  /* 统一按钮悬停/激活为同一主色 */
  --el-button-hover-bg-color: #34f0dc;
  --el-button-hover-border-color: #34f0dc;
  --el-button-active-bg-color: #34f0dc;
  --el-button-active-border-color: #34f0dc;
  overflow: hidden;
}
.grid {
  position: absolute;
  inset: 0;
  background-image: repeating-linear-gradient(
      0deg,
      rgba(255, 255, 255, 0.06) 0,
      rgba(255, 255, 255, 0.06) 1px,
      transparent 1px,
      transparent 40px
    ),
    repeating-linear-gradient(
      90deg,
      rgba(255, 255, 255, 0.06) 0,
      rgba(255, 255, 255, 0.06) 1px,
      transparent 1px,
      transparent 40px
    );
  pointer-events: none;
}
/* 网格动画 */
.grid-animation {
  animation: gridMove 15s linear infinite;
  /* 提升z-index确保在背景层 */
  z-index: 0;
  /* 添加轻微透明度变化增强层次感 */
  opacity: 0.9;
}
@keyframes gridMove {
  0% {
    background-position: 0 0;
  }
  100% {
    background-position:
      0 160px,
      160px 0;
  }
}

/* 增强网格线可见度 */
.grid {
  background-image: repeating-linear-gradient(
      0deg,
      rgba(52, 240, 220, 0.1) 0,
      rgba(52, 240, 220, 0.1) 1px,
      transparent 1px,
      transparent 40px
    ),
    repeating-linear-gradient(
      90deg,
      rgba(52, 240, 220, 0.1) 0,
      rgba(52, 240, 220, 0.1) 1px,
      transparent 1px,
      transparent 40px
    );
  /* 添加轻微模糊效果使网格更柔和 */
  filter: blur(0.5px);
}

.glow {
  position: absolute;
  width: 520px;
  height: 520px;
  border-radius: 50%;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  background: radial-gradient(
    circle,
    rgba(46, 109, 251, 0.35) 0%,
    rgba(46, 109, 251, 0.08) 50%,
    transparent 70%
  );
  filter: blur(10px);
}
/* 光晕呼吸动画 */
.glow-animation {
  animation: glowPulse 4s ease-in-out infinite;
}
@keyframes glowPulse {
  0%,
  100% {
    transform: translate(-50%, -50%) scale(1);
    opacity: 0.7;
  }
  50% {
    transform: translate(-50%, -50%) scale(1.05);
    opacity: 1;
  }
}

.content {
  position: relative;
  text-align: center;
  color: #e5e7eb;
  padding: 40px 24px;
}
.title {
  font-size: 40px;
  font-weight: 700;
  letter-spacing: 2px;
  opacity: 0;
  transform: translateY(20px);
}
/* 标题淡入动画 */
.title-animation {
  animation: fadeInUp 0.8s ease forwards 0.2s;
}

.subtitle {
  margin-top: 12px;
  font-size: 16px;
  color: #9ca3af;
  opacity: 0;
  transform: translateY(20px);
}
/* 副标题淡入动画 */
.subtitle-animation {
  animation: fadeInUp 0.8s ease forwards 0.5s;
}

.start-btn {
  margin-top: 28px;
  padding: 12px 36px;
  border-radius: 8px;
  opacity: 0;
  transform: translateY(20px);
  transition: all 0.3s ease;
}
/* 按钮淡入动画 */
.btn-animation {
  animation: fadeInUp 0.8s ease forwards 0.8s;
}
/* 按钮悬停动效 */
.start-btn:hover,
.start-btn:focus,
.start-btn:active {
  background-color: #34f0dc;
  border-color: #34f0dc;
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(52, 240, 220, 0.3);
}

/* 通用淡入上移动画 */
@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
