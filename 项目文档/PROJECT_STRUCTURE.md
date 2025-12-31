# 项目结构说明

## 📁 整理后的项目结构

```
fruit-health-system/
├── backend/                      # 后端代码
│   ├── app.py                   # Flask主应用
│   ├── services/                # 业务逻辑层
│   │   ├── recommendation_service.py
│   │   ├── detection_service.py
│   │   ├── baidu_detection_service.py
│   │   ├── alert_service.py
│   │   ├── chat_service.py
│   │   ├── diet_plan_service.py
│   │   ├── reminder_service.py
│   │   ├── intake_record_service.py
│   │   └── statistics_service.py
│   └── database/                # 数据库层
│       ├── db_mysql.py
│       ├── db_sqlite.py
│       ├── patient_db.py
│       └── db_optimization.py
│
├── frontend/                    # 前端代码
│   ├── index.html              # 主页面
│   ├── css/
│   │   └── style.css
│   └── js/
│       ├── main.js             # 主逻辑
│       ├── app.js              # 应用初始化
│       ├── patient.js          # 病人管理
│       ├── detection.js        # 识别功能
│       ├── recommend.js        # 推荐功能
│       ├── alert.js            # 警告功能
│       ├── utils.js            # 工具函数
│       └── loading.js          # 加载状态
│
├── data/                        # 数据文件
│   └── patients.json           # 病人档案
│
├── models/                      # AI模型文件
│   └── README.md
│
├── docs/                        # 文档目录
│   ├── diet-plan-docs/         # 饮食计划文档（已整理）
│   │   ├── README.md           # 文档索引
│   │   ├── tasks/              # 任务文档
│   │   ├── api/                # API文档
│   │   ├── implementation/     # 实现文档
│   │   ├── deployment/         # 部署文档
│   │   └── guides/             # 用户指南
│   ├── API.md                  # API总览
│   ├── ARCHITECTURE.md         # 架构说明
│   ├── DEPLOYMENT.md           # 部署说明
│   ├── ZHIPU_SETUP.md          # 智谱AI配置
│   └── BAIDU_AI_SETUP.md       # 百度AI配置
│
├── .kiro/                       # Kiro配置
│   └── specs/
│       └── daily-diet-plan/
│           ├── requirements.md  # 需求文档
│           ├── design.md        # 设计文档
│           └── tasks.md         # 任务列表
│
├── database_schema.sql          # 基础数据库结构
├── diet_tables_schema.sql       # 饮食计划表结构
├── init_database.py             # 数据库初始化
├── init_diet_tables.py          # 饮食表初始化
├── migrate_database.py          # 数据库迁移
├── optimize_performance.py      # 性能优化
│
├── .env                         # 环境变量（不提交）
├── .env.example                 # 环境变量示例
├── .gitignore                   # Git忽略文件
├── requirements.txt             # Python依赖
├── run.py                       # 启动脚本
├── README.md                    # 项目说明
├── DEPLOYMENT_GUIDE.md          # 部署指南
├── DEPLOYMENT_CHECKLIST.md      # 部署检查清单
├── MYSQL_SETUP.md               # MySQL配置
├── QUICK_START_MYSQL.md         # MySQL快速开始
├── MAC_SETUP.md                 # Mac配置指南
└── PROJECT_STRUCTURE.md         # 本文档
```

## 📝 文件说明

### 核心代码文件

#### 后端服务（backend/services/）
- `recommendation_service.py` - 水果推荐服务
- `detection_service.py` - 水果识别服务
- `baidu_detection_service.py` - 百度AI识别服务
- `alert_service.py` - 警告系统服务
- `chat_service.py` - AI对话服务
- `diet_plan_service.py` - 饮食计划服务 ⭐
- `reminder_service.py` - 提醒管理服务 ⭐
- `intake_record_service.py` - 摄入记录服务 ⭐
- `statistics_service.py` - 统计报告服务 ⭐

#### 前端模块（frontend/js/）
- `main.js` - 主要业务逻辑（包含所有新功能）
- `app.js` - 应用初始化和配置
- `patient.js` - 病人管理功能
- `detection.js` - 水果识别功能
- `recommend.js` - 推荐功能
- `alert.js` - 警告功能
- `utils.js` - 工具函数
- `loading.js` - 加载状态管理 ⭐

