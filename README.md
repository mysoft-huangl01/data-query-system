# 造价指标数据台账系统

一个用于查询和管理造价指标数据的台账系统，支持按专业工程维度查看各个业态的造价指标数据。

## 项目状态

✅ **后端已完成并测试通过**
✅ **前端已完成并测试通过**

## 功能特性

- ✅ **自动Mock数据** - 系统启动时自动生成模拟数据，无需手动导入
- ✅ Excel 数据导入和解析
- ✅ 多维度数据查询（专业工程、业态、指标类型）
- ✅ 透视表数据展示
- ✅ SQLite 数据库缓存
- ✅ RESTful API 接口
- ✅ 响应式前端界面
- ✅ Vue.js 3 + Element Plus
- ✅ 拖拽上传文件
- ✅ 实时筛选和查询
- ✅ 一键生成模拟数据

## 功能特性

- ✅ Excel 数据导入和解析
- ✅ 多维度数据查询（专业工程、业态、指标类型）
- ✅ 透视表数据展示
- ✅ SQLite 数据库缓存
- ✅ RESTful API 接口

## 技术栈

### 后端
- FastAPI 0.135+ - 高性能 Web 框架
- SQLAlchemy 2.0+ - ORM
- Pydantic 2.5+ - 数据验证
- Pandas 2.2+ - Excel 数据处理
- OpenPyXL 3.1+ - Excel 文件读写
- SQLite - 轻量级数据库

### 前端
- Vue.js 3.4+
- Element Plus 2.6+
- Vite 5.2+
- Pinia 2.1+
- Axios 1.6+

## 项目结构

```
/Users/jason/CC_workspace/
├── backend/                    # FastAPI 后端 ✅
│   ├── app/
│   │   ├── main.py            # 应用入口
│   │   ├── models/            # 数据模型
│   │   │   ├── database.py    # 数据库连接
│   │   │   ├── models.py      # ORM 模型
│   │   │   └── schemas.py     # Pydantic 模型
│   │   ├── api/               # API 路由
│   │   │   ├── upload.py      # 上传接口
│   │   │   └── query.py       # 查询接口
│   │   └── services/          # 业务逻辑
│   │       ├── excel_parser.py      # Excel 解析
│   │       ├── cache_service.py     # 数据库缓存
│   │       ├── data_service.py      # 数据查询
│   │       └── mock_data.py        # Mock数据生成
│   ├── data/
│   │   ├── cache.db          # SQLite 数据库
│   │   └── uploads/          # 上传文件目录
│   └── requirements.txt
├── frontend/                   # Vue.js 前端（待开发）
├── data_Example/               # 数据示例
│   ├── 数据示例.xlsx          # 原始模板
│   └── 数据示例_测试数据.xlsx  # 包含模拟数据的测试文件
└── docs/                       # 文档
```

## 快速开始

### 前端启动

1. 安装依赖：
```bash
cd frontend
npm install
```

2. 启动开发服务器：
```bash
npm run dev
```

前端将在 http://localhost:5173 启动

### 后端启动

后端会**自动生成Mock数据**，首次启动时无需手动导入。

如需重新生成数据，可在前端点击"生成模拟数据"按钮。

1. 安装依赖：
```bash
cd backend
pip3 install -r requirements.txt
```

2. 启动服务：
```bash
python3 -m app.main
```

服务将在 http://localhost:8000 启动

3. 访问 API 文档：http://localhost:8000/docs

### 测试 API

#### 1. 健康检查
```bash
curl http://localhost:8000/
```

#### 2. 上传 Excel 文件
```bash
curl -X POST -F "file=@data_Example/数据示例_测试数据.xlsx" \
  http://localhost:8000/api/upload/excel
```

#### 3. 获取专业工程类型
```bash
curl http://localhost:8000/api/query/professional-types
```

#### 4. 透视表查询
```bash
curl -X POST -H "Content-Type: application/json" \
  -d '{"professional_type": "结构工程", "indicator_type": "含量"}' \
  http://localhost:8000/api/query/pivot
```

响应示例：
```json
{
  "pivot_data": {
    "高层": {
      "钢筋": 55.0,
      "混凝土": 0.45,
      "模板": 3.2,
      "钢结构": 15.0
    }
  },
  "business_info": {
    "高层": {
      "area": 50000.0,
      "structure_type": "框架结构",
      "foundation_type": "筏板基础",
      "floor_height": 3.0
    }
  }
}
```

## Mock 数据功能

### 自动初始化

系统在首次启动时会自动检测数据库状态：
- 如果数据库为空 → 自动生成模拟数据
- 如果数据库有数据 → 保留现有数据

### 模拟数据内容

系统会自动生成包含以下内容的模拟数据：

**业态类型（6种）：**
- 高层
- 别墅
- 商业
- 办公
- 洋房
- 小高层

**专业工程（3种）：**
- 土石方及基础工程（3个指标）
- 结构工程（4个指标 × 3种类型 = 12个）
- 建筑工程（10个指标）

**指标类型：**
- 建筑单方、含量、单价、单方

**数据特点：**
- 根据不同业态调整指标数值
- 包含随机变化，更加真实
- 涵盖所有专业工程和指标类型

