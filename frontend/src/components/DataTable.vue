<template>
  <el-card class="data-table">
    <div v-if="!pivotData || Object.keys(pivotData).length === 0" class="empty-state">
      <el-empty description="暂无数据，请先导入数据或调整筛选条件" />
    </div>

    <div v-else>
      <el-table
        :data="tableData"
        border
        stripe
        style="width: 100%"
        :max-height="600"
        v-loading="loading"
      >
        <el-table-column
          prop="projectName"
          label="项目名称"
          width="180"
          fixed="left"
          align="left"
        >
          <template #default="{ row }">
            <div class="project-name-cell">
              <el-icon class="project-icon"><OfficeBuilding /></el-icon>
              <span class="project-name">{{ row.projectName }}</span>
            </div>
          </template>
        </el-table-column>

        <el-table-column
          prop="businessName"
          label="业态"
          width="100"
          align="center"
        >
          <template #default="{ row }">
            <el-tag
              :type="getBusinessTypeTag(row.businessName)"
              effect="plain"
              size="small"
            >
              {{ row.businessName }}
            </el-tag>
          </template>
        </el-table-column>

        <!-- 新增列 -->
        <el-table-column
          prop="totalArea"
          label="总建筑面积(㎡)"
          width="120"
          align="right"
        >
          <template #default="{ row }">
            {{ formatArea(row.totalArea) }}
          </template>
        </el-table-column>

        <el-table-column
          prop="totalCost"
          label="总费用(万元)"
          width="120"
          align="right"
        >
          <template #default="{ row }">
            {{ formatCost(row.totalCost) }}
          </template>
        </el-table-column>

        <el-table-column
          prop="costIndex"
          label="造价指标(元/㎡)"
          width="120"
          align="right"
        >
          <template #default="{ row }">
            {{ formatCurrency(row.costIndex) }}
          </template>
        </el-table-column>

        <el-table-column
          v-for="column in dynamicColumns"
          :key="column"
          :label="column"
          :prop="column"
          min-width="120"
          align="right"
        >
          <template #default="{ row }">
            <span :class="{'highlight-value': row[column] !== null && row[column] !== undefined}">
              {{ formatIndicatorValue(row[column]) }}
            </span>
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
        style="margin-top: 20px; justify-content: center"
      />
    </div>
  </el-card>
</template>

<script setup>
import { ref, computed, watch, defineProps } from 'vue'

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
  showBusinessColumn: {
    type: Boolean,
    default: true
  }
})

const currentPage = ref(1)
const pageSize = ref(20)

// 计算动态列（指标名称）
const dynamicColumns = computed(() => {
  if (!props.pivotData || Object.keys(props.pivotData).length === 0) {
    return []
  }

  const indicators = new Set()
  Object.values(props.pivotData).forEach(projectData => {
    // 只取indicators对象中的键，不包括business_name
    if (projectData.indicators) {
      Object.keys(projectData.indicators).forEach(indicator => {
        indicators.add(indicator)
      })
    }
  })

  return Array.from(indicators).sort()
})

// 计算表格数据
const tableData = computed(() => {
  if (!props.pivotData) return []

  const data = []
  Object.entries(props.pivotData).forEach(([projectName, projectData]) => {
    const row = {
      projectName: projectName,
      businessName: projectData.business_name,
      ...projectData.indicators,
      // 新增字段
      totalArea: projectData.total_area,
      totalCost: projectData.total_cost,
      costIndex: projectData.cost_index
    }
    data.push(row)
  })

  console.log('📊 DataTable tableData computed:', {
    rows: data.length,
    firstRow: data[0],
    dynamicColumns: dynamicColumns.value
  })

  return data
})

const total = computed(() => tableData.value.length)

// 格式化指标值
const formatIndicatorValue = (value) => {
  if (value === null || value === undefined) {
    return '-'
  }

  // 根据值的特征判断单位
  if (typeof value === 'number') {
    if (value > 0 && value < 1) {
      // 小数，可能是含量
      return value.toFixed(3)
    } else if (value > 1000) {
      // 大数值，可能是单价
      return value.toFixed(2)
    } else {
      return value.toFixed(2)
    }
  }

  return value
}

// 新增格式化方法
const formatArea = (value) => {
  if (value === null || value === undefined) return '-'
  return value.toLocaleString('zh-CN', { maximumFractionDigits: 2 })
}

const formatCost = (value) => {
  if (value === null || value === undefined) return '-'
  // 转换为万元并保留2位小数
  const costInWan = (value / 10000)
  return costInWan.toLocaleString('zh-CN', { maximumFractionDigits: 2 }) + '万'
}

const formatCurrency = (value) => {
  if (value === null || value === undefined) return '-'
  return value.toLocaleString('zh-CN', { maximumFractionDigits: 2 })
}

// 格式化业务信息值
const formatValue = (value) => {
  if (typeof value === 'number') {
    if (Number.isInteger(value)) {
      return value
    }
    return value.toFixed(2)
  }
  return value || '-'
}

// 获取业态标签类型
const getBusinessTypeTag = (businessName) => {
  const tagMap = {
    '高层': 'primary',
    '别墅': 'success',
    '商业': 'warning',
    '办公': 'danger',
    '洋房': 'info',
    '小高层': ''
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

.table-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.empty-state {
  padding: 60px 20px;
  text-align: center;
}

.highlight-value {
  color: var(--el-color-primary);
  font-weight: 600;
  font-size: 15px;
}

:deep(.el-table) {
  font-size: 14px;
  border-radius: var(--el-border-radius-base);
  overflow: hidden;
}

:deep(.el-table th.el-table__cell) {
  background-color: var(--el-fill-color-lighter);
  color: var(--el-text-color-primary);
  font-weight: 600;
}

:deep(.el-table td.el-table__cell) {
  padding: 12px 0;
}

:deep(.el-table--striped .el-table__body tr.el-table__row--striped td.el-table__cell) {
  background-color: var(--el-fill-color-lighter);
}

:deep(.el-table__body tr:hover > td.el-table__cell) {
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
</style>
