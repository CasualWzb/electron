<template>
  <div class="loading-container" :style="containerStyle">
    <div class="loading-wrapper">
      <!-- 增强版旋转圆环与脉冲效果组合 -->
      <div class="loading-spinner">
        <div class="spinner-ring"></div>
        <div class="spinner-ring spinner-ring-2"></div>
        <div class="spinner-ring spinner-ring-3"></div>
        <div class="spinner-dot"></div>
        <!-- 添加背景光晕效果 -->
        <div class="spinner-glow"></div>
      </div>
      <!-- 添加加载文字提示 -->
      <div class="loading-text">
        <span class="loading-text-content">{{ loadingText }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
const props = defineProps({
  // 是否全屏显示
  fullscreen: {
    type: Boolean,
    default: true
  },
  // 背景透明度
  opacity: {
    type: Number,
    default: 0.95
  },
  // 加载文本
  loadingText: {
    type: String,
    default: '正在处理中...'
  }
})

// 加载文字动画效果
const loadingText = ref(props.loadingText)
const dots = ref('')

// 动态添加省略号效果
onMounted(() => {
  const interval = setInterval(() => {
    dots.value = dots.value.length < 3 ? dots.value + '.' : ''
    loadingText.value = props.loadingText + dots.value
  }, 500)

  // 组件销毁时清除定时器
  return () => clearInterval(interval)
})

// 计算容器样式
const containerStyle = computed(() => {
  const style = {
    backgroundColor: `rgba(22, 32, 54, ${props.opacity})`,
    '--el-color-primary': '#34f0dc'
  }

  if (props.fullscreen) {
    style.position = 'fixed'
    style.top = '0'
    style.left = '0'
    style.zIndex = '9999'
  }

  return style
})
</script>

<style scoped>
.loading-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  position: fixed;
  top: 0px;
  left: 0px;
  right: 0px;
  bottom: 0px;
  z-index: 9999;
  /* 添加背景动态效果 */
  background-image: radial-gradient(circle at center, rgba(52, 240, 220, 0.05) 0%, transparent 70%);
}

.loading-wrapper {
  width: 200px;
  height: 240px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  position: relative;
  animation: wrapperFadeIn 0.5s ease-out;
}

@keyframes wrapperFadeIn {
  from {
    opacity: 0;
    transform: scale(0.9);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
}

.loading-spinner {
  position: relative;
  width: 160px;
  height: 160px;
}

/* 三层旋转圆环 */
.spinner-ring {
  position: absolute;
  width: 100%;
  height: 100%;
  border-radius: 50%;
  border: 3px solid transparent;
  border-top-color: var(--el-color-primary);
  animation: spin 2s linear infinite;
  opacity: 0.8;
  /* 添加光晕效果 */
  box-shadow: 0 0 20px rgba(52, 240, 220, 0.3);
}

.spinner-ring-2 {
  width: 80%;
  height: 80%;
  top: 10%;
  left: 10%;
  border-top-color: rgba(52, 240, 220, 0.7);
  animation-duration: 3s;
  animation-direction: reverse;
  box-shadow: 0 0 15px rgba(52, 240, 220, 0.2);
}

.spinner-ring-3 {
  width: 60%;
  height: 60%;
  top: 20%;
  left: 20%;
  border-top-color: rgba(52, 240, 220, 0.5);
  animation-duration: 4s;
  box-shadow: 0 0 10px rgba(52, 240, 220, 0.1);
}

/* 中心圆点 */
.spinner-dot {
  position: absolute;
  width: 15%;
  height: 15%;
  top: 42.5%;
  left: 42.5%;
  border-radius: 50%;
  background-color: var(--el-color-primary);
  box-shadow:
    0 0 20px var(--el-color-primary),
    0 0 30px var(--el-color-primary),
    0 0 40px var(--el-color-primary);
  animation: pulse 2s ease-in-out infinite;
  /* 添加呼吸光效 */
  filter: blur(1px);
}

/* 旋转动画 */
@keyframes spin {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}

/* 脉冲动画 */
@keyframes pulse {
  0%,
  100% {
    transform: scale(1);
    opacity: 1;
    box-shadow:
      0 0 20px var(--el-color-primary),
      0 0 30px var(--el-color-primary),
      0 0 40px var(--el-color-primary);
  }
  50% {
    transform: scale(1.2);
    opacity: 0.7;
    box-shadow:
      0 0 25px var(--el-color-primary),
      0 0 35px var(--el-color-primary),
      0 0 45px var(--el-color-primary);
  }
}

/* 添加发光效果 */
.spinner-ring::before,
.spinner-ring::after {
  content: '';
  position: absolute;
  width: 100%;
  height: 100%;
  border-radius: 50%;
  border: 3px solid transparent;
  pointer-events: none;
}

.spinner-ring::before {
  border-top-color: rgba(52, 240, 220, 0.3);
  animation: spin 1.5s linear infinite;
  filter: blur(2px);
}

.spinner-ring::after {
  border-bottom-color: rgba(52, 240, 220, 0.2);
  animation: spin 2.5s linear infinite;
  filter: blur(2px);
}

/* 背景光晕效果 */
.spinner-glow {
  position: absolute;
  width: 120%;
  height: 120%;
  top: -10%;
  left: -10%;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(52, 240, 220, 0.2) 0%, transparent 70%);
  animation: glowPulse 3s ease-in-out infinite;
  filter: blur(5px);
}

@keyframes glowPulse {
  0%,
  100% {
    transform: scale(1);
    opacity: 0.5;
  }
  50% {
    transform: scale(1.1);
    opacity: 0.8;
  }
}

/* 加载文字样式 */
.loading-text {
  position: absolute;
  bottom: -40px;
  text-align: center;
  width: 100%;
}

.loading-text-content {
  color: #34f0dc;
  font-size: 16px;
  font-weight: 500;
  opacity: 0;
  animation: textFadeIn 0.8s ease-out 0.5s forwards;
}

@keyframes textFadeIn {
  to {
    opacity: 1;
  }
}
</style>
