<template>
  <div style="width: 100%">
    <el-form :model="form" label-position="top" ref="formRef">
      <h3 class="panel-title">第三步：个人信息</h3>
      <el-form-item label="入境日期" required>
        <el-date-picker
          v-model="form.entryDate"
          type="date"
          style="width: 100%"
          placeholder="请选择入境日期"
          :disabled-date="disableFutureDates"
          value-format="YYYY-MM-DD"
          :editable="false"
          :size="'large'"
        />
      </el-form-item>
      <el-form-item label="手机号" required>
        <el-input v-model="form.contact" :size="'large'" placeholder="请输入手机号" />
      </el-form-item>
      <el-form-item label="邮箱">
        <el-input v-model="form.email" :size="'large'" placeholder="请输入邮箱" />
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
const form = defineModel()
const formRef = ref()
const disableFutureDates = (time) => {
  return time.getTime() > new Date().setHours(0, 0, 0, 0)
}
</script>

<style scoped>
.panel-title {
  font-size: 20px;
  font-weight: 600;
  color: #e5e7eb;
  margin-bottom: 12px;
}
</style>
