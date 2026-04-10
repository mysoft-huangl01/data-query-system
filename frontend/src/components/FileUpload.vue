<template>
  <div class="file-upload">
    <el-upload
      class="upload-demo"
      drag
      action="/api/upload/excel"
      :http-request="handleUpload"
      :before-upload="beforeUpload"
      :show-file-list="false"
      accept=".xlsx,.xls"
      :disabled="uploading"
    >
      <el-icon class="el-icon--upload"><upload-filled /></el-icon>
      <div class="el-upload__text">
        拖拽 Excel 文件到此处，或<em>点击上传</em>
      </div>
      <template #tip>
        <div class="el-upload__tip">
          支持 .xlsx 或 .xls 格式的 Excel 文件
        </div>
      </template>
    </el-upload>

    <div v-if="uploading" class="upload-progress">
      <el-progress :percentage="uploadProgress" :status="uploadStatus" />
      <p class="progress-text">{{ progressText }}</p>
    </div>

    <div v-if="uploadResult" class="upload-result">
      <el-result
        :icon="uploadResult.success ? 'success' : 'error'"
        :title="uploadResult.title"
        :sub-title="uploadResult.subtitle"
      />
      <div v-if="uploadResult.success" class="result-stats">
        <el-statistic title="业态数量" :value="uploadResult.businessCount" />
        <el-statistic title="指标数量" :value="uploadResult.indicatorCount" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import { uploadExcel } from '@/api/upload'

const emit = defineEmits(['uploadSuccess'])

const uploading = ref(false)
const uploadProgress = ref(0)
const uploadStatus = ref('success')
const progressText = ref('')
const uploadResult = ref(null)

const beforeUpload = (file) => {
  const isExcel = file.name.endsWith('.xlsx') || file.name.endsWith('.xls')
  if (!isExcel) {
    ElMessage.error('只能上传 .xlsx 或 .xls 格式的 Excel 文件!')
    return false
  }
  const isLt50M = file.size / 1024 / 1024 < 50
  if (!isLt50M) {
    ElMessage.error('文件大小不能超过 50MB!')
    return false
  }
  return true
}

const handleUpload = async (options) => {
  const { file, onProgress } = options

  try {
    uploading.value = true
    uploadProgress.value = 0
    uploadStatus.value = 'success'
    progressText.value = '正在上传文件...'

    const response = await uploadExcel(file)

    uploadResult.value = {
      success: true,
      title: '数据导入成功',
      subtitle: '数据已成功导入到数据库',
      businessCount: response.business_count,
      indicatorCount: response.indicator_count
    }

    ElMessage.success('数据导入成功!')
    emit('uploadSuccess', response)

  } catch (error) {
    console.error('Upload error:', error)
    uploadResult.value = {
      success: false,
      title: '数据导入失败',
      subtitle: error.response?.data?.detail || '上传过程中出现错误'
    }
    ElMessage.error('数据导入失败!')
  } finally {
    uploading.value = false
    uploadProgress.value = 100
  }
}

const resetUpload = () => {
  uploadResult.value = null
  uploadProgress.value = 0
}
</script>

<style scoped>
.file-upload {
  max-width: 800px;
  margin: 0 auto;
  padding: 40px 20px;
}

.upload-demo {
  margin-bottom: 30px;
}

.el-icon--upload {
  font-size: 67px;
  color: #409eff;
  margin-bottom: 16px;
}

.el-upload__text {
  font-size: 16px;
  color: #606266;
  margin-bottom: 10px;
}

.el-upload__tip {
  font-size: 14px;
  color: #909399;
}

.upload-progress {
  margin: 30px 0;
}

.progress-text {
  text-align: center;
  margin-top: 15px;
  color: #606266;
  font-size: 14px;
}

.upload-result {
  margin: 30px 0;
  text-align: center;
}

.result-stats {
  display: flex;
  justify-content: center;
  gap: 50px;
  margin-top: 30px;
}

:deep(.el-upload-dragger) {
  width: 100%;
  min-height: 300px;
}
</style>
