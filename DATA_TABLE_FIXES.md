# 数据表格显示问题修复说明

## 问题描述

根据截图 ~/error/2.png，存在两个问题：

### 问题1：需要去掉"数据展示"标题区域
**位置：** DataTable组件顶部的卡片头部
**显示内容：** "数据展示"标题和统计信息标签

### 问题2：指标列没有数值，全部显示"-"
**现象：** 表格中项目名称和业态正常显示，但所有指标列都显示"-"
**原因：** 动态列计算逻辑错误，包含了非指标字段

---

## 修复内容

### 修复1：移除"数据展示"标题区域

**文件：** `/Users/jason/CC_workspace/frontend/src/components/DataTable.vue`

**修改前（第2-17行）：**
```vue
<template>
  <el-card class="data-table">
    <template #header>
      <div class="table-header">
        <span class="table-title">数据展示</span>
        <div v-if="pivotData" class="table-actions">
          <el-tag
            v-for="(value, key) in businessInfo"
            :key="key"
            type="info"
            style="margin-right: 10px"
          >
            {{ key }}: {{ formatValue(value) }}
          </el-tag>
        </div>
      </div>
    </template>

    <div v-if="!pivotData || Object.keys(pivotData).length === 0" class="empty-state">
      ...
```

**修改后：**
```vue
<template>
  <el-card class="data-table">
    <div v-if="!pivotData || Object.keys(pivotData).length === 0" class="empty-state">
      ...
```

**效果：**
- ✅ 移除了整个卡片头部
- ✅ 表格直接显示，更简洁
- ✅ 节省页面空间

---

### 修复2：修正动态列计算逻辑

**文件：** `/Users/jason/CC_workspace/frontend/src/components/DataTable.vue`

**问题原因：**

原代码（第127-131行）会遍历`projectData`的所有键，包括`business_name`和`indicators`：
```javascript
// ❌ 错误逻辑
Object.values(props.pivotData).forEach(indicatorsMap => {
  Object.keys(indicatorsMap).forEach(indicator => {
    indicators.add(indicator)  // 会添加 business_name 和 indicators 键
  })
})
```

这导致：
- `business_name`被当作列名
- `indicators`（对象本身）被当作列名
- 真正的指标列被隐藏或错误显示

**修改后（第121-134行）：**
```javascript
// ✅ 正确逻辑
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
```

**关键改进：**
1. 明确检查`projectData.indicators`是否存在
2. 只遍历`indicators`对象内部的键
3. 避免将`business_name`和`indicators`作为列名

**添加的调试日志（第140-147行）：**
```javascript
const tableData = computed(() => {
  if (!props.pivotData) return []

  const data = []
  Object.entries(props.pivotData).forEach(([projectName, projectData]) => {
    const row = {
      projectName: projectName,
      businessName: projectData.business_name,
      ...projectData.indicators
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
```

---

## 数据结构说明

### API返回的数据格式
```json
{
  "pivot_data": {
    "锦绣高层府8期": {
      "business_name": "高层",
      "indicators": {
        "基坑围护": 164.9,
        "桩基工程": 241.05,
        "土石方工程": 72.38,
        "钢筋": 228.11,
        "混凝土": 141.45,
        "模板": 234.04,
        "钢结构": 67.5,
        ...
      }
    }
  },
  "business_info": {
    "锦绣高层府8期": {
      "business_name": "高层",
      "area": 39545.0,
      "structure_type": "框剪结构",
      "foundation_type": "筏板基础",
      "floor_height": 3.0
    }
  }
}
```

### DataTable组件处理后的行数据
```javascript
{
  projectName: "锦绣高层府8期",
  businessName: "高层",
  "基坑围护": 164.9,
  "桩基工程": 241.05,
  "土石方工程": 72.38,
  "钢筋": 228.11,
  "混凝土": 141.45,
  "模板": 234.04,
  "钢结构": 67.5,
  "屋面及防水": 108.44,
  ...
}
```

### 动态生成的列名
```javascript
[
  "地坪",
  "大门",
  "基坑围护",
  "内墙面",
  "栏杆",
  "外墙面",
  "天棚",
  "模板",
  "桩基工程",
  "混凝土",
  "砌筑工程",
  "钢筋",
  "钢结构",
  "屋面及防水",
  "门窗工程",
  "雨棚",
  "土石方工程"
]
```

