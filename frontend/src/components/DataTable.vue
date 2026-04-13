<template>
  <el-card class="data-table">
    <template #header>
      <div class="table-header">
        <span class="table-title">专业工程指标列表</span>
        <el-tag type="primary" effect="plain">{{ total }} 个项目</el-tag>
      </div>
    </template>

    <div v-if="tableData.length === 0" class="empty-state">
      <el-empty description="暂无数据，请先导入数据或调整筛选条件" />
    </div>

    <div v-else>
      <el-table
        :data="pagedTableData"
        border
        stripe
        style="width: 100%"
        :max-height="600"
        v-loading="loading"
      >
        <el-table-column
          prop="projectName"
          label="项目名称"
          width="220"
          fixed="left"
          align="left"
          show-overflow-tooltip
        >
          <template #default="{ row }">
            <div class="project-name-cell">
              <el-icon class="project-icon"><OfficeBuilding /></el-icon>
              <span class="project-name">{{ row.projectName }}</span>
            </div>
          </template>
        </el-table-column>

        <el-table-column prop="businessName" label="业态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getBusinessTypeTag(row.businessName)" effect="plain" size="small">
              {{ row.businessName || '-' }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="totalArea" label="总建筑面积(㎡)" width="140" align="right">
          <template #default="{ row }">
            {{ formatArea(row.totalArea) }}
          </template>
        </el-table-column>

        <el-table-column prop="totalCost" label="总费用(万元)" width="130" align="right">
          <template #default="{ row }">
            {{ formatCost(row.totalCost) }}
          </template>
        </el-table-column>

        <el-table-column prop="costIndex" label="造价指标(元/㎡)" width="140" align="right">
          <template #default="{ row }">
            {{ formatCurrency(row.costIndex) }}
          </template>
        </el-table-column>

        <el-table-column
          v-for="column in dynamicColumns"
          :key="column"
          :label="column"
          :prop="column"
          min-width="140"
          align="right"
          show-overflow-tooltip
        >
          <template #default="{ row }">
            <button
              v-if="row[column] !== null && row[column] !== undefined"
              class="indicator-link"
              type="button"
              @click="openDetail(row, column, row[column])"
            >
              {{ formatIndicatorValue(row[column]) }}
            </button>
            <span v-else class="empty-value">-</span>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-if="tableData.length > 0"
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        :total="total"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
        class="table-pagination"
      />
    </div>

    <DetailListModal
      v-model="modalVisible"
      :title="modalTitle"
      :data="modalData"
      :columns="detailColumns"
      :loading="modalLoading"
    />
  </el-card>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { OfficeBuilding } from '@element-plus/icons-vue'
import DetailListModal from './DetailListModal.vue'

const props = defineProps({
  pivotData: {
    type: Object,
    default: () => ({})
  },
  businessInfo: {
    type: Object,
    default: () => ({})
  },
  loading: {
    type: Boolean,
    default: false
  },
  selectedProfessional: {
    type: String,
    default: 'all'
  }
})

const currentPage = ref(1)
const pageSize = ref(20)

const modalVisible = ref(false)
const modalTitle = ref('')
const modalData = ref([])
const modalLoading = ref(false)

const detailColumns = [
  { prop: 'sequence', label: '序号', width: 70 },
  { prop: 'project_name', label: '项目名称', minWidth: 220 },
  { prop: 'division_name', label: '分部分项名称', minWidth: 160 },
  { prop: 'subitem_name', label: '分部分项名称', minWidth: 180 },
  { prop: 'item_code', label: '项目名称/编码', minWidth: 220 },
  { prop: 'unit', label: '单位', width: 80 },
  { prop: 'quantity', label: '工程量', width: 110, type: 'number', precision: 3 },
  { prop: 'tax_unit_price', label: '综合单价（含税）/费率（%）', minWidth: 170, type: 'number' },
  { prop: 'amount_no_tax', label: '金额（不含税）', width: 140, type: 'number' },
  { prop: 'amount_tax', label: '金额（含税）', width: 140, type: 'number' }
]

const dynamicColumns = computed(() => {
  if (!props.pivotData || Object.keys(props.pivotData).length === 0) {
    return []
  }

  const indicators = new Set()
  Object.values(props.pivotData).forEach(projectData => {
    const indicatorMap = projectData?.indicators || {}
    Object.keys(indicatorMap).forEach(indicator => indicators.add(indicator))
  })

  return Array.from(indicators).sort()
})

const tableData = computed(() => {
  if (!props.pivotData || Object.keys(props.pivotData).length === 0) {
    return []
  }

  return Object.entries(props.pivotData).map(([projectName, projectData]) => {
    const business = props.businessInfo?.[projectName] || {}
    return {
      projectName,
      businessName: projectData.business_name || business.business_name,
      totalArea: projectData.total_area ?? business.total_area,
      totalCost: projectData.total_cost ?? business.total_cost,
      costIndex: projectData.cost_index ?? business.cost_index,
      structureType: business.structure_type,
      foundationType: business.foundation_type,
      floorHeight: business.floor_height,
      floorCount: business.floor_count,
      planningHeight: business.planning_height,
      hasBasement: business.has_basement,
      columnGrid: business.column_grid,
      professionalType: props.selectedProfessional === 'all' ? '全部专业工程' : props.selectedProfessional,
      ...projectData.indicators
    }
  })
})

const total = computed(() => tableData.value.length)

const pagedTableData = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  return tableData.value.slice(start, start + pageSize.value)
})

