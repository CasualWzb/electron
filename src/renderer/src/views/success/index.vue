<template>
  <div class="success-container">
    <AdvancedLoading v-if="loading" :loadingText="'正在自动开单，请稍后...'" />

    <div v-else>
      <!-- 增强的背景动画 -->
      <div class="enhanced-background">
        <!-- 渐变背景 -->
        <div class="background-gradient"></div>

        <!-- 波浪动画 -->
        <div class="wave wave-1"></div>
        <div class="wave wave-2"></div>
        <div class="wave wave-3"></div>

        <!-- 发光圆环 -->
        <div class="glow-rings">
          <div class="ring ring-1"></div>
          <div class="ring ring-2"></div>
          <div class="ring ring-3"></div>
        </div>

        <!-- 光束效果 -->
        <div class="light-beams"></div>

        <!-- 网格光效 -->
        <div class="grid-glow"></div>
      </div>

      <!-- 直接在背景上显示内容 - 移除卡片 -->
      <div class="success-content">
        <!-- 成功状态UI -->
        <div v-if="status == '1'" class="status-container">
          <div class="success-icon">
            <div class="icon-circle success">
              <svg width="70" height="70" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
                <polyline points="22 4 12 14.01 9 11.01" />
              </svg>
            </div>
          </div>

          <!-- 成功信息 -->
          <div class="success-message">
            <h1>开单成功！</h1>
            <p>您的退税申请单已成功打印</p>
          </div>

          <!-- 成功状态的返回按钮 -->
          <div class="action-buttons">
            <button class="primary-button" @click="goToWizard">
              继续开单
              <svg
                class="arrow-icon"
                width="16"
                height="16"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
              >
                <path d="M5 12h14" />
                <path d="M12 5l7 7-7 7" />
              </svg>
            </button>
          </div>
        </div>

        <!-- 失败状态UI -->
        <div v-else-if="status == '0'" class="status-container">
          <div class="error-icon">
            <div class="icon-circle error">
              <svg width="70" height="70" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <line x1="18" y1="6" x2="6" y2="18"></line>
                <line x1="6" y1="6" x2="18" y2="18"></line>
              </svg>
            </div>
          </div>

          <!-- 失败信息 -->
          <div class="error-message">
            <h1>开单失败</h1>
            <p>很抱歉，开单过程中遇到了问题</p>
          </div>

          <!-- 返回按钮 -->
          <div class="action-buttons failure-buttons">
            <button class="primary-button error-button" @click="goToWizard">
              点击重试
              <svg
                class="arrow-icon"
                width="16"
                height="16"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
              >
                <path d="M5 12h14" />
                <path d="M12 5l7 7-7 7" />
              </svg>
            </button>

            <button class="primary-button continue-button" @click="goToWizard">
              继续退税
              <svg
                class="arrow-icon"
                width="16"
                height="16"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
              >
                <path d="M5 12h14" />
                <path d="M12 5l7 7-7 7" />
              </svg>
            </button>
          </div>
        </div>
      </div>

      <!-- 增强的装饰粒子 -->
      <div class="decorative-particles">
        <div
          v-for="n in 20"
          :key="n"
          class="particle"
          :style="{ animationDelay: n * 0.3 + 's' }"
        ></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import AdvancedLoading from '@components/AdvancedLoading.vue'
import { updateVoucher } from '@api/passport'

const loading = ref(true)
const router = useRouter()
const status = ref('')
const orderJson = ref({})
// 返回wizard页面
const goToWizard = () => {
  router.push('/wizard')
}

// 监听Python回调
window.pythonCallBack.onPythonCallBack((output) => {
  status.value = output.status
  orderJson.value = output.orderJson
  loading.value = false
  updateVoucher(output).then((res) => {})
})
const retryOpen = () => {
  const payload = JSON.parse(JSON.stringify(orderJson.value))
  window.runScript.run(payload)
}
</script>

<style scoped>
.success-container {
  height: 100vh;
  background-color: #0d121f;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
}

/* 增强的背景动画 */
.enhanced-background {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 1;
  overflow: hidden;
}

/* 波浪动画效果 */
.wave {
  position: absolute;
  width: 200%;
  height: 200%;
  background: linear-gradient(
    135deg,
    rgba(52, 240, 220, 0.05) 0%,
    rgba(52, 240, 220, 0.15) 50%,
    rgba(52, 240, 220, 0.05) 100%
  );
  border-radius: 45%;
  filter: blur(20px);
  animation: waveAnimation 15s ease-in-out infinite;
}

.wave-1 {
  top: -100%;
  left: -50%;
  animation-delay: 0s;
}