### 配置文件

- `.env` - 环境变量配置（包含API密钥，不提交到Git）
- `.env.example` - 环境变量示例
- `requirements.txt` - Python依赖包列表
- `run.py` - 应用启动脚本

### 数据库文件

- `database_schema.sql` - 基础表结构（patients等）
- `diet_tables_schema.sql` - 饮食计划表结构
- `init_database.py` - 初始化基础表
- `init_diet_tables.py` - 初始化饮食计划表
- `migrate_database.py` - 数据库迁移工具
- `optimize_performance.py` - 性能优化工具

### 文档文件

#### 根目录文档
- `README.md` - 项目概述和快速开始
- `DEPLOYMENT_GUIDE.md` - 完整部署指南
- `DEPLOYMENT_CHECKLIST.md` - 部署检查清单
- `MYSQL_SETUP.md` - MySQL详细配置
- `QUICK_START_MYSQL.md` - MySQL快速开始
- `MAC_SETUP.md` - Mac系统配置

#### docs/ 文档
- `API.md` - API接口总览
- `ARCHITECTURE.md` - 系统架构说明
- `DEPLOYMENT.md` - 部署说明
- `ZHIPU_SETUP.md` - 智谱AI配置指南
- `BAIDU_AI_SETUP.md` - 百度AI配置指南

#### docs/diet-plan-docs/ 整理后的文档
- `README.md` - 完整文档索引
- `tasks/` - 所有任务的实现记录（54个文件）
- `api/` - API接口文档（7个文件）
- `implementation/` - 服务实现文档（5个文件）
- `deployment/` - 部署相关文档（5个文件）
- `guides/` - 用户指南（3个文件）

## 🗑️ 已删除的文件

### 测试文件
- 所有 `test_*.py` 文件
- 所有 `test_*.html` 文件
- `verify_*.py` 文件
- `check_*.py` 文件

### 训练相关文件
- `train_*.py` - 模型训练脚本
- `download_*.py` - 模型下载脚本
- `integrate_*.py` - 集成脚本
- `setup_*.py` - 设置脚本
- `fruit_dataset.yaml` - 数据集配置

### 临时文档
- 所有 `TASK_*.md` 文件（已整理到 docs/diet-plan-docs/tasks/）
- 所有 `*_API*.md` 文件（已整理到 docs/diet-plan-docs/api/）
- 所有 `*_IMPLEMENTATION.md` 文件（已整理到 docs/diet-plan-docs/implementation/）
- 状态文件（`*_STATUS.md`, `*_COMPLETE.md`）
- 临时修复文档（`QUICK_FIX.md`, `BUG_FIX_*.md`）

### 演示文件
- `PROJECT_PRESENTATION.md`
- `DEMO_SCRIPT.md`
- `PPT_OUTLINE.md`
- `PACKAGE_CHECKLIST.md`
- `package.bat`

## 📚 如何查找文档

### 需要查看API文档
→ `docs/diet-plan-docs/api/`

### 需要了解实现细节
→ `docs/diet-plan-docs/implementation/`

### 需要部署系统
→ `DEPLOYMENT_GUIDE.md` 或 `docs/diet-plan-docs/deployment/`

### 需要查看任务记录
→ `docs/diet-plan-docs/tasks/`

### 需要用户指南
→ `docs/diet-plan-docs/guides/`

### 需要完整文档索引
→ `docs/diet-plan-docs/README.md`

## 🎯 快速开始

1. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

2. **配置环境**
   ```bash
   copy .env.example .env
   # 编辑 .env 文件
   ```

3. **初始化数据库**
   ```bash
   python init_database.py
   python init_diet_tables.py
   ```

4. **启动应用**
   ```bash
   python run.py
   ```

5. **访问系统**
   ```
   http://localhost:5000
   ```

## 📖 更多信息

详细的使用说明和配置指南请查看：
- 项目概述：`README.md`
- 部署指南：`DEPLOYMENT_GUIDE.md`
- 完整文档：`docs/diet-plan-docs/README.md`

---

**整理日期**: 2024年12月21日  
**项目状态**: ✅ 已完成，可以部署  
**版本**: 1.0.0
