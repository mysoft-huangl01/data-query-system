<template>
  <el-card class="cost-summary">
    <template #header>
      <div class="summary-header">
        <span class="title">
          <el-icon><DataAnalysis /></el-icon>
          成本汇总
        </span>
        <el-segmented v-model="displayMode" :options="modeOptions" @change="handleModeChange" />
      </div>
    </template>

    <div v-loading="loading">
      <!-- 模式一：按业态分列 -->
      <div v-if="displayMode === 'mode1' && summaryData">
        <el-table
          :data="mode1TableData"
          border
          stripe
          
          style="width: 100%"
        >
          <el-table-column prop="subjectName" label="科目名称" width="180" fixed="left" align="left">
            <template #default="{ row }">
              <span :style="{ marginLeft: (row.level - 1) * 20 + 'px' }">{{ row.subjectName }}</span>
            </template>
          </el-table-column>

          <el-table-column
            v-for="bt in displayBusinessTypes"
            :key="bt"
            :label="bt"
            align="center"
          >
            <el-table-column label="含税金额(万元)" min-width="120" align="right">
              <template #default="{ row }">
                <span v-if="row.data[bt]">{{ formatMoney(row.data[bt]['含税金额']) }}</span>
                <span v-else>-</span>
              </template>
            </el-table-column>
            <el-table-column label="建筑单方(元/㎡)" min-width="120" align="right">
              <template #default="{ row }">
                <span v-if="row.data[bt]">{{ formatCurrency(row.data[bt]['建筑单方']) }}</span>
                <span v-else>-</span>
              </template>
            </el-table-column>
            <el-table-column label="可售单方(元/㎡)" min-width="120" align="right">
              <template #default="{ row }">
                <span v-if="row.data[bt] && row.data[bt]['可售单方'] > 0">{{ formatCurrency(row.data[bt]['可售单方']) }}</span>
                <span v-else>-</span>
              </template>
            </el-table-column>
          </el-table-column>
        </el-table>
      </div>

      <!-- 模式二：按指标分组 -->
      <div v-else-if="displayMode === 'mode2' && summaryData">
        <el-table
          :data="mode2TableData"
          border
          stripe
          
          style="width: 100%"
        >
          <el-table-column prop="subjectName" label="科目名称" width="180" fixed="left" align="left">
            <template #default="{ row }">
              <span :style="{ marginLeft: (row.level - 1) * 20 + 'px' }">{{ row.subjectName }}</span>
            </template>
          </el-table-column>

          <el-table-column
            v-for="group in displayGroups"
            :key="group"
            :label="group"
            align="center"
          >
            <el-table-column
              v-for="bt in mode2BusinessTypes"
              :key="bt"
              :label="bt"
              min-width="100"
              align="right"
            >
              <template #default="{ row }">
                <span v-if="row.data[group] && row.data[group][bt] !== undefined">{{ formatMoney(row.data[group][bt]) }}</span>
                <span v-else>-</span>
              </template>
            </el-table-column>
          </el-table-column>
        </el-table>
      </div>

      <el-empty v-else description="暂无成本汇总数据" />
    </div>
  </el-card>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { DataAnalysis } from '@element-plus/icons-vue'
import { getCostSummary } from '@/api/query'
import { ElMessage } from 'element-plus'

const props = defineProps({
  filters: {
    type: Object,
    default: () => ({})
  },
  displayMode: {
    type: String,
    default: 'mode1'
  }
})

const emit = defineEmits(['update:displayMode'])

const loading = ref(false)
const summaryData = ref(null)

const displayMode = computed({
  get: () => props.displayMode,
  set: (val) => emit('update:displayMode', val)
})

const modeOptions = [
  { label: '按业态分列', value: 'mode1' },
  { label: '按指标分组', value: 'mode2' }
]