.wave-2 {
  top: -100%;
  left: -50%;
  background: linear-gradient(
    135deg,
    rgba(52, 240, 220, 0.08) 0%,
    rgba(52, 240, 220, 0.2) 50%,
    rgba(52, 240, 220, 0.08) 100%
  );
  animation-delay: -3s;
  animation-duration: 20s;
}

.wave-3 {
  top: -100%;
  left: -50%;
  background: linear-gradient(
    135deg,
    rgba(52, 240, 220, 0.1) 0%,
    rgba(52, 240, 220, 0.25) 50%,
    rgba(52, 240, 220, 0.1) 100%
  );
  animation-delay: -6s;
  animation-duration: 25s;
}

/* 发光圆环效果 */
.glow-rings {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  z-index: 2;
}

.ring {
  position: absolute;
  border: 1px solid rgba(52, 240, 220, 0.3);
  border-radius: 50%;
  transform: translate(-50%, -50%);
  animation: ringGrow 8s ease-out infinite;
  opacity: 0;
}

.ring-1 {
  width: 400px;
  height: 400px;
  animation-delay: 0s;
}

.ring-2 {
  width: 500px;
  height: 500px;
  animation-delay: 2s;
}

.ring-3 {
  width: 600px;
  height: 600px;
  animation-delay: 4s;
}

/* 网格光效 */
.grid-glow {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-image: linear-gradient(to right, rgba(52, 240, 220, 0.08) 1px, transparent 1px),
    linear-gradient(to bottom, rgba(52, 240, 220, 0.08) 1px, transparent 1px);
  background-size: 60px 60px;
  animation: gridMove 20s linear infinite;
  opacity: 0.5;
  z-index: 2;
}

