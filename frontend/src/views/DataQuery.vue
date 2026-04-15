<template>
  <div class="data-query">
    <el-row :gutter="20">
      <el-col :span="5" class="left-panel">
        <el-card class="nav-card">
          <template #header>
            <div class="nav-header">
              <el-radio-group v-model="currentViewMode" size="small" style="width: 100%">
                <el-radio-button label="professional" style="width: 50%">专业工程</el-radio-button>
                <el-radio-button label="subject" style="width: 50%">科目视角</el-radio-button>
              </el-radio-group>
            </div>
          </template>

          <div v-if="currentViewMode === 'professional'">
            <el-menu
              :default-active="activeEngineering"
              class="engineering-menu"
              @select="handleEngineeringSelect"
            >
              <el-menu-item
                v-for="type in professionalTypes"
                :key="type"
                :index="type"
              >
                <el-icon><Grid /></el-icon>
                <span>{{ type }}</span>
              </el-menu-item>
            </el-menu>
          </div>

          <div v-else class="subject-tree-wrap">
            <div class="subject-tree-title">科目名称</div>
            <el-tree
              :data="subjectTreeData"
              node-key="code"
              :props="subjectTreeProps"
              default-expand-all
              highlight-current
              :expand-on-click-node="false"
              :current-node-key="activeSubjectCode"
              @node-click="handleSubjectSelect"
            >
              <template #default="{ data }">
                <div class="subject-node">
                  <span class="subject-label">{{ data.label }}</span>
                </div>
              </template>
            </el-tree>
          </div>
        </el-card>
      </el-col>

      <el-col :span="19" class="right-panel">
        <RightFilterPanel
          :business-types="businessTypes"
          :loading="loading"
          @query="handleQuery"
          @reset="handleReset"
          @filterChange="handleFilterChange"
        />

        <el-card
          v-if="currentViewMode === 'professional'"
          class="dimension-card"
        >
          <el-tabs v-model="activeProfessionalDimension" @tab-change="handleProfessionalDimensionChange">
            <el-tab-pane label="建筑单方" name="建筑单方"></el-tab-pane>
            <el-tab-pane label="单位造价" name="单位造价"></el-tab-pane>
            <el-tab-pane label="含量" name="含量"></el-tab-pane>
            <el-tab-pane label="综合单价" name="综合单价"></el-tab-pane>
          </el-tabs>
        </el-card>

        <DataTable
          v-if="currentViewMode === 'professional'"
          :pivot-data="pivotData"
          :business-info="businessInfo"
          :loading="loading"
          :selected-professional="activeEngineering"
        />

        <IndicatorDataView
          v-else
          :records="subjectMockRecords"
          :subject-code="activeSubjectCode"
          :filters="currentFilter"
        />
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { Grid } from '@element-plus/icons-vue'
import RightFilterPanel from '@/components/RightFilterPanel.vue'
import DataTable from '@/components/DataTable.vue'
import IndicatorDataView from '@/components/IndicatorDataView.vue'
import {
  getBusinessTypes,
  getProfessionalTypes,
  queryPivot
} from '@/api/query'
import {
  matchesSubjectFilters,
  subjectMockRecords,
  subjectTreeData
} from '@/mock/subjectMockData'

const currentViewMode = ref('professional')
const loading = ref(false)

const professionalTypes = ref([])
const businessTypes = ref([])
const activeProfessionalDimension = ref('建筑单方')

const activeEngineering = ref('')
const activeSubjectCode = ref('A04020101')

const pivotData = ref({})
const businessInfo = ref({})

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
  projectName: '',
  totalAreaMin: null,
  totalAreaMax: null,
  totalCostMin: null,
  totalCostMax: null,
  costIndexMin: null,
  costIndexMax: null
})

const subjectTreeProps = {
  label: 'label',
  children: 'children'
}

const professionalDimensionOptions = [
  { key: '建筑单方', label: '建筑单方', indicatorType: '建筑单方' },
  { key: '单位造价', label: '单位造价', indicatorType: '单价' },
  { key: '含量', label: '含量', indicatorType: '含量' },
  { key: '综合单价', label: '综合单价', indicatorType: '单方' }
]

const professionalResultCount = computed(() => Object.keys(pivotData.value || {}).length)

const subjectResultCount = computed(() => {
  return subjectMockRecords.filter(record => {
    return record.subjectPathCodes.includes(activeSubjectCode.value) && matchesSubjectFilters(record, currentFilter.value)
  }).length
})

const currentResultCount = computed(() => {
  return currentViewMode.value === 'professional'
    ? professionalResultCount.value
    : subjectResultCount.value
})

const findSubjectLabel = (nodes, code) => {
  for (const node of nodes) {
    if (node.code === code) return node.label
    if (node.children?.length) {
      const result = findSubjectLabel(node.children, code)
      if (result) return result
    }
  }
  return '未选择'
}

const activeSubjectLabel = computed(() => findSubjectLabel(subjectTreeData, activeSubjectCode.value))

