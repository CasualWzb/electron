<template>
  <div style="width: 100%">
    <el-form label-position="top">
      <h3 class="panel-title">第二步：上传发票</h3>
      <el-form-item label="上传发票（可多张）">
        <div class="upload-box">
          <div
            v-for="(file, idx) in fileList"
            :key="idx"
            style="width: 148px; height: 148px"
            class="upload-item"
          >
            <el-image
              style="width: 148px; height: 148px"
              :src="file.url"
              show-progress
              :preview-src-list="fileList.map((v) => v.url)"
              fit="cover"
            />
            <div class="mask">
              <div @click="handlePreview(file, idx)">
                <el-icon size="24"><zoom-in /></el-icon>
              </div>
              <div @click="handleDelete(file, idx)">
                <el-icon size="24"><Delete /></el-icon>
              </div>
            </div>
          </div>
          <el-dropdown trigger="click" class="upload-item" v-if="fileList.length < 10">
            <div class="upload-trigger">
              <el-icon><Plus /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="showCamera = true">
                  <el-icon><Camera /></el-icon>
                  拍照
                </el-dropdown-item>
                <el-dropdown-item @click.stop="triggerUpload">
                  <div style="cursor: pointer; display: flex; align-items: center">
                    <el-icon><Upload /></el-icon>
                    <span style="margin-left: 4px">上传图片</span>
                  </div>
                  <!-- 隐藏的上传组件，通过ref触发 -->
                  <el-upload
                    ref="uploadRef"
                    multiple
                    :limit="10"
                    class="hidden-upload"
                    :show-file-list="false"
                    :before-upload="beforeUpload"
                    :on-exceed="onExceed"
                    style="display: none"
                  >
                  </el-upload>
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>

          <!-- 相机组件 -->
          <CameraCapture
            :visible="showCamera"
            :camera-options="cameraOptions"
            @close="handleCameraClose"
            @capture="handleCameraCapture"
            @error="handleCameraError"
          />
        </div>
      </el-form-item>
      <el-card
        v-for="(item, idx) in invoices"
        :label="`发票 ${idx + 1}`"
        :key="idx"
        shadow="never"
        class="invoice-card"
      >
        <template #header>
          <div class="card-header">
            <span style="color: #e5e7eb">发票 {{ idx + 1 }}</span>
            <div class="close-icon">
              <el-icon color="#34f0dc" @click="handleDelete(item, idx)"><Close /></el-icon>
            </div>
          </div>
        </template>
        <div class="invoice-item">
          <div class="label">发票号码：</div>
          <div class="input_val">
            <el-input
              v-model="item.invoiceNo"
              placeholder="发票号码"
              style="flex: 1"
              :size="'large'"
            />
          </div>
        </div>
        <div v-for="(product, index) in item.detailArr" class="invoice-item">
          <div class="label">商品{{ index + 1 }}</div>
          <div class="product-list">
            <div class="product-item">
              <div class="label">商品名</div>
              <el-input
                class="input_val"
                v-model="product.detailName"
                placeholder="商品名"
                style="flex: 1"
                :size="'large'"
              />
            </div>
            <div class="product-item">
              <div class="label">商品数量</div>
              <el-input
                class="input_val"
                v-model="product.detailQuantity"
                placeholder="商品数量"
                style="flex: 1"
                :size="'large'"
              />
            </div>
            <div class="product-item">
              <div class="label">商品单价</div>
              <el-input
                class="input_val"
                v-model="product.discountedAmount"
                placeholder="商品单价"
                style="flex: 1"
                :size="'large'"
              />
            </div>
            <div class="operation">
              <div class="add-icon" @click="handleAddProduct(item, index)">
                <el-icon color="#34f0dc" size="18"><Plus /></el-icon>
              </div>
              <div class="delete-icon" @click="handleDeleteProduct(item, index)">
                <el-icon color="#34f0dc" size="18"><Minus /></el-icon>
              </div>
            </div>
          </div>
        </div>
      </el-card>
    </el-form>
  </div>
  <el-image-viewer
    v-if="showPreview"
    :url-list="fileList.map((v) => v.url)"
    show-progress
    :initial-index="fileIndex"
    @close="showPreview = false"
  />
  <AdvancedLoading v-if="isLoading" />
</template>

<script setup>
import { uploadInvoice } from '@api/passport'
import { ossRequest } from '@utils/oss_request'
import AdvancedLoading from '@components/AdvancedLoading.vue'
import CameraCapture from '@components/CameraCapture.vue'

const invoices = defineModel()
const fileList = ref([])
const isLoading = ref(false)
const showPreview = ref(false)
const fileIndex = ref(0)
const uploadCount = ref(0)
const showCamera = ref(false)
const uploadRef = ref(null)
const cameraOptions = ref({
  width: 1920,
  height: 1080,
  facingMode: 'environment',
  quality: 0.9
})

const handleAddProduct = (item, index) => {
  item.detailArr.splice(index + 1, 0, {
    detailName: '',
    detailQuantity: '',
    detailPrice: ''
  })
}
const handleDeleteProduct = (item, index) => {
  item.detailArr.splice(index, 1)
}

const handlePreview = (file, index) => {
  fileIndex.value = index
  showPreview.value = true
}
const handleDelete = (item, idx) => {
  fileList.value.splice(idx, 1)
  invoices.value = invoices.value.filter((i) => i.invoiceId !== item.invoiceId)
}
const onExceed = (files, fileList) => {
  ElMessage.warning(`最多只能上传 10 张发票`)
}
// 处理相机拍照完成
const handleCameraCapture = async (file) => {
  showCamera.value = false

  if (fileList.value.length >= 10) {
    ElMessage.warning('已达到 10 张上限')
    return
  }

  uploadCount.value = fileList.value.length
  uploadCount.value++
  isLoading.value = true

  try {
    const key = await ossRequest(file, 'taxRefund', 1024 * 4)
    await processInvoiceUpload(key, file)
  } catch (error) {
    isLoading.value = false
    uploadCount.value--
    ElMessage.error('发票上传失败')
  }
}

