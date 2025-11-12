<template>
  <div class="wizard">
    <el-steps :active="active" finish-status="success" align-center class="wizard-steps">
      <el-step
        title="上传证件"
        description="选择类型，识别并修正信息"
        @click="handleStepClick(0)"
      />
      <el-step
        title="上传发票"
        description="支持多张发票，编辑票据信息"
        @click="handleStepClick(1)"
      />
      <el-step title="个人信息" description="入境日期、手机、邮箱" @click="handleStepClick(2)" />
    </el-steps>

    <div class="panel">
      <div class="step-card" v-show="active === 0">
        <PassPort v-model="passPort" />
      </div>

      <div class="step-card" v-show="active === 1">
        <Invoices v-model="invoices" />
      </div>

      <div class="step-card" v-show="active === 2">
        <UserInfo v-model="userInfo" />
      </div>

      <div class="actions">
        <el-button size="large" @click="prev" v-if="active > 0">上一步</el-button>
        <el-button type="primary" size="large" @click="next" v-if="active < 2">下一步</el-button>
        <el-button type="primary" size="large" v-else @click="finish">完成</el-button>
      </div>
    </div>

    <!-- 使用AdvancedLoading组件 -->
    <AdvancedLoading v-if="isLoading" />
  </div>
</template>

<script setup>
import PassPort from './components/PassPort.vue'
import Invoices from './components/Invoices.vue'
import UserInfo from './components/UserInfo.vue'
import { addVoucher } from '@api/passport'
import AdvancedLoading from '@components/AdvancedLoading.vue'

const active = ref(0)
const isLoading = ref(false)
const router = useRouter()
const passPort = ref({
  idType: 'PASSPORT',
  firstName: '',
  lastName: '',
  idNo: '',
  nationality: ''
})
const invoices = ref([])

const userInfo = ref({
  entryDate: '',
  contact: '',
  email: ''
})

const prev = () => {
  if (active.value > 0) active.value -= 1
}
const next = () => {
  if (active.value === 0) {
    if (!passPort.value.firstName) {
      ElMessage.error('请填写必填项：名字')
      active.value = 0
      return
    }
    if (!passPort.value.lastName) {
      ElMessage.error('请填写必填项：姓氏')
      active.value = 0
      return
    }
    if (!passPort.value.idNo) {
      ElMessage.error('请填写必填项：证件号码')
      active.value = 0
      return
    }
    if (!passPort.value.nationality) {
      ElMessage.error('请填写必填项：国籍')
      active.value = 0
      return
    }
  }
  if (active.value === 1) {
    if (invoices.value.length === 0) {
      ElMessage.error('请上传发票')
      active.value = 1
      return
    }
    let flag = true
    const invoicesNew = JSON.parse(JSON.stringify(invoices.value))
    invoicesNew.forEach((item) => {
      if (!item.invoiceNo) {
        flag = false
      }
      for (const detail of item.detailArr) {
        if (!detail.detailName) {
          flag = false
        }
        if (!detail.detailQuantity) {
          flag = false
        }
        if (!detail.detailPrice) {
          flag = false
        }
      }
    })
    if (!flag) {
      ElMessage.error('请检查发票信息是否完整')
      active.value = 1
      return
    }
  }
  if (active.value < 2) active.value += 1
}

// 处理步骤条点击事件
const handleStepClick = (step) => {
  // 直接更新active状态为点击的步骤索引
  active.value = step
}
const finish = async () => {
  if (!userInfo.value.entryDate || !userInfo.value.contact) {
    ElMessage.error('请填写必填项：入境日期与手机号')
    active.value = 2
    return
  }
  const plainPassPort = JSON.parse(JSON.stringify(passPort.value))
  const plainInvoices = JSON.parse(JSON.stringify(invoices.value))
  const plainUserInfo = JSON.parse(JSON.stringify(userInfo.value))
  const payload = {
    passPort: plainPassPort,
    invoices: plainInvoices,
    userInfo: plainUserInfo
  }

  try {
    isLoading.value = true
    const res = await addVoucher(payload)
    if (res.code === 'success') {
      // 跳转到成功页面
      router.push('/success')
      setTimeout(() => {
        window.runScript.run({ ...payload, voucherId: res.data.voucherId })
      }, 3000)
    } else {
      ElMessage.error('系统异常')
    }
  } catch (error) {
    console.error('提交失败:', error)
    ElMessage.error('提交失败，请重试')
  } finally {
    isLoading.value = false
  }
}
</script>

