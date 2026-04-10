<template>
  <el-card class="filter-panel">
    <template #header>
      <div class="panel-header">
        <span class="panel-title">数据筛选</span>
        <el-button
          type="primary"
          :icon="Search"
          @click="handleQuery"
          :loading="loading"
          size="small"
        >
          查询
        </el-button>
      </div>
    </template>

    <el-form :inline="true" :model="filterForm" class="filter-form">
      <el-form-item label="专业工程">
        <el-select
          v-model="filterForm.professionalType"
          placeholder="请选择专业工程"
          clearable
          @change="handleProfessionalTypeChange"
          style="width: 200px"
        >
          <el-option
            v-for="type in professionalTypes"
            :key="type"
            :label="type"
            :value="type"
          />
        </el-select>
      </el-form-item>

      <el-form-item label="业态">
        <el-select
          v-model="filterForm.businessType"
          placeholder="请选择业态"
          clearable
          style="width: 150px"
        >
          <el-option
            v-for="type in businessTypes"
            :key="type"
            :label="type"
            :value="type"
          />
        </el-select>
      </el-form-item>

      <el-form-item label="指标类型">
        <el-select
          v-model="filterForm.indicatorType"
          placeholder="请选择指标类型"
          clearable
          style="width: 150px"
        >
          <el-option
            v-for="type in indicatorTypes"
            :key="type"
            :label="type"
            :value="type"
          />
        </el-select>
      </el-form-item>

      <el-form-item>
        <el-button
          :icon="RefreshLeft"
          @click="handleReset"
        >
          重置
        </el-button>
      </el-form-item>
    </el-form>

    <div v-if="indicatorTypes.length > 0 && filterForm.indicatorType" class="type-tabs">
      <el-radio-group v-model="filterForm.indicatorType" size="small">
        <el-radio-button
          v-for="type in indicatorTypes"
          :key="type"
          :label="type"
        >
          {{ type }}
        </el-radio-button>
      </el-radio-group>
    </div>
  </el-card>
</template>

<script setup>
import { ref, defineProps, defineEmits, watch } from 'vue'
import { Search, RefreshLeft } from '@element-plus/icons-vue'

const props = defineProps({
  professionalTypes: {
    type: Array,
    default: () => []
  },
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

const emit = defineEmits(['query', 'reset'])

const filterForm = ref({
  professionalType: '',
  businessType: '',
  indicatorType: ''
})

const handleQuery = () => {
  emit('query', { ...filterForm.value })
}

const handleReset = () => {
  filterForm.value = {
    professionalType: '',
    businessType: '',
    indicatorType: ''
  }
  emit('reset')
}

const handleProfessionalTypeChange = (value) => {
  // 当选择专业工程时，自动重置指标类型
  if (value) {
    filterForm.value.indicatorType = ''
  }
}

watch(() => props.indicatorTypes, (newTypes) => {
  // 如果当前选中的指标类型不在新的列表中，重置它
  if (filterForm.value.indicatorType && !newTypes.includes(filterForm.value.indicatorType)) {
    filterForm.value.indicatorType = ''
  }
})
</script>

<style lang="scss" scoped>
.filter-panel {
  margin-bottom: 20px;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.panel-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--el-text-color-primary);
}

.filter-form {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
}

:deep(.el-form-item) {
  margin-bottom: 0;
}

.type-tabs {
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid var(--el-border-color-lighter);
}
</style>