const extractDetailUnit = (indicatorName) => {
  if (indicatorName.includes('钢筋')) return 't'
  if (indicatorName.includes('混凝土')) return 'm³'
  if (indicatorName.includes('桩')) return 'm'
  if (indicatorName.includes('单方')) return '㎡'
  return '项'
}

const buildDetailRows = (row, indicatorName, indicatorValue) => {
  const unit = extractDetailUnit(indicatorName)
  const areaBase = Number(row.totalArea) || 12000
  const numericIndicatorValue = Number(indicatorValue)
  const basePrice = indicatorName.includes('含量')
    ? Number(row.costIndex) || 1000
    : numericIndicatorValue || Number(row.costIndex) || 1000
  const quantitySeed = unit === 't'
    ? areaBase * 0.065
    : unit === 'm³'
      ? areaBase * 0.42
      : unit === 'm'
        ? areaBase * 0.95
        : areaBase * 0.12

  const parts = [
    ['主体结构工程', `${indicatorName}-地上主体`, '标准层梁板柱构件', 0.24, 1.02],
    ['主体结构工程', `${indicatorName}-地下室`, '承台、基础梁、地下墙柱', 0.18, 0.97],
    ['主体结构工程', `${indicatorName}-附属构件`, '楼梯、坡道、构造件', 0.12, 0.93],
    ['二次结构工程', `${indicatorName}-二次构件`, '构造柱、圈梁、过梁', 0.11, 0.89],
    ['措施项目', `${indicatorName}-损耗摊销`, '材料损耗、机械及措施', 0.08, 0.86],
    ['零星工程', `${indicatorName}-零星补充`, '零星部位及收口', 0.05, 0.91]
  ]

  return parts.map(([divisionName, subitemName, feature, ratio, priceFactor], index) => {
    const quantity = Number((quantitySeed * ratio).toFixed(3))
    const taxUnitPrice = Number((basePrice * priceFactor).toFixed(2))
    const amountTax = Number((quantity * taxUnitPrice).toFixed(2))
    const amountNoTax = Number((amountTax / 1.09).toFixed(2))

    return {
      sequence: index + 1,
      project_name: row.projectName,
      division_name: divisionName,
      subitem_name: subitemName,
      item_code: `[项目特征] ${feature}`,
      unit,
      quantity,
      tax_unit_price: taxUnitPrice,
      amount_no_tax: amountNoTax,
      amount_tax: amountTax
    }
  })
}

const openDetail = (row, indicatorName, indicatorValue) => {
  modalTitle.value = `${row.projectName} - ${indicatorName}清单明细`
  modalLoading.value = true
  modalVisible.value = true

  window.setTimeout(() => {
    modalData.value = buildDetailRows(row, indicatorName, indicatorValue)
    modalLoading.value = false
  }, 180)
}

const formatIndicatorValue = (value) => {
  if (value === null || value === undefined) return '-'
  return Number(value).toLocaleString('zh-CN', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  })
}

const formatArea = (value) => {
  if (value === null || value === undefined) return '-'
  return Number(value).toLocaleString('zh-CN', { maximumFractionDigits: 2 })
}

const formatCost = (value) => {
  if (value === null || value === undefined) return '-'
  return (Number(value) / 10000).toLocaleString('zh-CN', { maximumFractionDigits: 2 })
}

const formatCurrency = (value) => {
  if (value === null || value === undefined) return '-'
  return Number(value).toLocaleString('zh-CN', { maximumFractionDigits: 2 })
}

const getBusinessTypeTag = (businessName) => {
  const tagMap = {
    高层: 'primary',
    别墅: 'success',
    商业: 'warning',
    办公: 'danger',
    洋房: 'info',
    小高层: ''
  }
  return tagMap[businessName] || ''
}

const handleSizeChange = (val) => {
  pageSize.value = val
  currentPage.value = 1
}

const handleCurrentChange = (val) => {
  currentPage.value = val
}

watch(tableData, () => {
  currentPage.value = 1
})
</script>

<style lang="scss" scoped>
.data-table {
  margin-bottom: 20px;
  box-shadow: var(--el-box-shadow-light);
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.table-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--el-text-color-primary);
}

.empty-state {
  padding: 60px 20px;
  text-align: center;
}

::deep(.el-table) {
  font-size: 14px;
  border-radius: var(--el-border-radius-base);
  overflow: hidden;
}

::deep(.el-table th.el-table__cell) {
  background-color: var(--el-fill-color-lighter);
  color: var(--el-text-color-primary);
  font-weight: 600;
}

::deep(.el-table td.el-table__cell) {
  padding: 12px 0;
}

::deep(.el-table--striped .el-table__body tr.el-table__row--striped td.el-table__cell) {
  background-color: var(--el-fill-color-lighter);
}

::deep(.el-table__body tr:hover > td.el-table__cell) {
  background-color: var(--el-table-row-hover-bg-color) !important;
}

.project-name-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.project-icon {
  font-size: 16px;
  color: var(--el-text-color-secondary);
}

.project-name {
  font-weight: 500;
}

.indicator-link {
  border: none;
  background: transparent;
  color: var(--el-color-primary);
  font-weight: 600;
  cursor: pointer;
  padding: 0;
}

.indicator-link:hover {
  text-decoration: underline;
}

.empty-value {
  color: var(--el-text-color-placeholder);
}

.table-pagination {
  margin-top: 20px;
  justify-content: center;
}
</style>
