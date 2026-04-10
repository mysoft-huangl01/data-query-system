# 数据查询界面修复总结

## 问题描述

用户报告"数据查询界面无法显示"问题。

## 根本原因

数据库中外键关系不匹配：

**business_types 表：**
- ID范围：29-42（14条记录）

**cost_indicators 表：**
- business_id 范围：0-13（350条记录）

这导致 JOIN 查询时找不到匹配的业态记录，返回空结果。

## 修复过程

### 1. 数据库诊断

```bash
# 检查业务表ID范围
SELECT MIN(id), MAX(id) FROM business_types;
# 结果：29, 42

# 检查指标表business_id范围
SELECT MIN(business_id), MAX(business_id) FROM cost_indicators;
# 结果：0, 13

# 发现孤立的指标记录
SELECT COUNT(*) FROM cost_indicators ci
LEFT JOIN business_types bt ON ci.business_id = bt.id
WHERE bt.id IS NULL;
# 结果：350（全部孤立）
```

### 2. 数据修复

更新 cost_indicators 表中的 business_id，使其与 business_types 表的实际ID匹配：

```python
# 将 business_id 从 0-13 映射到实际的 business_types ID (29-42)
business_ids = [29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42]
for old_id, new_id in enumerate(business_ids):
    UPDATE cost_indicators
    SET business_id = new_id
    WHERE business_id = old_id
```

### 3. 代码修复

更新 `mock_data.py` 以防止将来出现同样的问题：

```python
# 修改前：使用 enumerate 生成 business_id
for project_id, project in enumerate(projects):
    indicators.append({'business_id': project_id, ...})

# 修改后：使用业态名称作为临时 business_id
for project in projects:
    business_id = project['business_name']  # "高层", "别墅" 等
    indicators.append({'business_id': business_id, ...})
```

这样 `cache_service.import_data()` 可以正确地将业态名称映射到数据库ID。

## 验证结果

### 数据统计

- ✅ 项目总数：14个
- ✅ 指标总数：350个
- ✅ 业态类型：6种（高层、别墅、商业、办公、洋房、小高层）
- ✅ 专业工程：3种（土石方及基础工程、结构工程、建筑工程）

### 测试用例

**1. 无筛选条件查询**
```
POST /api/query/pivot
Body: {}
结果：返回14个项目的完整数据
```

**2. 按专业工程筛选**
```
POST /api/query/pivot
Body: {"professional_type": "结构工程"}
结果：返回14个项目，每个项目仅包含结构工程指标（钢筋、混凝土、模板、钢结构）
```

**3. 数据结构验证**
```json
{
  "pivot_data": {
    "锦绣高层府8期": {
      "business_name": "高层",
      "indicators": {
        "基坑围护": 164.9,
        "桩基工程": 241.05,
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

## 访问方式

### 前端
- URL: http://localhost:5173/query
- 功能：
  - 左侧：专业工程列表（可点击选择）
  - 右侧：
    - 业态筛选下拉框
    - 指标类型按钮组（含量/单价/单方/建筑单方）
    - 数据表格（项目名称、业态、指标列）
    - 查询结果统计

### 后端API
- URL: http://localhost:8000/api/query/pivot
- 方法: POST
- 参数:
  ```json
  {
    "professional_type": "结构工程",  // 可选
    "business_name": "高层",          // 可选
    "indicator_type": "含量"           // 可选
  }
  ```

## 关键文件

1. `/Users/jason/CC_workspace/backend/app/services/data_service.py` (line 118-183)
   - `query_indicators_pivot()` 方法

2. `/Users/jason/CC_workspace/backend/app/api/query.py` (line 55-102)
   - `/query/pivot` 端点

3. `/Users/jason/CC_workspace/frontend/src/components/DataTable.vue`
   - 数据表格组件

4. `/Users/jason/CC_workspace/frontend/src/views/DataQuery.vue`
   - 数据查询页面（左右布局）

## 后续建议

1. ✅ **已修复**：数据库外键关系
2. ✅ **已修复**：mock_data.py 中的 business_id 生成逻辑
3. ⚠️ **建议**：添加数据库约束防止外键不匹配
   ```sql
   CREATE TRIGGER validate_business_id
   BEFORE INSERT ON cost_indicators
   FOR EACH ROW
   BEGIN
     SELECT CASE
       WHEN NOT EXISTS (SELECT 1 FROM business_types WHERE id = NEW.business_id)
       THEN RAISE(ABORT, 'Foreign key violation')
     END;
   END;
   ```

## 状态

✅ **问题已解决** - 数据查询界面现在可以正常显示数据

---

**修复日期：** 2026-04-09
**修复人员：** Claude Code
**影响范围：** 数据库、后端 API