/* 背景渐变 */
.background-gradient {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: radial-gradient(circle at center, #1a2540 0%, #0d121f 100%);
  z-index: 1;
}

/* 发光效果 */
.glow-effect {
  position: absolute;
  top: 50%;
  left: 50%;
  width: 400px;
  height: 400px;
  margin-left: -200px;
  margin-top: -200px;
  background: radial-gradient(circle, rgba(52, 240, 220, 0.15) 0%, transparent 70%);
  border-radius: 50%;
  animation: glowPulse 5s ease-in-out infinite;
  z-index: 2;
}

/* 光束效果 */
.light-beams {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 2;
  background-image: linear-gradient(120deg, rgba(52, 240, 220, 0.05) 1px, transparent 1px),
    linear-gradient(60deg, rgba(52, 240, 220, 0.05) 1px, transparent 1px);
  background-size: 80px 46px;
  opacity: 0.6;
  animation: rotateBeams 25s linear infinite;
}

/* 装饰粒子 - 增强版 */
.decorative-particles {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
  z-index: 3;
}

.particle {
  position: absolute;
  background: rgba(52, 240, 220, 0.5);
  border-radius: 50%;
  animation: particleFloat 8s infinite ease-in-out;
}

/* 为20个粒子设置不同的位置和大小 */
.particle:nth-child(1) {
  width: 12px;
  height: 12px;
  top: 10%;
  left: 15%;
}
.particle:nth-child(2) {
  width: 8px;
  height: 8px;
  top: 25%;
  left: 80%;
}
.particle:nth-child(3) {
  width: 15px;
  height: 15px;
  top: 60%;
  left: 25%;
}
.particle:nth-child(4) {
  width: 10px;
  height: 10px;
  top: 85%;
  left: 65%;
}
.particle:nth-child(5) {
  width: 6px;
  height: 6px;
  top: 40%;
  left: 50%;
}
.particle:nth-child(6) {
  width: 14px;
  height: 14px;
  top: 15%;
  left: 70%;
}
.particle:nth-child(7) {
  width: 9px;
  height: 9px;
  top: 70%;
  left: 10%;
}
.particle:nth-child(8) {
  width: 11px;
  height: 11px;
  top: 30%;
  left: 40%;
}
.particle:nth-child(9) {
  width: 7px;
  height: 7px;
  top: 50%;
  left: 90%;
}
.particle:nth-child(10) {
  width: 13px;
  height: 13px;
  top: 80%;
  left: 30%;
}
.particle:nth-child(11) {
  width: 8px;
  height: 8px;
  top: 20%;
  left: 25%;
}
.particle:nth-child(12) {
  width: 10px;
  height: 10px;
  top: 65%;
  left: 75%;
}
.particle:nth-child(13) {
  width: 12px;
  height: 12px;
  top: 45%;
  left: 15%;
}
.particle:nth-child(14) {
  width: 9px;
  height: 9px;
  top: 10%;
  left: 60%;
}
.particle:nth-child(15) {
  width: 11px;
  height: 11px;
  top: 90%;
  left: 40%;
}
.particle:nth-child(16) {
  width: 7px;
  height: 7px;
  top: 35%;
  left: 85%;
}
.particle:nth-child(17) {
  width: 14px;
  height: 14px;
  top: 75%;
  left: 20%;
}
.particle:nth-child(18) {
  width: 8px;
  height: 8px;
  top: 40%;
  left: 60%;
}
.particle:nth-child(19) {
  width: 10px;
  height: 10px;
  top: 25%;
  left: 35%;
}
.particle:nth-child(20) {
  width: 12px;
  height: 12px;
  top: 55%;
  left: 10%;
}

/* 成功内容 - 直接在背景上显示 */
.success-content {
  text-align: center;
  position: relative;
  z-index: 10;
  animation: fadeInUp 1s ease-out;
}

/* 成功图标样式 */
.success-icon {
  margin-bottom: 30px;
  animation:
    fadeInUp 0.8s ease-out,
    floatIcon 6s ease-in-out infinite;
}

.icon-circle {
  width: 140px;
  height: 140px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto;
  animation: bounceIcon 4s ease-in-out infinite;
}

/* 成功状态的图标样式 */
.icon-circle.success {
  background: linear-gradient(135deg, #34f0dc, #66ffe0);
  box-shadow: 0 0 60px rgba(52, 240, 220, 0.6);
  color: #ffffff;
  animation: pulse 2s infinite;
}

.icon-circle svg {
  color: white;
  stroke-width: 2px;
  /* 移除旋转动画 */
}

/* 成功信息样式 */
.success-message {
  margin-bottom: 40px;
  animation: fadeInUp 0.8s ease-out 0.2s both;
}

.success-message h1,
.error-message h1 {
  font-size: 3rem;
  font-weight: 700;
  margin-bottom: 15px;
  letter-spacing: 1px;
}

.success-message h1 {
  color: #34f0dc;
  text-shadow: 0 0 20px rgba(52, 240, 220, 0.5);
  animation: glowText 2s ease-in-out infinite;
}

.error-message h1 {
  color: #ff4d4f;
  text-shadow: 0 0 20px rgba(255, 77, 79, 0.5);
}

.success-message p,
.error-message p {
  font-size: 1.2rem;
  color: #e5e7eb;
  opacity: 0.9;
  line-height: 1.6;
  text-shadow: 0 0 10px rgba(52, 240, 220, 0.3);
}

/* 状态容器样式 */
.status-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
}

/* 成功和错误图标样式 */
.success-icon,
.error-icon {
  margin-bottom: 30px;
  animation:
    fadeInUp 0.8s ease-out,
    floatIcon 6s ease-in-out infinite;
}

/* 状态容器下的按钮样式 */
.status-container .action-buttons {
  margin-top: 40px;
}

/* 失败状态的按钮组样式 */
.failure-buttons {
  display: flex;
  gap: 16px;
  justify-content: center;
  margin-top: 32px;
}

/* 继续退税按钮样式 */
.continue-button {
  background: transparent;
  border: 2px solid #34f0dc;
  color: #34f0dc;
  box-shadow: none;
}

.continue-button:hover {
  background: rgba(52, 240, 220, 0.1);
  box-shadow: 0 4px 12px rgba(52, 240, 220, 0.3);
}

.icon-circle.error {
  background: #ff4d4f; /* 使用不透明的红色背景 */
  box-shadow:
    0 0 20px #ff4d4f,
    0 0 40px #ff4d4f; /* 纯红色阴影 */
  color: #ffffff; /* 文字颜色改为白色，提高对比度 */
}

/* 按钮样式 */
.action-buttons {
  animation: fadeInUp 0.8s ease-out 0.4s both;
}

.primary-button {
  padding: 18px 45px;
  font-size: 1.2rem;
  font-weight: 600;
  color: #162036;
  background: linear-gradient(135deg, #34f0dc, #66ffe0);
  border: none;
  border-radius: 30px;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 6px 20px rgba(52, 240, 220, 0.5);
  display: inline-flex;
  align-items: center;
  gap: 10px;
  animation: pulseButton 3s ease-in-out infinite;
  position: relative;
  overflow: hidden;
}

/* 失败状态下的红色按钮 */
.primary-button.error-button {
  background: #ff4d4f;
  color: #ffffff;
  box-shadow: 0 4px 12px rgba(255, 77, 79, 0.3);
  animation: none;
}

.primary-button.error-button:hover {
  background: #ff7875;
  box-shadow: 0 6px 16px rgba(255, 77, 79, 0.4);
}

.primary-button.error-button:hover::before {
  left: 100%;
}

.primary-button::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
  transition: all 0.5s ease;
}

.primary-button:hover::before {
  left: 100%;
}

.primary-button:hover {
  background: linear-gradient(135deg, #66ffe0, #99fff5);
  transform: translateY(-3px) scale(1.03);
  box-shadow: 0 8px 25px rgba(52, 240, 220, 0.7);
}

.primary-button:active {
  transform: translateY(-1px);
}

.arrow-icon {
  stroke-width: 2.5px;
  animation: arrowPulse 2s ease-in-out infinite;
}

/* 动画定义 */
@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes pulse {
  0% {
    transform: scale(1);
    box-shadow: 0 0 40px rgba(52, 240, 220, 0.5);
  }
  50% {
    transform: scale(1.05);
    box-shadow: 0 0 60px rgba(52, 240, 220, 0.7);
  }
  100% {
    transform: scale(1);
    box-shadow: 0 0 40px rgba(52, 240, 220, 0.5);
  }
}

@keyframes waveAnimation {
  0%,
  100% {
    transform: rotate(0deg) translateY(-25%) scale(1.5);
  }
  50% {
    transform: rotate(180deg) translateY(-25%) scale(1.8);
  }
}

@keyframes ringGrow {
  0% {
    transform: translate(-50%, -50%) scale(0);
    opacity: 1;
  }
  70% {
    opacity: 0.7;
  }
  100% {
    transform: translate(-50%, -50%) scale(1);
    opacity: 0;
  }
}

@keyframes particleFloat {
  0% {
    transform: translateY(0) translateX(0);
    opacity: 0.7;
  }
  25% {
    transform: translateY(-25px) translateX(15px);
    opacity: 0.4;
  }
  50% {
    transform: translateY(0) translateX(-15px);
    opacity: 0.7;
  }
  75% {
    transform: translateY(25px) translateX(10px);
    opacity: 0.4;
  }
  100% {
    transform: translateY(0) translateX(0);
    opacity: 0.7;
  }
}

@keyframes gridMove {
  0% {
    background-position: 0 0;
  }
  100% {
    background-position: 300px 300px;
  }
}

@keyframes floatIcon {
  0%,
  100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-15px);
  }
}