// 科目层级结构定义
const subjectHierarchy = [
  { code: 'A', name: '项目成本', level: 0, parent: null },
  { code: 'A04', name: '建筑安装工程费', level: 1, parent: 'A' },
  { code: 'A0401', name: '地下工程', level: 2, parent: 'A04' },
  { code: 'A040101', name: '基坑围护', level: 3, parent: 'A0401' },
  { code: 'A040102', name: '桩基工程', level: 3, parent: 'A0401' },
  { code: 'A040104', name: '土石方工程', level: 3, parent: 'A0401' },
  { code: 'A040197', name: '其他', level: 3, parent: 'A0401' },
  { code: 'A0402', name: '结构工程', level: 2, parent: 'A04' },
  { code: 'A040201', name: '混凝土结构', level: 3, parent: 'A0402' },
  { code: 'A04020101', name: '钢筋', level: 4, parent: 'A040201' },
  { code: 'A04020102', name: '混凝土', level: 4, parent: 'A040201' },
  { code: 'A04020103', name: '模板', level: 4, parent: 'A040201' },
  { code: 'A040202', name: '钢结构', level: 3, parent: 'A0402' },
  { code: 'A0403', name: '建筑工程', level: 2, parent: 'A04' },
  { code: 'A040301', name: '屋面及防水', level: 3, parent: 'A0403' },
  { code: 'A040302', name: '外墙面', level: 3, parent: 'A0403' },
  { code: 'A040303', name: '地坪', level: 3, parent: 'A0403' },
  { code: 'A040304', name: '砌筑工程', level: 3, parent: 'A0403' },
  { code: 'A040305', name: '内墙面', level: 3, parent: 'A0403' },
  { code: 'A040306', name: '天棚', level: 3, parent: 'A0403' },
  { code: 'A040307', name: '门窗工程', level: 3, parent: 'A0403' },
  { code: 'A040308', name: '栏杆', level: 3, parent: 'A0403' }
]

// 模式一的业务类型
const displayBusinessTypes = computed(() => {
  if (!summaryData.value) return []
  const businessTypes = summaryData.value.business_types || []
  return businessTypes.filter(bt => bt !== '汇总')
})

// 模式二的分组和业务类型
const displayGroups = ['造价成本', '建筑单方', '可售单方']
const mode2BusinessTypes = computed(() => {
  if (!summaryData.value) return []
  const businessTypes = summaryData.value.business_types || []
  const types = businessTypes.filter(bt => bt !== '汇总')
  // 模式二需要显示"汇总"或"平均值"
  return [...types, '汇总']
})

// 模式一表格数据
const mode1TableData = computed(() => {
  if (!summaryData.value) return []

  const data = summaryData.value.data || {}
  return subjectHierarchy.map(subject => ({
    code: subject.code,
    subjectName: subject.name,
    level: subject.level,
    data: data[subject.code] || {}
  }))
})

// 模式二表格数据
const mode2TableData = computed(() => {
  if (!summaryData.value) return []

  const data = summaryData.value.data || {}
  return subjectHierarchy.map(subject => ({
    code: subject.code,
    subjectName: subject.name,
    level: subject.level,
    data: data[subject.code] || {}
  }))
})

// 加载成本汇总数据
const loadCostSummary = async () => {
  try {
    loading.value = true
    console.log('🔄 Loading cost summary...')

    const filters = {
      professional_type: props.filters.professionalType || undefined,
      business_name: props.filters.businessType || undefined
    }

    const response = await getCostSummary(filters, displayMode.value)
    console.log('✅ Cost summary loaded:', response)
    summaryData.value = response.summary

  } catch (error) {
    console.error('❌ Failed to load cost summary:', error)
    ElMessage.error(`加载成本汇总失败: ${error.message}`)
  } finally {
    loading.value = false
  }
}

const handleModeChange = () => {
  loadCostSummary()
}

// 格式化方法
const formatMoney = (value) => {
  if (value === null || value === undefined || value === 0) return '-'
  return (value / 10000).toLocaleString('zh-CN', { maximumFractionDigits: 2 }) + '万'
}

const formatCurrency = (value) => {
  if (value === null || value === undefined || value === 0) return '-'
  return value.toLocaleString('zh-CN', { maximumFractionDigits: 2 })
}



// 监听 filters 变化
watch(() => props.filters, () => {
  loadCostSummary()
}, { deep: true, immediate: true })
</script>

<style lang="scss" scoped>
.cost-summary {
  margin-bottom: 20px;
  box-shadow: var(--el-box-shadow-light);
}

.summary-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.title {
  font-size: 16px;
  font-weight: 600;
  color: var(--el-text-color-primary);
  display: flex;
  align-items: center;
  gap: 8px;
}

:deep(.el-table) {
  font-size: 13px;
  border-radius: var(--el-border-radius-base);
  overflow: hidden;

  th.el-table__cell {
    background-color: var(--el-fill-color-lighter);
    color: var(--el-text-color-primary);
    font-weight: 600;
    text-align: center;
    padding: 10px 0;
  }

  td.el-table__cell {
    padding: 8px 0;
  }

  .el-table__body tr:hover > td {
    background-color: var(--el-table-row-hover-bg-color) !important;
  }
}
</style>
