<template>
  <div>
    <AdvancedLoading v-if="isLoading" />
    <el-form
      :model="form"
      size="large"
      label-width="auto"
      :label-position="'top'"
      class="full-form"
    >
      <h3 class="panel-title">第一步：上传护照</h3>
      <el-form-item label="证件类型">
        <el-radio-group v-model="form.idType">
          <el-radio label="PASSPORT" size="large" border>普通护照</el-radio>
          <el-radio label="HKM" size="large" border>港澳通行证</el-radio>
          <el-radio label="TWN" size="large" border>台湾旅行证</el-radio>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="上传护照扫描件">
        <div class="upload-container">
          <el-image
            v-if="previewImg"
            style="width: 148px; height: 148px; margin-right: 24px"
            :src="previewImg"
            show-progress
            :preview-src-list="[previewImg]"
            fit="cover"
          />
          <el-dropdown>
            <div class="upload-trigger">
              <el-icon class="plus-icon"><Plus /></el-icon>
              <span class="upload-text">选择上传方式</span>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="handleTakePhoto">
                  <el-icon><Camera /></el-icon>
                  拍照
                </el-dropdown-item>
                <el-dropdown-item @click="handleUpload">
                  <el-icon><Upload /></el-icon>
                  上传图片
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>

          <!-- 隐藏的上传组件 -->
          <el-upload
            ref="uploadRef"
            :auto-upload="true"
            style="display: none"
            :before-upload="beforeUploadVoucher"
          />

          <!-- 使用相机捕获组件 -->
          <CameraCapture
            :visible="showCamera"
            :camera-options="cameraOptions"
            @close="handleCameraClose"
            @capture="handleCameraCapture"
            @error="handleCameraError"
          />
        </div>
      </el-form-item>
      <el-form-item label="名字">
        <el-input v-model="form.firstName" placeholder="请输入名字" />
      </el-form-item>
      <el-form-item label="姓氏">
        <el-input v-model="form.lastName" placeholder="请输入姓氏" />
      </el-form-item>
      <el-form-item label="证件号码">
        <el-input v-model="form.idNo" placeholder="请输入证件号码" />
      </el-form-item>
      <el-form-item label="国籍">
        <el-select v-model="form.nationality" filterable placeholder="请选择国籍">
          <el-option
            v-for="item in countryList"
            :key="item.countryCode"
            :label="item.countryName + '(' + item.countryCode + ')'"
            :value="item.countryCode"
          />
        </el-select>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { getCountryListGroupByCountryId, uploadLicense, uploadInvoice } from '@api/passport'
import axios from 'axios'
import { ossRequest } from '@utils/oss_request'
const form = defineModel()
const uploadedPassPort = ref(false)
const countryList = ref([])
const previewImg = ref(null)

const uploadRef = ref(null)
const showCamera = ref(false)
const cameraOptions = ref({
  width: 1920,
  height: 1080,
  facingMode: 'environment', // 使用后置摄像头
  quality: 0.9
})

const uploadPassPort = () => {
  console.log(uploadRef.value)
  uploadRef.value.handleStart()
}

// 处理拍照
const handleTakePhoto = () => {
  showCamera.value = true
}

// 处理上传
const handleUpload = () => {
  // 触发隐藏的上传组件
  uploadRef.value.$el.querySelector('input[type="file"]').click()
}

// 处理相机关闭
const handleCameraClose = () => {
  showCamera.value = false
}

// 处理相机拍照完成
const handleCameraCapture = (file) => {
  // 停止相机
  showCamera.value = false

  // 调用上传处理函数
  processCapturedImage(file)
}

// 处理相机错误
const handleCameraError = (errorData) => {
  ElMessage.error(errorData.message)
  showCamera.value = false
}