// 处理相机关闭
const handleCameraClose = () => {
  showCamera.value = false
}

// 处理相机错误
const handleCameraError = (errorData) => {
  ElMessage.error(errorData.message)
}

// 处理发票上传的通用函数
const processInvoiceUpload = (key, file) => {
  return new Promise((resolve, reject) => {
    uploadInvoice({ key })
      .then((res) => {
        if (res.code == 'success') {
          const invoiceNoList = fileList.value.map((v) => v.invoiceNo)
          if (invoiceNoList.includes(res.data.invoiceNo)) {
            ElMessage.warning('发票号码已存在')
            return
          }
          fileList.value.push({
            name: file.name,
            url: URL.createObjectURL(file),
            invoiceId: res.data.invoiceId,
            invoiceNo: res.data.invoiceNo
          })
          invoices.value.push({
            invoiceId: res.data.invoiceId,
            invoiceNo: res.data.invoiceNo,
            checkTrueStatus: res.data.checkTrueStatus,
            detailArr: res.data.detailArr.map((product) => ({
              detailName: product.detailName,
              detailQuantity: product.detailQuantity,
              discountedAmount: product.discountedAmount,
              detailPrice: product.detailPrice,
              detailAmt: product.detailAmt,
              detailNo: product.detailNo
            }))
          })
          resolve()
        } else {
          uploadCount.value--
          reject(new Error('发票上传失败'))
        }
      })
      .catch((error) => {
        uploadCount.value--
        reject(error || new Error('发票上传失败'))
      })
      .finally(() => {
        if (uploadCount.value === fileList.value.length) isLoading.value = false
      })
  })
}

// 触发文件上传对话框
const triggerUpload = () => {
  if (uploadRef.value) {
    // 找到上传组件的input并触发点击
    const input = uploadRef.value.$el.querySelector('input[type="file"]')
    if (input) {
      input.click()
    }
  }
}

const beforeUpload = async (file) => {
  if (fileList.value.length >= 10) {
    ElMessage.warning('已达到 10 张上限')
    return false
  }
  uploadCount.value = fileList.value.length
  uploadCount.value++
  isLoading.value = true
  try {
    const key = await ossRequest(file, 'taxRefund', 1024 * 4)
    await processInvoiceUpload(key, file)
  } catch (error) {
    isLoading.value = false
    uploadCount.value--
    ElMessage.error('发票上传失败')
  }
  return false
}
</script>

<style scoped>
.panel-title {
  font-size: 18px;
  font-weight: 600;
  color: #e5e7eb;
  margin-bottom: 12px;
}
.upload-box {
  display: flex;
  justify-content: start;
  align-items: center;
  flex-wrap: wrap;
}
.upload-item {
  margin-bottom: 24px;
  position: relative;
}
.upload-item + .upload-item {
  margin-left: 12px;
}
.upload-item:nth-child(8n) {
  margin-left: 0;
}
:deep(.el-upload--picture-card) {
  background-color: transparent;
}

.upload-trigger {
  width: 148px;
  height: 148px;
  border: 1px dashed #34f0dc;
  border-radius: 6px;
  display: flex;
  justify-content: center;
  align-items: center;
  cursor: pointer;
  transition: all 0.3s;
  color: #34f0dc;
}

.upload-trigger:hover {
  border-color: #34f0dc;
  background-color: rgba(52, 240, 220, 0.05);
}

.hidden-upload {
  display: inline-block;
}

:deep(.el-dropdown-menu__item) {
  cursor: pointer;
}
.upload-item:hover .mask {
  display: flex;
}
.mask {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.5);
  display: none;
  justify-content: center;
  align-items: center;
  color: #fff;
  cursor: pointer;
}
.mask div {
  margin: 0 10px;
}
.invoice-item {
  display: flex;
  width: 100%;
  margin-top: 24px;
}
.label {
  width: 80px;
  color: #e5e7eb;
}
.input_val {
  width: 300px;
}
.product-list {
  flex: 1;
  display: flex;
  align-items: center;
}

.product-item {
  margin-right: 24px;
}
.product-item .label {
  margin-bottom: 8px;
}
.invoice-card {
  background-color: transparent;
  margin-bottom: 24px;
  border-radius: 12px;
  border: 1px solid rgba(52, 240, 220, 0.2);
  backdrop-filter: blur(10px);
  transition: all 0.3s ease;
}

.invoice-card:hover {
  border-color: rgba(52, 240, 220, 0.5);
}
:deep(.el-card__header) {
  border-bottom: 1px solid rgba(52, 240, 220, 0.2);
}
:deep(.el-card__body) {
  padding: 20px;
  border-radius: 0 0 12px 12px;
}
:deep(.el-dropdown-menu__item:not(.is-disabled):focus),
:deep(.el-dropdown-menu__item:not(.is-disabled):hover) {
  background-color: rgba(52, 240, 220, 0.1);
  color: #34f0dc;
}
.card-header {
  display: flex;
  justify-content: space-between;
}
.card-header .close-icon {
  cursor: pointer;
}
.operation {
  display: flex;
  margin-top: 38px;
}
.operation .add-icon,
.operation .delete-icon {
  cursor: pointer;
}
.operation .add-icon {
  margin-right: 12px;
}
</style>
