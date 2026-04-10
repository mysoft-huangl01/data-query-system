<template>
  <div class="home">
    <el-row :gutter="20" class="welcome-section">
      <el-col :span="24">
        <el-card class="welcome-card">
          <div class="welcome-content">
            <h1 class="welcome-title">欢迎使用造价指标数据台账系统</h1>
            <p class="welcome-description">
              本系统用于查询和管理造价指标数据，支持按专业工程维度查看各个业态的造价指标。
            </p>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="features-section">
      <el-col :xs="24" :sm="12" :md="8">
        <el-card class="feature-card" shadow="hover" @click="goToImport">
          <div class="feature-content">
            <el-icon class="feature-icon"><Upload /></el-icon>
            <h3 class="feature-title">数据导入</h3>
            <p class="feature-desc">
              上传 Excel 文件，自动解析并导入到数据库
            </p>
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :sm="12" :md="8">
        <el-card class="feature-card" shadow="hover" @click="goToQuery">
          <div class="feature-content">
            <el-icon class="feature-icon"><Search /></el-icon>
            <h3 class="feature-title">数据查询</h3>
            <p class="feature-desc">
              按专业工程、业态、指标类型多维度筛选查询
            </p>
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :sm="12" :md="8">
        <el-card class="feature-card" shadow="hover">
          <div class="feature-content">
            <el-icon class="feature-icon"><DataLine /></el-icon>
            <h3 class="feature-title">数据展示</h3>
            <p class="feature-desc">
              透视表格式展示，直观对比不同业态的指标数据
            </p>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="info-section">
      <el-col :span="24">
        <el-card class="info-card">
          <template #header>
            <span class="info-title">系统说明</span>
          </template>

          <div class="info-content">
            <h4 class="info-subtitle">专业工程分类</h4>
            <ul class="info-list">
              <li><strong>土石方及基础工程：</strong>基坑围护、桩基工程、土石方工程</li>
              <li><strong>结构工程：</strong>钢筋、混凝土、模板、钢结构</li>
              <li><strong>建筑工程：</strong>屋面及防水、外墙面、地坪、砌筑工程等</li>
            </ul>

            <h4 class="info-subtitle">指标类型</h4>
            <ul class="info-list">
              <li><strong>建筑单方：</strong>每平方米建筑面积的造价</li>
              <li><strong>含量：</strong>每平方米建筑面积的材料含量</li>
              <li><strong>单价：</strong>材料单价</li>
              <li><strong>单方：</strong>每平方米建筑面积的某种费用</li>
            </ul>

            <h4 class="info-subtitle">数据格式</h4>
            <p class="info-text">
              Excel 文件必须包含以下列：专业工程、业态/核算对象、建筑面积、结构形式、基础类型、层高、指标名称、指标类型、指标值
            </p>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { Upload, Search, DataLine } from '@element-plus/icons-vue'

const router = useRouter()

const goToImport = () => {
  router.push('/import')
}

const goToQuery = () => {
  router.push('/query')
}
</script>

<style scoped>
.home {
  padding: 20px 0;
}

.welcome-section {
  margin-bottom: 30px;
}

.welcome-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
}

.welcome-card :deep(.el-card__body) {
  padding: 40px;
}

.welcome-content {
  text-align: center;
  color: white;
}

.welcome-title {
  font-size: 32px;
  font-weight: 600;
  margin-bottom: 16px;
  letter-spacing: 1px;
}

.welcome-description {
  font-size: 18px;
  opacity: 0.95;
  margin: 0;
}

.features-section {
  margin-bottom: 30px;
}

.feature-card {
  cursor: pointer;
  transition: all 0.3s;
  height: 100%;
}

.feature-card:hover {
  transform: translateY(-5px);
}

.feature-card :deep(.el-card__body) {
  padding: 30px;
  text-align: center;
}

.feature-icon {
  font-size: 48px;
  color: #409eff;
  margin-bottom: 16px;
}

.feature-title {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 12px;
}

.feature-desc {
  color: #606266;
  font-size: 14px;
  margin: 0;
}

.info-section {
  margin-bottom: 30px;
}

.info-card {
  margin-bottom: 20px;
}

.info-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

.info-content {
  padding: 10px 0;
}

.info-subtitle {
  font-size: 16px;
  font-weight: 600;
  color: #409eff;
  margin: 24px 0 16px 0;
  padding-bottom: 8px;
  border-bottom: 2px solid #409eff;
}

.info-list {
  list-style: none;
  padding: 0;
  margin: 0 0 20px 0;
}

.info-list li {
  padding: 8px 0;
  color: #606266;
  font-size: 14px;
}

.info-list strong {
  color: #303133;
}

.info-text {
  color: #606266;
  font-size: 14px;
  line-height: 1.8;
}
</style>