<style scoped>
.wizard {
  min-height: 100vh;
  padding: 32px 20px;
  /* 局部覆盖 Element Plus 主色，贴近截图中的蓝色 */
  --el-color-primary: #34f0dc;
  /* 统一按钮悬停/聚焦/激活态颜色为同一主色 */
  --el-button-hover-bg-color: #34f0dc;
  --el-button-hover-border-color: #34f0dc;
  --el-button-active-bg-color: #34f0dc;
  --el-button-active-border-color: #34f0dc;
  background: #162036;
}
.panel {
  margin-top: 24px;
  display: flex;
  flex-direction: column;
  align-items: stretch;
}
.step-card {
  width: 100%;
  max-width: 1200px;
  padding: 20px;
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 12px;
  /* 容器背景调浅一些 */
  background: rgba(31, 41, 55, 0.45);
  margin: 0 auto;
  max-height: 75vh;
  overflow-y: auto;
}

/* 自定义滚动条样式 */
.step-card::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

.step-card::-webkit-scrollbar-track {
  background: rgba(31, 41, 55, 0.6);
  border-radius: 4px;
}

.step-card::-webkit-scrollbar-thumb {
  background: rgba(52, 240, 220, 0.3);
  border-radius: 4px;
  transition: background 0.3s ease;
}

.step-card::-webkit-scrollbar-thumb:hover {
  background: rgba(52, 240, 220, 0.5);
}

.step-card::-webkit-scrollbar-corner {
  background: rgba(31, 41, 55, 0.6);
}
.actions {
  width: 100%;
  max-width: 1200px;
  display: flex;
  justify-content: end;
  margin-top: 20px;
  margin-left: auto;
  margin-right: auto;
}

/* 步骤条样式微调：加粗连线、增强蓝色圆点 */
.wizard-steps {
  width: 100%;
}
.wizard-steps :deep(.el-step__icon.is-text) {
  background-color: var(--el-color-primary);
  color: #fff;
}
.wizard-steps :deep(.el-step__line) {
  height: 4px;
}
.wizard-steps :deep(.el-step__title) {
  color: #e5e7eb;
}
.wizard-steps :deep(.el-step__description) {
  color: #9ca3af;
}

/* 主按钮视觉统一为示例蓝，并增加轻微阴影 */
.actions :deep(.el-button--primary) {
  background-color: #34f0dc;
  border-color: #34f0dc;
}
.actions :deep(.el-button--primary:hover),
.actions :deep(.el-button--primary:focus),
.actions :deep(.el-button--primary:active) {
  background-color: #34f0dc;
  border-color: #34f0dc;
}

/* 暗色融合：统一输入与选择控件在暗色背景下的视觉 */
.wizard :deep(.el-input__wrapper),
.wizard :deep(.el-select__wrapper),
.wizard :deep(.el-textarea__inner) {
  background-color: rgba(255, 255, 255, 0.06);
  border: 1px solid #494e59;
  color: #e5e7eb;
}
.wizard :deep(.el-input__wrapper:hover),
.wizard :deep(.el-select__wrapper:hover),
.wizard :deep(.el-textarea__inner:hover),
.wizard :deep(.el-input__wrapper.is-focus),
.wizard :deep(.el-select__wrapper.is-focus),
.wizard :deep(.el-textarea__inner:focus) {
  border-color: #494e59;
}
.wizard :deep(.el-input__inner),
.wizard :deep(.el-select__selected-item),
.wizard :deep(.el-select__input),
.wizard :deep(.el-textarea__inner) {
  color: #e5e7eb;
}
.wizard :deep(.el-form-item__label) {
  color: #e5e7eb;
}
.wizard :deep(.el-input__inner::placeholder),
.wizard :deep(.el-textarea__inner::placeholder) {
  color: #9ca3af;
}
.wizard :deep(.el-step__head.is-success) {
  border-color: #34f0dc;
  color: #34f0dc;
}
</style>
