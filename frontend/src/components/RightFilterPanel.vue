<template>
  <el-card class="right-filter-panel">
    <template #header>
      <div class="filter-header">
        <span class="filter-title">
          <el-icon><Filter /></el-icon>
          筛选条件
        </span>
        <div class="filter-actions">
          <el-button
            size="small"
            :icon="RefreshLeft"
            @click="handleReset"
          >
            重置
          </el-button>
          <el-button
            type="primary"
            size="small"
            :icon="Search"
            @click="handleQuery"
            :loading="loading"
          >
            查询
          </el-button>
        </div>
      </div>
    </template>

    <el-form label-width="auto" class="filter-form">
      <el-row :gutter="20">
        <!-- 项目信息 -->
        <el-col :span="8">
          <el-form-item label="项目名称">
            <el-input
              v-model="filterForm.projectName"
              placeholder="请输入项目名称"
              clearable
              @change="handleFilterChange"
            />
          </el-form-item>
        </el-col>
        <el-col :span="8">
          <el-form-item label="业态">
            <el-select
              v-model="filterForm.businessType"
              placeholder="全部业态"
              clearable
              style="width: 100%"
              @change="handleFilterChange"
            >
              <el-option
                v-for="type in businessTypes"
                :key="type"
                :label="type"
                :value="type"
              />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="8">
          <el-form-item label="地下室">
            <el-radio-group v-model="filterForm.hasBasement" @change="handleFilterChange">
              <el-radio-button label="">全部</el-radio-button>
              <el-radio-button label="有地下室">有</el-radio-button>
              <el-radio-button label="无地下室">无</el-radio-button>
            </el-radio-group>
          </el-form-item>
        </el-col>

        <!-- 结构信息 -->
        <el-col :span="8">
          <el-form-item label="结构形式">
            <el-select
              v-model="filterForm.structureType"
              placeholder="全部"
              clearable
              style="width: 100%"
              @change="handleFilterChange"
            >
              <el-option label="框架结构" value="框架结构" />
              <el-option label="框剪结构" value="框剪结构" />
              <el-option label="剪力墙结构" value="剪力墙结构" />
              <el-option label="钢结构" value="钢结构" />
              <el-option label="框架-核心筒" value="框架-核心筒" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="8">
          <el-form-item label="基础类型">
            <el-select
              v-model="filterForm.foundationType"
              placeholder="全部"
              clearable
              style="width: 100%"
              @change="handleFilterChange"
            >
              <el-option label="筏板基础" value="筏板基础" />
              <el-option label="独立基础" value="独立基础" />
              <el-option label="桩基础" value="桩基础" />
              <el-option label="条形基础" value="条形基础" />
              <el-option label="箱形基础" value="箱形基础" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="8">
          <el-form-item label="柱网">
            <el-select
              v-model="filterForm.columnGrid"
              placeholder="全部"
              clearable
              style="width: 100%"
              @change="handleFilterChange"
            >
              <el-option label="6m×6m" value="6m×6m" />
              <el-option label="7.2m×7.2m" value="7.2m×7.2m" />
              <el-option label="8m×8m" value="8m×8m" />
              <el-option label="8.4m×8.4m" value="8.4m×8.4m" />
              <el-option label="9m×9m" value="9m×9m" />
            </el-select>
          </el-form-item>
        </el-col>

        <!-- 数值范围 -->
        <el-col :span="12">
          <el-form-item label="总建筑面积">
            <el-input
              v-model="filterForm.totalAreaMin"
              placeholder="最小"
              type="number"
              @change="handleFilterChange"
            />
            <span class="range-separator">-</span>
            <el-input
              v-model="filterForm.totalAreaMax"
              placeholder="最大"
              type="number"
              @change="handleFilterChange"
            />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="总费用(万元)">
            <el-input
              v-model="filterForm.totalCostMin"
              placeholder="最小"
              type="number"
              @change="handleFilterChange"
            />
            <span class="range-separator">-</span>
            <el-input
              v-model="filterForm.totalCostMax"
              placeholder="最大"
              type="number"
              @change="handleFilterChange"
            />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="造价指标">
            <el-input
              v-model="filterForm.costIndexMin"
              placeholder="最小"
              type="number"
              @change="handleFilterChange"
            />
            <span class="range-separator">-</span>
            <el-input
              v-model="filterForm.costIndexMax"
              placeholder="最大"
              type="number"
              @change="handleFilterChange"
            />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="层数">
            <el-input
              v-model="filterForm.floorCountMin"
              placeholder="最小"
              type="number"
              @change="handleFilterChange"
            />
            <span class="range-separator">-</span>
            <el-input
              v-model="filterForm.floorCountMax"
              placeholder="最大"
              type="number"
              @change="handleFilterChange"
            />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="规划高度">
            <el-input
              v-model="filterForm.planningHeightMin"
              placeholder="最小"
              type="number"
              @change="handleFilterChange"
            />
            <span class="range-separator">-</span>
            <el-input
              v-model="filterForm.planningHeightMax"
              placeholder="最大"
              type="number"
              @change="handleFilterChange"
            />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="层高">
            <el-input
              v-model="filterForm.floorHeightMin"
              placeholder="最小"
              type="number"
              @change="handleFilterChange"
            />
            <span class="range-separator">-</span>
            <el-input
              v-model="filterForm.floorHeightMax"
              placeholder="最大"
              type="number"
              @change="handleFilterChange"
            />
          </el-form-item>
        </el-col>
      </el-row>
    </el-form>

    <!-- 指标类型平铺按钮组 -->
    <div v-if="indicatorTypes.length > 0" class="indicator-types-section">
      <div class="types-label">
        <el-icon><PriceTag /></el-icon>
        指标类型：
      </div>
      <div class="types-buttons">
        <el-button
          :type="filterForm.indicatorType === '' ? 'primary' : 'default'"
          size="small"
          @click="handleIndicatorTypeClick('')"
        >
          全部
        </el-button>
        <el-button
          v-for="type in indicatorTypes"
          :key="type"
          :type="filterForm.indicatorType === type ? 'primary' : 'default'"
          size="small"
          @click="handleIndicatorTypeClick(type)"
        >
          {{ type }}
        </el-button>
      </div>
    </div>
  </el-card>
