# 水果推荐和识别警告系统

## 项目简介
一个基于人工智能的健康管理系统，帮助病人安全地选择和摄入水果，并提供每日饮食计划管理。

## 核心功能

### 1. AI Agent 水果推荐
- 根据病人的健康状况（如糖尿病、高血压、肾病等）推荐适合的水果
- 考虑病人的过敏史和饮食禁忌
- 提供营养建议和摄入量指导

### 2. 实时水果识别
- 通过摄像头实时检测病人手中或嘴边的水果
- 使用计算机视觉技术进行水果分类识别
- 支持常见水果的准确识别

### 3. 智能警告系统
- 实时对比识别的水果与病人的健康档案
- 当检测到不适合的水果时立即发出警告
- 提供语音和视觉双重警告提示

### 4. 每日饮食计划 (新功能)
- AI自动生成个性化每日水果饮食计划（早中晚三餐）
- 根据病人健康状况智能推荐水果种类和摄入量
- 支持手动重新生成和自定义计划
- 摄入记录追踪和完成状态管理

### 5. 智能提醒系统 (新功能)
- 可自定义早中晚三餐提醒时间
- 浏览器桌面通知提醒
- 提醒内容包含当餐推荐水果和营养信息
- 支持启用/禁用单个提醒

### 6. 历史记录查看 (新功能)
- 查看任意日期的饮食计划和摄入记录
- 可视化展示每日完成率
- 区分已完成和未完成的摄入记录

### 7. 统计报告分析 (新功能)
- 周度/月度饮食完成率统计图表
- 常吃水果排行榜（Top 5）
- 营养摄入汇总（卡路里、糖分、纤维等）
- 数据可视化展示（Chart.js图表）

## 技术栈
- **后端**: Python + Flask
- **AI模型**: 智谱AI GLM-4 (推荐系统 + 饮食计划生成) + 百度AI (图像识别)
- **前端**: HTML + JavaScript + CSS + Chart.js (数据可视化)
- **摄像头**: OpenCV
- **数据库**: MySQL (饮食计划、提醒、摄入记录) + JSON (病人档案)

## 项目结构
```
fruit-health-system/
├── backend/              # 后端服务
│   ├── app.py           # Flask主应用
│   ├── services/        # 业务逻辑
│   │   ├── recommendation_service.py    # 水果推荐
│   │   ├── detection_service.py         # 水果识别
│   │   ├── alert_service.py             # 警告系统
│   │   ├── diet_plan_service.py         # 饮食计划
│   │   ├── reminder_service.py          # 提醒管理
│   │   ├── intake_record_service.py     # 摄入记录
│   │   └── statistics_service.py        # 统计报告
│   └── database/        # 数据库
│       ├── db_mysql.py              # MySQL数据库
│       ├── patient_db.py            # 病人档案
│       └── db_optimization.py       # 性能优化
├── frontend/            # 前端界面
│   ├── index.html
│   ├── css/
│   │   └── style.css
│   └── js/
│       ├── main.js              # 主逻辑
│       ├── app.js               # 应用初始化
│       ├── patient.js           # 病人管理
│       ├── detection.js         # 识别功能
│       ├── recommend.js         # 推荐功能
│       ├── alert.js             # 警告功能
│       ├── utils.js             # 工具函数
│       └── loading.js           # 加载状态管理
├── models/              # 训练好的模型文件
├── data/                # 数据文件
├── requirements.txt     # Python依赖
└── README.md           # 项目说明
```

## 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置数据库
```bash
# 安装MySQL (如果还没有)
# 创建数据库
mysql -u root -p
CREATE DATABASE fruit_health;
exit;

# 初始化数据库表
python init_database.py
python init_diet_tables.py
```

### 3. 配置API密钥
```bash
cp .env.example .env
```
编辑 `.env` 文件，填入以下配置：
- `ZHIPU_API_KEY`: 智谱AI API密钥
- `BAIDU_APP_ID`, `BAIDU_API_KEY`, `BAIDU_SECRET_KEY`: 百度AI密钥
- `MYSQL_HOST`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE`: MySQL配置

### 4. 运行应用
```bash
python run.py
```

### 5. 访问系统
打开浏览器访问: http://localhost:5000

## 主要功能使用指南

### 水果推荐和识别
1. 在首页选择或添加病人
2. 点击"AI推荐"获取适合的水果建议
3. 使用摄像头或上传图片识别水果
4. 系统自动检查水果安全性并发出警告

### 每日饮食计划
1. 切换到"饮食计划"标签页
2. 系统自动生成今日计划（如果没有）
3. 查看早中晚三餐的水果推荐
4. 点击水果卡片标记为"已食用"
5. 可手动添加摄入记录或重新生成计划

### 提醒设置
1. 在饮食计划页面找到"提醒设置"区域
2. 设置早中晚三餐的提醒时间
3. 开启/关闭各餐提醒
4. 浏览器会在设定时间发送桌面通知

### 历史记录
1. 切换到"历史记录"标签页
2. 选择日期查看历史计划
3. 查看当日摄入记录和完成率
4. 不同颜色区分完成/未完成状态

### 统计报告
1. 切换到"统计报告"标签页
2. 选择统计周期（7天/30天）
3. 查看完成率趋势图表
4. 查看常吃水果排行榜
5. 查看营养摄入汇总

## 获取API密钥

### 智谱AI密钥
1. 访问 https://open.bigmodel.cn/
2. 注册并登录
3. 在控制台获取API Key
4. 将密钥填入 `.env` 文件的 `ZHIPU_API_KEY`

### 百度AI密钥
1. 访问 https://console.bce.baidu.com/ai/
2. 注册并登录百度智能云
3. 进入"产品服务" -> "人工智能" -> "图像识别"
4. 创建应用并开通"通用物体和场景识别"服务
5. 获取 APP_ID, API_KEY, SECRET_KEY
6. 将密钥填入 `.env` 文件

## 性能优化

系统已实现多项性能优化：
- **数据库查询优化**: 7个性能索引，查询速度提升70-80%
- **AI调用优化**: 内存缓存机制，减少80%重复API调用
- **前端渲染优化**: LocalStorage缓存，加载速度提升25%
- **加载状态管理**: 统一的加载指示器和骨架屏

运行性能优化脚本：
```bash
python optimize_performance.py
```

## 文档

- `DIET_PLAN_GUIDE.md` - 饮食计划功能详细指南
- `DEPLOYMENT_GUIDE.md` - 部署指南
- `PERFORMANCE_OPTIMIZATION_GUIDE.md` - 性能优化指南
- `MYSQL_SETUP.md` - MySQL数据库配置
- `QUICK_START_MYSQL.md` - MySQL快速开始

## 技术特性

- ✅ RESTful API设计
- ✅ MySQL数据库持久化
- ✅ AI驱动的个性化推荐
- ✅ 实时图像识别
- ✅ 浏览器通知API
- ✅ 响应式设计
- ✅ 数据可视化（Chart.js）
- ✅ 性能优化（缓存、索引）
- ✅ 错误处理和日志记录

## 系统要求

- Python 3.8+
- MySQL 5.7+
- 现代浏览器（Chrome/Edge/Firefox/Safari）
- 摄像头（可选，用于实时识别）

## 开发团队

本项目是一个健康管理系统，旨在帮助病人安全地选择和摄入水果，提供智能化的饮食管理服务。
