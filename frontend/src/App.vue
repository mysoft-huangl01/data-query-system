<template>
  <el-container class="app-container">
    <el-header class="app-header">
      <div class="header-content">
        <h1 class="app-title">造价指标数据台账</h1>
        <nav class="nav-menu">
          <router-link to="/" class="nav-link">首页</router-link>
          <router-link to="/import" class="nav-link">数据导入</router-link>
          <router-link to="/query" class="nav-link">数据查询</router-link>
        </nav>
      </div>
    </el-header>

    <el-main class="app-main">
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
</script>

<style lang="scss" scoped>
@use "element-plus/theme-chalk/src/mixins/mixins" as *;

.app-container {
  min-height: 100vh;
}

.app-header {
  background-color: var(--el-color-primary);
  color: var(--el-color-white);
  padding: 0 20px;
  box-shadow: var(--el-box-shadow-light);
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 60px;
  max-width: 1400px;
  margin: 0 auto;
}

.app-title {
  font-size: 24px;
  font-weight: 600;
  margin: 0;
  letter-spacing: 1px;
}

.nav-menu {
  display: flex;
  gap: 30px;
}

.nav-link {
  color: var(--el-color-white);
  text-decoration: none;
  font-size: 16px;
  padding: 8px 16px;
  border-radius: var(--el-border-radius-base);
  transition: all 0.3s;

  &:hover {
    background-color: var(--el-color-primary-light-3);
  }

  &.router-link-active {
    background-color: var(--el-color-primary-light-5);
  }
}

.app-main {
  padding: 30px;
  max-width: 1400px;
  margin: 0 auto;
  background-color: var(--el-bg-color-page);
  min-height: calc(100vh - 60px);
}
</style>


