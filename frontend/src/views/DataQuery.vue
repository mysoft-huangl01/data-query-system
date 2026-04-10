<template>
  <div class="data-query">
    <el-row :gutter="20">
      <!-- 左侧专业工程列表 -->
      <el-col :span="5" class="left-panel">
        <el-card class="engineering-list-card">
          <template #header>
            <div class="list-header">
              <span class="list-title">专业工程</span>
              <el-tag size="small">{{ professionalTypes.length }} 个</el-tag>
            </div>
          </template>

          <el-menu
            :default-active="activeEngineering"
            class="engineering-menu"
            @select="handleEngineeringSelect"
          >
            <el-menu-item index="all">
              <el-icon><List /></el-icon>
              <span>全部专业工程</span>
            </el-menu-item>

            <el-menu-item
              v-for="type in professionalTypes"
              :key="type"
              :index="type"
            >
              <el-icon><Grid /></el-icon>
              <span>{{ type }}</span>
            </el-menu-item>
          </el-menu>

          <div class="engineering-tips">
            <el-text size="small" type="info">
              <el-icon><InfoFilled /></el-icon>
              点击左侧专业工程查看对应数据
            </el-text>
          </div>
        </el-card>

        <!-- 当前选中信息 -->
        <el-card v-if="currentEngineering" class="current-info-card">
          <template #header>
            <span class="info-title">当前查看</span>
          </template>
          <div class="info-content">
            <div class="info-item">
              <span class="info-label">专业工程：</span>
              <el-tag type="primary">{{ currentEngineering }}</el-tag>
            </div>
            <div class="info-item">
              <span class="info-label">指标数量：</span>
              <el-tag type="success">{{ indicatorCount }} 个</el-tag>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 右侧结果展示 -->
      <el-col :span="19" class="right-panel">
        <!-- 筛选面板 -->
        <RightFilterPanel
          :business-types="businessTypes"
          :indicator-types="availableIndicatorTypes"
          :loading="loading"
          @query="handleQuery"
          @reset="handleReset"
          @filterChange="handleFilterChange"
        />

        <!-- 数据表格 -->
        <DataTable
          :pivot-data="pivotData"
          :business-info="businessInfo"
          :loading="loading"
          :show-business-column="true"
        />

        
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'
import {
  List,
  Grid,
  InfoFilled,
  Filter,
  RefreshLeft,
  Search,
  DataAnalysis,
  OfficeBuilding,
  DataLine,
  Document
} from '@element-plus/icons-vue'
import DataTable from '@/components/DataTable.vue'
import RightFilterPanel from '@/components/RightFilterPanel.vue'

import {
  getProfessionalTypes,
  getBusinessTypes,
  getIndicatorTypes,
  getIndicatorNames,
  queryPivot
} from '@/api/query'

const loading = ref(false)
const professionalTypes = ref([])
const businessTypes = ref([])
const indicatorTypes = ref([])
const availableIndicatorTypes = ref([])

const activeEngineering = ref('all')
const currentEngineering = ref('')

const pivotData = ref(null)
const businessInfo = ref({})
const queryResult = ref(false)


const filterForm = ref({
  businessType: '',
  indicatorType: '',
  structureType: '',
  foundationType: '',
  floorCountMin: null,
  floorCountMax: null,
  planningHeightMin: null,
  planningHeightMax: null,
  floorHeightMin: null,
  floorHeightMax: null,
  load: '',
  columnGrid: '',
  hasBasement: '',
  // 新增筛选字段
  projectName: '',
  totalAreaMin: null,
  totalAreaMax: null,
  totalCostMin: null,
  totalCostMax: null,
  costIndexMin: null,
  costIndexMax: null
})

const currentFilter = ref({
  professionalType: '',
  businessType: '',
  indicatorType: '',
  structureType: '',
  foundationType: '',
  floorCountMin: null,
  floorCountMax: null,
  planningHeightMin: null,
  planningHeightMax: null,
  floorHeightMin: null,
  floorHeightMax: null,
  load: '',
  columnGrid: '',
  hasBasement: '',
  // 新增筛选字段
  projectName: '',
  totalAreaMin: null,
  totalAreaMax: null,
  totalCostMin: null,
  totalCostMax: null,
  costIndexMin: null,
  costIndexMax: null
})

const indicatorCount = computed(() => {
  if (!pivotData.value) return 0

  let count = 0
  Object.values(pivotData.value).forEach(indicators => {
    count += Object.keys(indicators).length
  })
  return count
})