const syncProfessionalDimension = () => {
  const currentDimension = professionalDimensionOptions.find(
    dimension => dimension.key === activeProfessionalDimension.value
  )
  const nextDimension = currentDimension || professionalDimensionOptions[0]

  activeProfessionalDimension.value = nextDimension.key
  currentFilter.value.indicatorType = nextDimension.indicatorType
}

const loadDropdownData = async () => {
  try {
    loading.value = true
    const [proData, busData] = await Promise.all([
      getProfessionalTypes(),
      getBusinessTypes()
    ])

    professionalTypes.value = proData?.types || []
    businessTypes.value = busData?.types || []
    syncProfessionalDimension()

    if (professionalTypes.value.length > 0) {
      activeEngineering.value = professionalTypes.value[0]
      currentFilter.value.professionalType = professionalTypes.value[0]
      await handleQuery()
    }
  } catch (error) {
    ElMessage.error(`加载选项失败: ${error.message}`)
  } finally {
    loading.value = false
  }
}

const handleEngineeringSelect = async (engineering) => {
  activeEngineering.value = engineering
  currentFilter.value.professionalType = engineering

  if (currentViewMode.value === 'professional') {
    await handleQuery()
  }
}

const handleSubjectSelect = (node) => {
  activeSubjectCode.value = node.code
}

const handleProfessionalDimensionChange = async () => {
  const nextDimension = professionalDimensionOptions.find(
    dimension => dimension.key === activeProfessionalDimension.value
  )

  currentFilter.value.indicatorType = nextDimension?.indicatorType || ''

  if (currentViewMode.value === 'professional') {
    await handleQuery()
  }
}

const resetFilterState = () => {
  currentFilter.value = {
    professionalType: activeEngineering.value,
    businessType: '',
    indicatorType: currentFilter.value.indicatorType,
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
    projectName: '',
    totalAreaMin: null,
    totalAreaMax: null,
    totalCostMin: null,
    totalCostMax: null,
    costIndexMin: null,
    costIndexMax: null
  }
}

const handleFilterChange = async (formVals) => {
  Object.assign(currentFilter.value, formVals)

  if (currentViewMode.value === 'professional') {
    await handleQuery()
  }
}

const handleReset = async () => {
  resetFilterState()

  if (currentViewMode.value === 'professional') {
    await handleQuery()
  }
}

const handleQuery = async (formVals) => {
  if (formVals) {
    Object.assign(currentFilter.value, formVals)
  }

  if (currentViewMode.value === 'subject') {
    return
  }

  try {
    loading.value = true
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
      project_name: currentFilter.value.projectName || undefined,
      total_area_min: currentFilter.value.totalAreaMin || undefined,
      total_area_max: currentFilter.value.totalAreaMax || undefined,
      total_cost_min: currentFilter.value.totalCostMin || undefined,
      total_cost_max: currentFilter.value.totalCostMax || undefined,
      cost_index_min: currentFilter.value.costIndexMin || undefined,
      cost_index_max: currentFilter.value.costIndexMax || undefined
    }

    const data = await queryPivot(filters)
    pivotData.value = data?.pivot_data || {}
    businessInfo.value = data?.business_info || {}
  } catch (error) {
    ElMessage.error(`查询失败: ${error.message}`)
  } finally {
    loading.value = false
  }
}

watch(currentViewMode, async (newVal) => {
  if (newVal === 'subject') {
    return
  }

  syncProfessionalDimension()
  await handleQuery()
})

onMounted(async () => {
  await loadDropdownData()
})
</script>

<style scoped>
.data-query {
  padding: 20px 0;
}

.left-panel {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.nav-card {
  position: sticky;
  top: 20px;
}

.nav-header {
  margin-bottom: -10px;
}

.engineering-menu {
  border: none;
  margin-top: 10px;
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

.subject-tree-wrap {
  margin-top: 10px;
  max-height: 640px;
  overflow: auto;
}

.subject-tree-title {
  padding: 0 0 12px;
  margin-bottom: 10px;
  font-size: 14px;
  font-weight: 600;
  color: var(--el-text-color-primary);
  border-bottom: 1px solid var(--el-border-color-lighter);
}

.subject-tree-wrap :deep(.el-tree-node__content) {
  height: 40px;
  margin-bottom: 4px;
  border-radius: 6px;
}

.subject-tree-wrap :deep(.el-tree-node__content:hover) {
  background-color: #f5f7ff;
}

.subject-tree-wrap :deep(.el-tree--highlight-current .el-tree-node.is-current > .el-tree-node__content) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
}

.subject-node {
  display: flex;
  align-items: center;
  font-size: 13px;
  font-weight: 500;
}

.right-panel {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.dimension-card :deep(.el-card__body) {
  padding: 0 20px;
}

.dimension-card :deep(.el-tabs__header) {
  margin: 0;
}

.dimension-card :deep(.el-tabs__nav-wrap::after) {
  background-color: var(--el-border-color-lighter);
}

.dimension-card :deep(.el-tabs__item) {
  height: 56px;
  font-size: 15px;
  font-weight: 600;
}
</style>