</template>

<script setup>
import { ref } from 'vue'
import { Filter, RefreshLeft, Search, PriceTag } from '@element-plus/icons-vue'

const props = defineProps({
  businessTypes: {
    type: Array,
    default: () => []
  },
  indicatorTypes: {
    type: Array,
    default: () => []
  },
  loading: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['query', 'reset', 'filterChange'])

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
  // 新增字段
  projectName: '',
  totalAreaMin: null,
  totalAreaMax: null,
  totalCostMin: null,
  totalCostMax: null,
  costIndexMin: null,
  costIndexMax: null
})

const handleQuery = () => {
  emit('query', { ...filterForm.value })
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
  emit('reset')
}

const handleFilterChange = () => {
  emit('filterChange', { ...filterForm.value })
}

const handleIndicatorTypeClick = (type) => {
  console.log('🎯 Indicator type clicked:', type)
  filterForm.value.indicatorType = type
  console.log('📝 filterForm updated:', filterForm.value)
  handleFilterChange()
}
</script>

<style lang="scss" scoped>
.right-filter-panel {
  box-shadow: var(--el-box-shadow-light);
}

.filter-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.filter-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--el-text-color-primary);
  display: flex;
  align-items: center;
  gap: 8px;
}

.filter-actions {
  display: flex;
  gap: 10px;
}

.filter-form {
  padding: 10px 0;
}

.filter-form :deep(.el-form-item) {
  margin-bottom: 18px;
}

.range-separator {
  padding: 0 8px;
  color: var(--el-text-color-secondary);
}

.indicator-types-section {
  padding-top: 15px;
  border-top: 1px solid var(--el-border-color-lighter);
}

.types-label {
  font-size: 14px;
  color: var(--el-text-color-regular);
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  gap: 5px;
  font-weight: 500;
}

.types-buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.types-buttons .el-button {
  margin: 0;
}
</style>
