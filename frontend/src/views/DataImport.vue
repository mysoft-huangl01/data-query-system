<template>
  <div class="data-import">
    <el-card class="page-card">
      <template #header>
        <div class="card-header">
          <h2 class="card-title">数据导入</h2>
          <div class="header-actions">
            <el-button
              type="success"
              :icon="MagicStick"
              @click="handleGenerateMockData"
              :loading="loading"
            >
              生成模拟数据
            </el-button>
            <el-button
              type="info"
              :icon="Refresh"
              @click="handleRefresh"
              :loading="loading"
            >
              刷新状态
            </el-button>
          </div>
        </div>
      </template>

      <div class="import-content">
        <el-alert
          title="提示"
          type="info"
          :closable="false"
          description="上传的 Excel 文件必须包含以下列：专业工程、业态/核算对象、建筑面积、结构形式、基础类型、层高、指标名称、指标类型、指标值"
          show-icon
          style="margin-bottom: 30px"
        />

        <FileUpload @uploadSuccess="handleUploadSuccess" />

        <el-divider />

        <div v-if="cacheStats" class="cache-stats">
          <h3 class="stats-title">当前数据统计</h3>
          <el-row :gutter="20">
            <el-col :span="12">
              <el-card class="stat-card">
                <el-statistic
                  title="业态数量"
                  :value="cacheStats.business_count"
                  :value-style="{ color: '#409eff' }"
                >
                  <template #prefix>
                    <el-icon><OfficeBuilding /></el-icon>
                  </template>
                </el-statistic>
              </el-card>
            </el-col>
            <el-col :span="12">
              <el-card class="stat-card">
                <el-statistic
                  title="指标数量"
                  :value="cacheStats.indicator_count"
                  :value-style="{ color: '#67c23a' }"
                >
                  <template #prefix>
                    <el-icon><DataLine /></el-icon>
                  </template>
                </el-statistic>
              </el-card>
            </el-col>
          </el-row>

          <el-button
            type="danger"
            :icon="Delete"
            @click="handleClearCache"
            :loading="loading"
            style="margin-top: 30px"
          >
            清空缓存
          </el-button>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Refresh, Delete, OfficeBuilding, DataLine, MagicStick } from '@element-plus/icons-vue'
import FileUpload from '@/components/FileUpload.vue'
import { getUploadStats, clearCache, generateMockData } from '@/api/upload'

const loading = ref(false)
const cacheStats = ref(null)

const fetchStats = async () => {
  try {
    loading.value = true
    const data = await getUploadStats()
    cacheStats.value = data
  } catch (error) {
    console.error('Failed to fetch stats:', error)
    ElMessage.error('获取缓存统计失败')
  } finally {
    loading.value = false
  }
}

const handleRefresh = () => {
  fetchStats()
}

const handleGenerateMockData = async () => {
  try {
    await ElMessageBox.confirm(
      '生成模拟数据将清空当前所有数据，确定要继续吗？',
      '确认生成',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    loading.value = true
    const result = await generateMockData()
    cacheStats.value = {
      business_count: result.businessCount,
      indicator_count: result.indicatorCount
    }
    ElMessage.success(`模拟数据生成成功！${result.businessCount} 个业态，${result.indicatorCount} 个指标`)
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to generate mock data:', error)
      ElMessage.error('生成模拟数据失败')
    }
  } finally {
    loading.value = false
  }
}

const handleClearCache = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要清空所有缓存数据吗？此操作不可恢复！',
      '确认清空',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    loading.value = true
    const data = await clearCache()
    cacheStats.value = data
    ElMessage.success('缓存已清空')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to clear cache:', error)
      ElMessage.error('清空缓存失败')
    }
  } finally {
    loading.value = false
  }
}

const handleUploadSuccess = (result) => {
  fetchStats()
}

onMounted(() => {
  fetchStats()
})
</script>

<style scoped>
.data-import {
  padding: 20px 0;
}

.page-card {
  max-width: 1000px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-title {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #303133;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.import-content {
  padding: 20px 0;
}

.cache-stats {
  margin-top: 40px;
}

.stats-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 20px;
  text-align: center;
}

.stat-card {
  text-align: center;
}

:deep(.el-statistic__head) {
  font-size: 16px;
  color: #909399;
}

:deep(.el-statistic__number) {
  font-size: 32px;
  font-weight: 600;
}
</style>