---

## 验证修复

### 步骤1：刷新浏览器

访问：http://localhost:5173/query

**强制刷新：**
- Windows: `Ctrl + Shift + R`
- Mac: `Cmd + Shift + R`

### 步骤2：检查页面显示

**修复后应该看到：**

✅ **没有"数据展示"标题**
- 表格直接显示，没有顶部标题栏
- 更简洁的界面

✅ **表格正常显示数据**
```
项目名称           | 业态 | 基坑围护 | 桩基工程 | 土石方工程 | 钢筋   | 混凝土 | 模板   | ...
------------------|------|----------|----------|------------|--------|--------|--------|------
锦绣高层府8期      | 高层 | 164.90   | 241.05   | 72.38      | 228.11 | 141.45 | 234.04 | ...
万科高层广场4期    | 高层 | 99.71    | 194.21   | 72.85      | 223.86 | 221.92 | 252.00 | ...
保利高层广场9期    | 高层 | 84.52    | 290.86   | 66.05      | 274.43 | 148.09 | 356.78 | ...
```

✅ **所有指标列都有数值**
- 不再显示"-"
- 数值格式化正确（小数点后2位）

### 步骤3：检查控制台日志

**打开浏览器开发者工具（F12）→ Console**

应该看到：
```
📊 DataTable tableData computed: {
  rows: 14,
  firstRow: {
    projectName: "锦绣高层府8期",
    businessName: "高层",
    "基坑围护": 164.9,
    "桩基工程": 241.05,
    ...
  },
  dynamicColumns: ["地坪", "大门", "基坑围护", ...]
}
```

### 步骤4：测试功能

1. **切换专业工程**
   - 点击左侧"结构工程"
   - 表格应该更新显示：
     - 钢筋、混凝土、模板、钢结构 4列
     - 所有列都有数值

2. **筛选业态**
   - 选择"别墅"
   - 表格只显示别墅项目
   - 指标数值正常显示

3. **切换指标类型**
   - 点击不同的指标类型按钮
   - 根据专业工程的不同，显示不同的指标列

---

## 技术细节

### 为什么原来的逻辑会显示"-"？

**问题代码：**
```javascript
// dynamicColumns包含了错误的列名
const indicators = new Set()
Object.values(props.pivotData).forEach(indicatorsMap => {
  Object.keys(indicatorsMap).forEach(indicator => {
    indicators.add(indicator)  // 添加了所有键，包括business_name和indicators
  })
})
// 结果：["business_name", "indicators", "基坑围护", "桩基工程", ...]
```

**tableData中的数据：**
```javascript
{
  projectName: "锦绣高层府8期",
  businessName: "高层",  // business_name的值
  "基坑围护": 164.9,
  "桩基工程": 241.05,
  // 注意：没有名为"business_name"或"indicators"的属性
}
```

**结果：**
- 当尝试显示`row["business_name"]`（列名）时，实际数据是`row.businessName`
- `row["business_name"]` = undefined
- `formatIndicatorValue(undefined)` = "-"
- 所有错误的列都显示"-"

### 修复后的数据流

```javascript
// 1. API返回数据
{
  "锦绣高层府8期": {
    "business_name": "高层",
    "indicators": {"基坑围护": 164.9, ...}
  }
}

// 2. dynamicColumns提取正确的列名
["基坑围护", "桩基工程", ...]  // 不包含business_name和indicators

// 3. tableData展开indicators
{
  projectName: "锦绣高层府8期",
  businessName: "高层",
  "基坑围护": 164.9,  // 从indicators中展开
  "桩基工程": 241.05,
  ...
}

// 4. 表格正确显示
row["基坑围护"] = 164.9  ✅ 正确匹配
```

---

## 预期效果

修复完成后：

✅ **界面更简洁**
- 没有"数据展示"标题
- 表格直接展示数据

✅ **数据正确显示**
- 所有指标列都有数值
- 不再显示"-"
- 数值格式化正确

✅ **调试信息清晰**
- 控制台显示tableData计算结果
- 便于验证数据正确性

✅ **功能正常**
- 筛选功能正常
- 切换专业工程正常
- 所有交互正常

---

**修复日期：** 2026-04-09
**修复内容：** 移除标题区域 + 修正动态列计算
**影响范围：** DataTable组件显示
**测试状态：** 待验证
