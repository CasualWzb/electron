<template>
  <!-- 自定义全屏相机界面 -->
  <div v-if="visible" class="custom-camera-overlay">
    <div class="camera-container">
      <!-- 视频流 -->
      <video ref="videoElement" autoplay playsinline></video>
      <canvas ref="canvasRef" style="display: none"></canvas>

      <!-- 取景框提示 -->
      <div class="viewfinder-frame"></div>

      <!-- 拍照按钮 -->
      <div class="camera-controls">
        <button class="capture-button" type="button" @click="captureImage">
          <span class="capture-icon"></span>
        </button>
      </div>

      <!-- 退出按钮 -->
      <button class="exit-button" type="button" @click="closeCamera">×</button>

      <!-- 拍照闪光灯效果 -->
      <div class="camera-flash" :class="{ 'flash-animation': flashActive }"></div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'CameraCapture',
  props: {
    visible: {
      type: Boolean,
      default: false
    },
    // 相机配置选项
    cameraOptions: {
      type: Object,
      default: () => ({
        width: 1920,
        height: 1080,
        facingMode: 'environment', // 'user' 或 'environment'
        quality: 0.9
      })
    }
  },
  emits: ['close', 'capture', 'error'],
  data() {
    return {
      stream: null,
      videoElement: null,
      canvasRef: null,
      flashActive: false,
      initialized: false
    }
  },
  watch: {
    visible(val) {
      if (val && !this.initialized) {
        // 延迟初始化摄像头，确保DOM已渲染
        setTimeout(() => {
          this.initCamera()
        }, 100)
      } else if (!val && this.stream) {
        this.stopCamera()
      }
    }
  },
  methods: {
    // 初始化相机
    async initCamera() {
      try {
        // 获取用户媒体设备
        const constraints = {
          video: {
            facingMode: { ideal: this.cameraOptions.facingMode },
            width: { ideal: this.cameraOptions.width },
            height: { ideal: this.cameraOptions.height },
            focusMode: 'continuous'
          },
          audio: false
        }

        this.stream = await navigator.mediaDevices.getUserMedia(constraints)
        this.videoElement = this.$refs.videoElement
        this.canvasRef = this.$refs.canvasRef

        if (this.videoElement) {
          this.videoElement.srcObject = this.stream

          // 视频准备就绪时的回调
          this.videoElement.onloadedmetadata = () => {
            this.$nextTick(() => {
              // 可以在这里添加视频元素的进一步调整
            })
          }
        }

        this.initialized = true
      } catch (error) {
        console.error('获取摄像头失败:', error)
        this.$emit('error', { message: '无法访问摄像头，请确保已授予权限', error })
        this.closeCamera()
      }
    },

    // 停止相机
    stopCamera() {
      if (this.stream) {
        this.stream.getTracks().forEach((track) => track.stop())
        this.stream = null
      }
      this.videoElement = null
      this.flashActive = false
      this.initialized = false
    },

    // 拍照
    captureImage(e) {
      // 阻止默认行为，防止表单提交和页面刷新
      if (e) e.preventDefault()

      if (!this.videoElement || !this.canvasRef) return

      try {
        // 触发闪光灯效果
        this.flashActive = true

        // 设置canvas尺寸与视频相同
        const { videoWidth, videoHeight } = this.videoElement
        this.canvasRef.width = videoWidth
        this.canvasRef.height = videoHeight

        // 绘制视频帧到canvas
        const ctx = this.canvasRef.getContext('2d')
        ctx.drawImage(this.videoElement, 0, 0, videoWidth, videoHeight)

        // 转换为blob
        this.canvasRef.toBlob(
          (blob) => {
            if (blob) {
              const file = new File([blob], 'captured_image.jpg', { type: 'image/jpeg' })

              // 闪光灯效果持续500ms后停止
              setTimeout(() => {
                this.flashActive = false

                // 延迟通知父组件，给用户时间看到拍照效果
                setTimeout(() => {
                  this.$emit('capture', file)
                }, 300)
              }, 500)
            }
          },
          'image/jpeg',
          this.cameraOptions.quality
        )
      } catch (error) {
        console.error('拍照失败:', error)
        this.$emit('error', { message: '拍照失败，请重试', error })
        this.flashActive = false
      }
    },

    // 关闭相机
    closeCamera(e) {
      // 阻止默认行为
      if (e) e.preventDefault()

      this.stopCamera()
      this.$emit('close')
    }
  },
  beforeUnmount() {
    // 组件销毁时确保停止相机
    this.stopCamera()
  }
}
</script>

<style scoped>
.custom-camera-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 9999;
  background-color: #000;
}

.camera-container {
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  height: 100vh;
  width: 100vw;
  background-color: #000;
  position: relative;
  overflow: hidden;
}

.camera-container video {
  width: 100%;
  height: 100%;
  object-fit: cover;
  z-index: 1;
}

/* 相机控制区域 */
.camera-controls {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 180px;
  background: linear-gradient(transparent, rgba(0, 0, 0, 0.8));
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 10;
}

/* 拍照按钮 */
.capture-button {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: transparent;
  border: 4px solid white;
  position: relative;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  justify-content: center;
  align-items: center;
  outline: none;
}

.capture-button:hover {
  transform: scale(1.05);
}

.capture-button::before {
  content: '';
  position: absolute;
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background-color: white;
}

/* 退出按钮 */
.exit-button {
  position: absolute;
  top: 50px;
  right: 30px;
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background-color: rgba(0, 0, 0, 0.5);
  color: white;
  border: 2px solid white;
  font-size: 32px;
  cursor: pointer;
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 10;
  transition: all 0.2s ease;
  outline: none;
}

.exit-button:hover {
  background-color: rgba(255, 0, 0, 0.7);
  transform: scale(1.1);
}

/* 拍照动画 */
.camera-flash {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: white;
  opacity: 0;
  z-index: 20;
  pointer-events: none;
}

/* 相机取景框提示 */
.viewfinder-frame {
  position: absolute;
  top: 50%;
  left: 50%;
  width: 80%;
  height: 60%;
  transform: translate(-50%, -50%);
  border: 2px solid rgba(255, 255, 255, 0.5);
  border-radius: 8px;
  z-index: 5;
  pointer-events: none;
}

/* 拍照反馈动画 */
@keyframes captureFlash {
  0% {
    opacity: 0;
  }
  50% {
    opacity: 1;
  }
  100% {
    opacity: 0;
  }
}

.flash-animation {
  animation: captureFlash 0.5s ease-out;
}
</style>
