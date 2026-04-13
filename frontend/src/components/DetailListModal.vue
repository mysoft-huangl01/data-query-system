<template>
  <el-dialog
    v-model="visible"
    :title="title"
    width="80%"
    custom-class="detail-list-modal"
    destroy-on-close
    append-to-body
  >
    <div class="modal-content">
      <el-table
        v-loading="loading"
        :data="tableData"
        style="width: 100%"
        border
        stripe
        height="500px"
      >
        <el-table-column
          v-for="column in resolvedColumns"
          :key="column.prop"
          :prop="column.prop"
          :label="column.label"
          :width="column.width"
          :min-width="column.minWidth || 120"
          :show-overflow-tooltip="column.showOverflowTooltip !== false"
        >
          <template #default="{ row }">
            <span :class="{ 'value-text': column.type === 'number' }">
              {{ formatCell(row[column.prop], column) }}
            </span>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </el-dialog>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false
  },
  title: {
    type: String,
    default: '明细数据'
  },
  data: {
    type: Array,
    default: () => []
  },
  columns: {
    type: Array,
    default: () => []
  },
  loading: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:modelValue'])

const visible = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val)
})

const tableData = computed(() => props.data || [])

const defaultColumns = [
  { prop: 'project_name', label: '项目名称', minWidth: 180 },
  { prop: 'business_name', label: '业态', width: 120 },
  { prop: 'professional_type', label: '专业工程', width: 120 },
  { prop: 'indicator_name', label: '指标名称', minWidth: 180 },
  { prop: 'indicator_value', label: '指标值', width: 120, type: 'number' },
  { prop: 'unit', label: '单位', width: 80 }
]

const resolvedColumns = computed(() => {
  if (props.columns && props.columns.length > 0) {
    return props.columns
  }
  return defaultColumns
})

const formatNumber = (num, precision = 2) => {
  if (num === null || num === undefined || num === '') return '-'
  return Number(num).toLocaleString('zh-CN', {
    minimumFractionDigits: precision,
    maximumFractionDigits: precision
  })
}

const formatCell = (value, column) => {
  if (value === null || value === undefined || value === '') return '-'

  if (typeof column.formatter === 'function') {
    return column.formatter(value)
  }

  if (column.type === 'number') {
    return formatNumber(value, column.precision ?? 2)
  }

  return value
}
</script>

<style scoped>
.detail-list-modal :deep(.el-dialog__body) {
  padding: 10px 20px 20px;
}

.value-text {
  font-family: monospace;
  font-weight: 500;
  color: var(--el-color-primary);
}
</style>