### 手动重新生成

在数据导入页面可以随时重新生成模拟数据：
1. 点击"生成模拟数据"按钮
2. 确认清空现有数据
3. 系统自动生成新的随机数据

### 与Excel导入共存

- Mock数据和Excel导入数据可以共存
- 每次上传Excel会清空所有现有数据
- 生成模拟数据会清空所有现有数据
- 可根据需要在两者间切换

## 数据格式

### Excel 文件格式

| 专业工程 | 业态/核算对象 | 建筑面积 | 结构形式 | 基础类型 | 层高 | 指标名称 | 指标类型 | 指标值 |
|---------|-------------|---------|---------|---------|-----|---------|---------|--------|
| 土石方及基础工程 | 高层 | 50000 | 框架结构 | 筏板基础 | 3 | 基坑围护 | 建筑单方 | 150.5 |
| 结构工程 | 高层 | 50000 | 框架结构 | 筏板基础 | 3 | 钢筋 | 含量 | 55.0 |
| 结构工程 | 高层 | 50000 | 框架结构 | 筏板基础 | 3 | 钢筋 | 单价 | 4500.0 |
| 结构工程 | 高层 | 50000 | 框架结构 | 筏板基础 | 3 | 钢筋 | 单方 | 250.0 |

### 专业工程分类

1. **土石方及基础工程**
   - 指标：基坑围护、桩基工程、土石方工程
   - 指标类型：建筑单方

2. **结构工程**
   - 指标：钢筋、混凝土、模板、钢结构
   - 指标类型：含量、单价、单方

3. **建筑工程**
   - 指标：屋面及防水、外墙面、地坪、砌筑工程、大门、内墙面、天棚、门窗工程、雨棚、栏杆
   - 指标类型：含量、单价、单方

### 指标类型说明

- **建筑单方**：每平方米建筑面积的造价
- **含量**：每平方米建筑面积的材料含量
- **单价**：材料单价
- **单方**：每平方米建筑面积的某种费用

## 使用说明

### 访问系统

1. **启动后端**（如未运行）：
```bash
cd /Users/jason/CC_workspace/backend
python3 -m app.main
```

2. **启动前端**（如未运行）：
```bash
cd /Users/jason/CC_workspace/frontend
npm run dev
```

3. **访问系统**：打开浏览器访问 http://localhost:5173

### 主要功能

#### 1. 首页
- 系统介绍
- 快速导航到各功能模块

#### 2. 数据导入
- 拖拽上传 Excel 文件
- 支持文件格式验证
- 实时显示上传进度
- 查看缓存统计信息
- 清空缓存功能

#### 3. 数据查询
- 按专业工程筛选
- 按业态筛选
- 按指标类型筛选（含量/单价/单方/建筑单方）
- 透视表格式展示
- 数据分页
- 实时更新

## API 接口

### 上传相关

- `POST /api/upload/excel` - 上传并导入 Excel 文件
- `POST /api/upload/mock-data` - 生成模拟数据（自动初始化）
- `DELETE /api/upload/cache` - 清空缓存
- `GET /api/upload/stats` - 获取缓存统计

### 查询相关

- `POST /api/query/business` - 查询业态及指标数据
- `POST /api/query/pivot` - 透视表查询
- `GET /api/query/professional-types` - 获取专业工程类型
- `GET /api/query/business-types` - 获取业态类型
- `GET /api/query/indicator-types` - 获取指标类型
- `GET /api/query/indicator-names` - 获取指标名称
- `POST /api/query/count` - 获取记录总数

## 开发进度

### 已完成 ✅

**后端：**
- [x] 后端框架搭建
- [x] 数据库模型设计
- [x] Excel 解析服务
- [x] 数据导入接口
- [x] 数据查询接口
- [x] 透视表查询
- [x] API 测试

**前端：**
- [x] Vue.js 3 + Vite 项目初始化
- [x] Element Plus UI 组件库配置
- [x] Vue Router 路由配置
- [x] Pinia 状态管理
- [x] Axios API 封装
- [x] 数据导入页面
- [x] 文件上传组件（支持拖拽）
- [x] 数据查询页面
- [x] 筛选面板组件
- [x] 数据表格组件（透视表展示）
- [x] 主页面和布局

### 待开发 🚧

- [ ] 数据导出功能
- [ ] 数据可视化图表
- [ ] 用户权限管理
- [ ] 数据版本控制
- [ ] 单元测试
- [ ] E2E 测试

## 测试文件

- `data_Example/数据示例.xlsx` - 原始模板（无数据）
- `data_Example/数据示例_测试数据.xlsx` - 包含模拟数据的测试文件

## 注意事项

1. Excel 文件必须包含所有必需的列
2. 指标值可以是数字或空值（NaN）
3. 同一个业态的基础信息（建筑面积、结构形式等）在多行中应保持一致
4. 每次上传会清空旧数据并导入新数据

## 未来改进

- [ ] 支持多个业态的对比分析
- [ ] 数据可视化图表
- [ ] 用户权限管理
- [ ] 数据版本控制
- [ ] 导出功能优化
- [ ] 前端界面开发

## 许可证

MIT License
