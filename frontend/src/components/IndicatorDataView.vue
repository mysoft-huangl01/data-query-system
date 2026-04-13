<template>
  <div class="indicator-data-view">
    <div class="dimension-tabs">
      <el-tabs v-model="activeDimension">
        <el-tab-pane label="建筑单方" name="建筑单方" />
        <el-tab-pane label="单位造价指标" name="单价" />
        <el-tab-pane label="含量指标" name="含量" />
        <el-tab-pane label="综合单价" name="综合单价" />
      </el-tabs>
    </div>

    <div class="data-content" v-loading="loading">
      <div v-if="isEmpty" class="empty-state">
        <el-empty description="当前科目暂无 mock 指标数据" />
      </div>

      <div v-else>
        <el-row :gutter="20">
          <el-col
            v-for="record in pagedRecords"
            :key="record.id"
            :xs="24"
            :sm="12"
            :lg="8"
            class="card-col"
          >
            <el-card class="indicator-card" shadow="hover">
              <div class="card-header">
                <div class="project-badge">{{ record.badgeLabel }}</div>
                <div class="project-main">
                  <div class="project-title" :title="record.projectName">{{ record.projectName }}</div>
                  <div class="project-area">建筑面积：{{ formatNumber(record.totalArea) }}㎡</div>
                </div>
              </div>

              <div class="metric-block">
                <div class="metric-label">{{ record.metrics[activeDimension].label }}</div>
                <div class="metric-value" @click="handleDrillDown(record)">
                  {{ formatNumber(record.metrics[activeDimension].value) }} {{ record.metrics[activeDimension].unit }}
                </div>
                <div class="metric-subject">指标名称：{{ record.subjectName }}{{ currentDimensionLabel }}</div>
              </div>

              <div class="meta-list">
                <div class="meta-row"><span>所属区域：</span><span>{{ record.region }}</span></div>
                <div class="meta-row"><span>业态名称：</span><span>{{ record.businessName }}</span></div>
                <div class="meta-row"><span>结构形式：</span><span>{{ record.structureType }}</span></div>
                <div class="meta-row"><span>报价时间：</span><span>{{ record.quotedAt }}</span></div>
              </div>
            </el-card>
          </el-col>
        </el-row>

        <div class="pager-wrap" v-if="filteredRecords.length > pageSize">
          <el-pagination
            v-model:current-page="currentPage"
            :page-size="pageSize"
            layout="total, prev, pager, next"
            :total="filteredRecords.length"
          />
        </div>
      </div>
    </div>

    <DetailListModal
      v-model="modalVisible"
      :title="modalTitle"
      :data="modalData"
      :columns="detailColumns"
      :loading="modalLoading"
    />
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import DetailListModal from './DetailListModal.vue'
import { matchesSubjectFilters } from '@/mock/subjectMockData'

const props = defineProps({
  records: {
    type: Array,
    default: () => []
  },
  subjectCode: {
    type: String,
    default: ''
  },
  filters: {
    type: Object,
    default: () => ({})
  },
  loading: {
    type: Boolean,
    default: false
  }
})

const activeDimension = ref('建筑单方')
const currentPage = ref(1)
const pageSize = 3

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

const filteredRecords = computed(() => {
  return (props.records || [])
    .filter(record => {
      const subjectMatched = !props.subjectCode || record.subjectPathCodes.includes(props.subjectCode)
      return subjectMatched && matchesSubjectFilters(record, props.filters)
    })
    .sort((a, b) => b.metrics[activeDimension.value].value - a.metrics[activeDimension.value].value)
})

const pagedRecords = computed(() => {
  const start = (currentPage.value - 1) * pageSize
  return filteredRecords.value.slice(start, start + pageSize)
})

const isEmpty = computed(() => filteredRecords.value.length === 0)

const currentDimensionLabel = computed(() => {
  const labelMap = {
    建筑单方: '建筑单方指标',
    单价: '单位造价指标',
    含量: '含量指标',
    综合单价: '综合单价'
  }
  return labelMap[activeDimension.value]
})

const formatNumber = (num, precision = 2) => {
  if (num === null || num === undefined || num === '') return '-'
  return Number(num).toLocaleString('zh-CN', {
    minimumFractionDigits: precision,
    maximumFractionDigits: precision
  })
}

const handleDrillDown = async (record) => {
  modalTitle.value = `${record.projectName} - ${record.subjectName}${currentDimensionLabel.value}清单明细`
  modalLoading.value = true
  modalVisible.value = true

  window.setTimeout(() => {
    modalData.value = record.detailRows
    modalLoading.value = false
  }, 200)
}

watch(
  [() => props.subjectCode, () => props.filters, activeDimension],
  () => {
    currentPage.value = 1
  },
  { deep: true }
)
</script>

<style scoped>
.indicator-data-view {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  box-shadow: var(--el-box-shadow-light);
}

.dimension-tabs {
  margin-bottom: 12px;
}

.dimension-tabs :deep(.el-tabs__item) {
  font-size: 15px;
  font-weight: 500;
}

.data-content {
  min-height: 320px;
}

.empty-state {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 320px;
}

.card-col {
  margin-bottom: 20px;
}

.indicator-card {
  border-radius: 10px;
  transition: all 0.3s ease;
}

.indicator-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--el-box-shadow);
}

.card-header {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 16px;
}

.project-badge {
  white-space: pre-line;
  width: 48px;
  min-width: 48px;
  height: 48px;
  border-radius: 10px;
  background: linear-gradient(135deg, #6f7bf7 0%, #9b7df7 100%);
  color: #fff;
  font-size: 12px;
  font-weight: 600;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  line-height: 1.2;
}

.project-main {
  flex: 1;
  min-width: 0;
}

.project-title {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  overflow: hidden;
}

.project-area {
  margin-top: 6px;
  font-size: 12px;
  color: #909399;
}

.metric-block {
  text-align: center;
  padding: 16px 10px;
  background: #fafbff;
  border-radius: 10px;
  margin-bottom: 16px;
}

.metric-label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 8px;
}

.metric-value {
  font-size: 28px;
  font-weight: 700;
  color: #245bff;
  cursor: pointer;
  transition: all 0.2s;
}

.metric-value:hover {
  color: #123fcb;
  text-decoration: underline;
}

.metric-subject {
  margin-top: 8px;
  font-size: 12px;
  color: #606266;
}

.meta-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.meta-row {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  font-size: 12px;
  color: #606266;
}

.meta-row span:first-child {
  color: #909399;
}

.pager-wrap {
  display: flex;
  justify-content: flex-end;
  margin-top: 4px;
}
</style>