const loadDropdownData = async () => {
  try {
    loading.value = true
    console.log('🔄 Loading dropdown data...')

    const [proData, busData, indData] = await Promise.all([
      getProfessionalTypes(),
      getBusinessTypes(),
      getIndicatorTypes()
    ])

    console.log('✅ Dropdown data loaded:', {
      professionalTypes: proData?.types,
      businessTypes: busData?.types,
      indicatorTypes: indData?.types
    })

    if (!proData || !proData.types) {
      throw new Error('专业工程数据格式错误')
    }

    professionalTypes.value = proData.types
    businessTypes.value = busData?.types || []
    indicatorTypes.value = indData?.types || []
    availableIndicatorTypes.value = indData?.types || []

    // 默认加载第一个专业工程的数据
    if (proData.types.length > 0) {
      console.log('🎯 Auto-selecting first professional type:', proData.types[0])
      activeEngineering.value = proData.types[0]
      await handleEngineeringSelect(proData.types[0])
    }

  } catch (error) {
    console.error('❌ Failed to load dropdown data:', error)
    ElMessage.error(`加载筛选选项失败: ${error.message}`)
  } finally {
    loading.value = false
  }
}

const loadIndicatorTypes = async (professionalType) => {
  if (!professionalType) {
    availableIndicatorTypes.value = indicatorTypes.value
    return
  }

  try {
    const data = await getIndicatorNames(professionalType)
    const types = new Set()
    data.names.forEach(name => {
      if (name.includes('含量')) types.add('含量')
      if (name.includes('单价')) types.add('单价')
      if (name.includes('单方')) types.add('单方')
      if (name.includes('建筑单方')) types.add('建筑单方')
    })

    availableIndicatorTypes.value = Array.from(types).sort()

  } catch (error) {
    console.error('Failed to load indicator types:', error)
  }
}

const handleEngineeringSelect = async (engineering) => {
  activeEngineering.value = engineering

  if (engineering === 'all') {
    currentEngineering.value = ''
    currentFilter.value.professionalType = ''
    availableIndicatorTypes.value = indicatorTypes.value
  } else {
    currentEngineering.value = engineering
    currentFilter.value.professionalType = engineering
    await loadIndicatorTypes(engineering)
    // 重置所有筛选条件
    filterForm.value = {
      businessType: '',
      indicatorType: '',
      structureType: '',
      foundationType: '',
      floorCountMin: null,
      floorCountMax: null,
      planningHeightMin: null,
      planningHeightMax: null,
      floorHeightMin: null,
      floorHeightMax: null,
      load: '',
      columnGrid: '',
      hasBasement: '',
      // 新增字段
      projectName: '',
      totalAreaMin: null,
      totalAreaMax: null,
      totalCostMin: null,
      totalCostMax: null,
      costIndexMin: null,
      costIndexMax: null
    }
    Object.assign(currentFilter.value, filterForm.value)
    // 自动触发查询
    await handleQuery()
  }
}

const handleFilterChange = async () => {
  Object.assign(currentFilter.value, filterForm.value)
  console.log('🔄 Filter changed:', currentFilter.value)
  // 自动触发查询
  await handleQuery()
}

const handleQuery = async () => {
  try {
    loading.value = true
    queryResult.value = false

    const filters = {
      professional_type: currentFilter.value.professionalType || undefined,
      business_name: currentFilter.value.businessType || undefined,
      indicator_type: currentFilter.value.indicatorType || undefined,
      structure_type: currentFilter.value.structureType || undefined,
      foundation_type: currentFilter.value.foundationType || undefined,
      floor_count_min: currentFilter.value.floorCountMin || undefined,
      floor_count_max: currentFilter.value.floorCountMax || undefined,
      planning_height_min: currentFilter.value.planningHeightMin || undefined,
      planning_height_max: currentFilter.value.planningHeightMax || undefined,
      floor_height_min: currentFilter.value.floorHeightMin || undefined,
      floor_height_max: currentFilter.value.floorHeightMax || undefined,
      load: currentFilter.value.load || undefined,
      column_grid: currentFilter.value.columnGrid || undefined,
      has_basement: currentFilter.value.hasBasement || undefined,
      // 新增筛选参数
      project_name: currentFilter.value.projectName || undefined,
      total_area_min: currentFilter.value.totalAreaMin || undefined,
      total_area_max: currentFilter.value.totalAreaMax || undefined,
      total_cost_min: currentFilter.value.totalCostMin || undefined,
      total_cost_max: currentFilter.value.totalCostMax || undefined,
      cost_index_min: currentFilter.value.costIndexMin || undefined,
      cost_index_max: currentFilter.value.costIndexMax || undefined
    }

    console.log('🔍 Sending query with filters:', filters)
    const data = await queryPivot(filters)
    console.log('📦 API response received:', data)

    // 验证响应数据结构
    if (!data) {
      console.error('❌ API returned null/undefined')
      ElMessage.error('服务器返回数据为空')
      return
    }

    if (!data.pivot_data) {
      console.error('❌ API response missing pivot_data:', data)
      ElMessage.error('返回数据格式错误：缺少pivot_data')
      return
    }

    if (!data.business_info) {
      console.error('❌ API response missing business_info:', data)
      ElMessage.error('返回数据格式错误：缺少business_info')
      return
    }

    console.log('✅ Data validation passed')
    console.log(`📊 Pivot data entries: ${Object.keys(data.pivot_data).length}`)
    console.log(`📋 Business info entries: ${Object.keys(data.business_info).length}`)

    pivotData.value = data.pivot_data
    businessInfo.value = data.business_info
    queryResult.value = true

    if (Object.keys(data.pivot_data).length === 0) {
      ElMessage.warning('未找到符合条件的数据')
    } else {
      console.log('✅ Query successful, data should be displayed')
    }

  } catch (error) {
    console.error('❌ Query failed with error:', error)
    console.error('Error details:', {
      message: error.message,
      response: error.response?.data,
      status: error.response?.status
    })
    ElMessage.error(`查询失败: ${error.message}`)
  } finally {
    loading.value = false
  }
}