// 处理拍摄的图片
const processCapturedImage = async (file) => {
  isLoading.value = true
  try {
    const key = await ossRequest(file, 'taxRefund', 1024 * 2)
    uploadLicense({
      idType: form.value.idType,
      key: key
    })
      .then((res) => {
        if (res.code == 'success') {
          for (const key in form.value) {
            if (key === 'idType') {
              continue
            }
            form.value[key] = ''
          }
          for (const key in form.value) {
            form.value[key] = res.data[key] ? res.data[key] : form.value[key]
          }
          previewImg.value = URL.createObjectURL(file)
        } else {
          ElMessage.error('护照上传失败')
        }
      })
      .catch(() => {
        ElMessage.error('护照上传失败')
      })
      .finally(() => {
        uploadedPassPort.value = true
        isLoading.value = false
      })
  } catch (error) {
    ElMessage.error('护照上传失败')
    isLoading.value = false
  }
}
// 禁用未来日期
const disableFutureDates = (time) => {
  return time.getTime() > new Date().setHours(0, 0, 0, 0)
}
onMounted(() => {
  getCountryListGroupByCountryId({}).then((res) => {
    countryList.value = res.data
  })
})
// 过滤国籍
const filterCountry = (value, option) => {
  return option.label.toLowerCase().indexOf(value.toLowerCase()) !== -1
}
import AdvancedLoading from '@components/AdvancedLoading.vue'
import CameraCapture from '@components/CameraCapture.vue'
const isLoading = ref(false)

// 上传证件
const beforeUploadVoucher = async (file) => {
  isLoading.value = true
  try {
    const key = await ossRequest(file, 'taxRefund', 1024 * 2)
    uploadLicense({
      idType: form.value.idType,
      key: key
    })
      .then((res) => {
        if (res.code == 'success') {
          for (const key in form.value) {
            if (key === 'idType') {
              continue
            }
            form.value[key] = ''
          }
          for (const key in form.value) {
            form.value[key] = res.data[key] ? res.data[key] : form.value[key]
          }
          // 预览图片
          previewImg.value = URL.createObjectURL(file)
        } else {
          ElMessage.error('护照上传失败')
        }
      })
      .catch(() => {
        ElMessage.error('护照上传失败')
      })
      .finally(() => {
        uploadedPassPort.value = true
        isLoading.value = false
      })
  } catch (error) {
    ElMessage.error('护照上传失败')
    isLoading.value = false
  }
  return false
}
</script>

<style scoped></style>
<style scoped>
.full-form {
  width: 100%;
}
.panel-title {
  font-size: 18px;
  font-weight: 600;
  color: #e5e7eb;
  margin-bottom: 12px;
}
.upload-box :deep(.el-upload-dragger) {
  width: 100%;
  background-color: #1a2335;
  border: 2px dashed rgba(255, 255, 255, 0.12);
  color: #9ca3af;
}
:deep(.el-radio.is-bordered.el-radio--large) {
  border-color: #494e59;
  color: #e5e7eb;
}
:deep(.el-radio.is-bordered.el-radio--large.is-checked) {
  border-color: #34f0dc;
}
:deep(.el-radio.is-bordered.el-radio--large .el-radio__inner) {
  background-color: #e5e7eb;
  border-color: #e5e7eb;
}
:deep(.el-radio.is-bordered.el-radio--large .el-radio__input.is-checked .el-radio__inner) {
  background-color: #34f0dc;
  border-color: #34f0dc;
}
:deep(.el-upload--picture-card) {
  background-color: transparent;
}
.upload-container {
  display: flex;
}

.upload-trigger {
  width: 148px;
  height: 148px;
  border: 1px dashed #494e59;
  border-radius: 4px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s;
  background-color: rgba(255, 255, 255, 0.05);
}

.upload-trigger:hover {
  border-color: #34f0dc;
  background-color: rgba(52, 240, 220, 0.05);
}

.plus-icon {
  font-size: 24px;
  color: #9ca3af;
  margin-bottom: 8px;
}

.upload-text {
  font-size: 14px;
  color: #9ca3af;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
}
.el-select-dropdown__item.is-selected {
  color: #34f0dc !important; /* 选中时的文字颜色（示例：白色） */
}
:deep(.el-dropdown-menu__item:not(.is-disabled):focus),
:deep(.el-dropdown-menu__item:not(.is-disabled):hover) {
  background-color: rgba(52, 240, 220, 0.1);
  color: #34f0dc;
}
</style>
