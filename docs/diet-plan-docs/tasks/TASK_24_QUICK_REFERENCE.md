# Task 24: 部署准备 - 快速参考

## 📦 新建文件

1. **migrate_database.py** - 数据库迁移脚本
   - 自动创建饮食计划相关表
   - 创建性能优化索引
   - 验证迁移结果

2. **DEPLOYMENT_CHECKLIST.md** - 部署检查清单
   - 100+检查项
   - 完整的部署流程
   - 可打印使用

3. **TASK_24_DEPLOYMENT_SUMMARY.md** - 任务完成总结
4. **TASK_24_QUICK_REFERENCE.md** - 本文档

## 📝 更新文件

1. **README.md** - 项目说明
   - 新增4个功能模块说明
   - 更新技术栈
   - 完整的使用指南

2. **DEPLOYMENT_GUIDE.md** - 部署指南
   - 新增MySQL安装步骤
   - 新增数据库初始化步骤
   - 新增版本升级流程

3. **.kiro/specs/daily-diet-plan/tasks.md** - 标记Task 24完成

## 🚀 快速部署命令

### 新环境部署
```bash
# 1. 安装依赖
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 2. 创建数据库
mysql -u root -p
CREATE DATABASE fruit_health;
exit;

# 3. 配置环境变量
copy .env.example .env
# 编辑 .env 文件

# 4. 初始化数据库
python init_database.py
python init_diet_tables.py

# 5. 性能优化
python optimize_performance.py

# 6. 启动应用
python run.py
```

### 版本升级
```bash
# 1. 备份数据
copy data\patients.json data\patients.json.backup
mysqldump -u root -p fruit_health > backup.sql

# 2. 运行迁移
python migrate_database.py

# 3. 性能优化
python optimize_performance.py

# 4. 启动测试
python run.py
```

## 📋 必需配置项

### .env 文件
```env
# 智谱AI
ZHIPU_API_KEY=你的密钥

# 百度AI
BAIDU_APP_ID=你的APP_ID
BAIDU_API_KEY=你的API_KEY
BAIDU_SECRET_KEY=你的SECRET_KEY

# MySQL
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=你的密码
MYSQL_DATABASE=fruit_health
```

## ✅ 快速测试

### 启动检查
```bash
python run.py
```
应看到:
- ✅ 百度AI检测服务已启动
- ✅ MySQL数据库连接成功
- * Running on http://0.0.0.0:5000

### 功能测试
1. 访问 http://localhost:5000
2. 选择病人
3. 测试饮食计划生成
4. 测试提醒设置
5. 测试历史记录
6. 测试统计报告

## 📚 文档索引

### 部署相关
- `DEPLOYMENT_GUIDE.md` - 完整部署指南
- `DEPLOYMENT_CHECKLIST.md` - 检查清单
- `MYSQL_SETUP.md` - MySQL配置
- `QUICK_START_MYSQL.md` - MySQL快速开始

### 功能相关
- `README.md` - 项目概述
- `DIET_PLAN_GUIDE.md` - 饮食计划指南
- `PERFORMANCE_OPTIMIZATION_GUIDE.md` - 性能优化

### API文档
- `DIET_PLAN_API.md` - 饮食计划API
- `INTAKE_RECORD_API.md` - 摄入记录API
- `REMINDER_API_IMPLEMENTATION.md` - 提醒API
- `STATISTICS_API_QUICK_REFERENCE.md` - 统计API

## 🔧 常见问题

### MySQL连接失败
```bash
# 检查MySQL服务
mysql -u root -p

# 验证配置
cat .env | findstr MYSQL
```

### 表不存在
```bash
# 运行初始化
python init_database.py
python init_diet_tables.py

# 或运行迁移
python migrate_database.py
```

### 端口被占用
```bash
# 查看端口占用
netstat -ano | findstr :5000

# 修改端口（在.env中）
FLASK_PORT=5001
```

## 📊 系统要求

- Python 3.8+
- MySQL 5.7+
- 现代浏览器
- 2GB+ RAM
- 1GB+ 磁盘空间

## 🎯 部署成功标志

- [x] 应用启动无错误
- [x] 数据库连接成功
- [x] 所有页面可访问
- [x] 饮食计划功能正常
- [x] 提醒功能正常
- [x] 历史记录功能正常
- [x] 统计报告功能正常

---

**完成时间**: 2024年
**任务状态**: ✅ 已完成