const handleReset = () => {
  filterForm.value = {
    businessType: '',
    indicatorType: '',
    structureType: '',
    foundationType: '',
    floorCountMin: null,
    floorCountMax: null,
    planningHeightMin: null,
    planningHeightMax: null,
    floorHeightMin: null,
    floorHeightMax: null,
    load: '',
    columnGrid: '',
    hasBasement: '',
    // 新增字段
    projectName: '',
    totalAreaMin: null,
    totalAreaMax: null,
    totalCostMin: null,
    totalCostMax: null,
    costIndexMin: null,
    costIndexMax: null
  }
  currentFilter.value = {
    professionalType: currentEngineering.value,
    businessType: '',
    indicatorType: '',
    structureType: '',
    foundationType: '',
    floorCountMin: null,
    floorCountMax: null,
    planningHeightMin: null,
    planningHeightMax: null,
    floorHeightMin: null,
    floorHeightMax: null,
    load: '',
    columnGrid: '',
    hasBasement: '',
    // 新增字段
    projectName: '',
    totalAreaMin: null,
    totalAreaMax: null,
    totalCostMin: null,
    totalCostMax: null,
    costIndexMin: null,
    costIndexMax: null
  }
  pivotData.value = null
  businessInfo.value = {}
  queryResult.value = false
}

// 监听专业工程变化
watch(activeEngineering, (newVal) => {
  if (newVal && newVal !== 'all') {
    currentEngineering.value = newVal
  }
})

onMounted(async () => {
  console.log('🚀 DataQuery component mounted')
  try {
    await loadDropdownData()
  } catch (error) {
    console.error('❌ Component initialization failed:', error)
  }
})
</script>

<style scoped>
.data-query {
  padding: 20px 0;
}

/* 左侧面板样式 */
.left-panel {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.engineering-list-card {
  position: sticky;
  top: 20px;
}

.list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.list-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.engineering-menu {
  border: none;
}

.engineering-menu :deep(.el-menu-item) {
  height: 45px;
  line-height: 45px;
  margin-bottom: 5px;
  border-radius: 6px;
  transition: all 0.3s;
}

.engineering-menu :deep(.el-menu-item:hover) {
  background-color: #ecf5ff;
}

.engineering-menu :deep(.el-menu-item.is-active) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.engineering-menu :deep(.el-menu-item.is-active .el-icon) {
  color: white;
}

.engineering-tips {
  margin-top: 15px;
  padding: 10px;
  background-color: #f4f4f5;
  border-radius: 6px;
  text-align: center;
}

.current-info-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
}

.current-info-card :deep(.el-card__header) {
  background-color: rgba(255, 255, 255, 0.1);
  border-bottom: 1px solid rgba(255, 255, 255, 0.2);
}

.info-title {
  color: white;
  font-size: 14px;
  font-weight: 600;
}

.info-content {
  padding: 10px 0;
}

.info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.info-label {
  color: rgba(255, 255, 255, 0.9);
  font-size: 14px;
}

/* 右侧面板样式 */
.right-panel {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.result-summary {
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  border: none;
}

.result-summary :deep(.el-card__header) {
  background-color: transparent;
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
}

.summary-content {
  display: flex;
  justify-content: space-around;
  align-items: center;
  padding: 10px 0;
}

.summary-item {
  display: flex;
  align-items: center;
  gap: 15px;
}

.summary-icon {
  font-size: 32px;
  color: #409eff;
}

.summary-text {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.summary-label {
  font-size: 14px;
  color: #909399;
}

.summary-value {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .left-panel {
    margin-bottom: 20px;
  }

  .engineering-list-card {
    position: static;
  }
}

@media (max-width: 768px) {
  .summary-content {
    flex-direction: column;
    gap: 15px;
  }

  .filter-form :deep(.el-form-item) {
    margin-right: 0;
    margin-bottom: 10px;
  }
}
</style>