@keyframes bounceIcon {
  0%,
  100% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.05);
  }
}

@keyframes rotateIcon {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

@keyframes glowText {
  0%,
  100% {
    text-shadow: 0 0 20px rgba(52, 240, 220, 0.5);
  }
  50% {
    text-shadow:
      0 0 30px rgba(52, 240, 220, 0.8),
      0 0 40px rgba(52, 240, 220, 0.4);
  }
}

@keyframes textGlowError {
  0%,
  100% {
    text-shadow:
      0 0 10px #ff4d4f,
      0 0 20px #ff4d4f,
      0 0 30px #ff4d4f;
  }
  50% {
    text-shadow:
      0 0 20px #ff4d4f,
      0 0 30px #ff4d4f,
      0 0 40px #ff4d4f;
  }
}

@keyframes pulseButton {
  0%,
  100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-5px);
  }
}

@keyframes arrowPulse {
  0%,
  100% {
    transform: translateX(0);
  }
  50% {
    transform: translateX(5px);
  }
}

@keyframes rippleEffect {
  0% {
    transform: scale(0.5);
    opacity: 0.8;
  }
  100% {
    transform: scale(2);
    opacity: 0;
  }
}

@keyframes glowPulse {
  0%,
  100% {
    transform: scale(1);
    opacity: 0.6;
  }
  50% {
    transform: scale(1.1);
    opacity: 0.8;
  }
}

@keyframes rotateBeams {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .icon-circle {
    width: 120px;
    height: 120px;
  }

  .icon-circle svg {
    width: 60px;
    height: 60px;
  }

  .success-message h1 {
    font-size: 2.5rem;
  }

  .success-message p {
    font-size: 1.1rem;
  }

  .primary-button {
    padding: 16px 40px;
    font-size: 1.1rem;
  }

  .ring-1 {
    width: 300px;
    height: 300px;
  }
  .ring-2 {
    width: 400px;
    height: 400px;
  }
  .ring-3 {
    width: 500px;
    height: 500px;
  }
}

@media (max-width: 480px) {
  .icon-circle {
    width: 100px;
    height: 100px;
  }

  .icon-circle svg {
    width: 50px;
    height: 50px;
  }

  .success-message h1 {
    font-size: 2rem;
  }

  .success-message p {
    font-size: 1rem;
  }

  .primary-button {
    padding: 14px 35px;
    font-size: 1rem;
  }

  .ring-1 {
    width: 250px;
    height: 250px;
  }
  .ring-2 {
    width: 350px;
    height: 350px;
  }
  .ring-3 {
    width: 450px;
    height: 450px;
  }
}
</style>
