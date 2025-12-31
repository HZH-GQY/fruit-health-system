# 🚀 项目部署指南

## 📦 需要传输的文件

### ✅ 必须包含的文件和文件夹
```
fruit/
├── backend/                    # 后端代码
│   ├── app.py
│   ├── __init__.py
│   ├── services/
│   │   ├── recommendation_service.py
│   │   ├── detection_service.py
│   │   ├── baidu_detection_service.py
│   │   ├── alert_service.py
│   │   ├── chat_service.py
│   │   ├── diet_plan_service.py          # 新增
│   │   ├── reminder_service.py           # 新增
│   │   ├── intake_record_service.py      # 新增
│   │   └── statistics_service.py         # 新增
│   └── database/
│       ├── patient_db.py
│       ├── db_mysql.py                   # 新增
│       ├── db_sqlite.py
│       ├── db_optimization.py            # 新增
│       └── __init__.py
├── frontend/                   # 前端代码
│   ├── index.html
│   ├── css/
│   │   └── style.css
│   └── js/
│       ├── main.js
│       ├── app.js
│       ├── patient.js
│       ├── detection.js
│       ├── recommend.js
│       ├── alert.js
│       ├── utils.js
│       └── loading.js                    # 新增
├── data/                       # 数据文件
│   └── patients.json
├── models/                     # 训练模型（可选）
│   └── fruit_detector/
│       └── weights/
│           └── best.pt
├── .env.example               # 配置示例
├── requirements.txt           # Python依赖
├── run.py                     # 启动脚本
├── init_database.py           # 数据库初始化
├── init_diet_tables.py        # 饮食表初始化（新增）
├── migrate_database.py        # 数据库迁移（新增）
├── optimize_performance.py    # 性能优化（新增）
├── README.md                  # 项目说明
├── DIET_PLAN_GUIDE.md         # 饮食计划指南（新增）
└── DEPLOYMENT_GUIDE.md        # 部署指南
```

### ❌ 不需要传输的文件
```
- .env                         # 包含密钥，不要传输！
- __pycache__/                 # Python缓存
- datasets/                    # 训练数据集（太大）
- yolov8n.pt                   # 基础模型（会自动下载）
- test_*.py                    # 测试脚本
- *.pyc                        # 编译文件
```

## 🔧 在新电脑上的安装步骤

### 步骤1: 安装Python环境
```bash
# 确保Python版本 >= 3.8
python --version
```

### 步骤2: 安装MySQL数据库
```bash
# 下载并安装MySQL 5.7+
# Windows: https://dev.mysql.com/downloads/mysql/
# 创建数据库
mysql -u root -p
CREATE DATABASE fruit_health;
exit;
```

### 步骤3: 安装依赖包
```bash
# 使用清华镜像源（国内推荐）
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 或者使用默认源
pip install -r requirements.txt
```

**重要**: 需要安装百度AI SDK
```bash
pip install baidu-aip -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 步骤4: 配置环境变量
```bash
# 复制配置文件
copy .env.example .env

# 编辑 .env 文件，填入以下信息：
```

**必须配置的项目**:
```env
# 智谱AI配置（用于推荐功能和饮食计划生成）
ZHIPU_API_KEY=你的智谱AI密钥

# 百度AI配置（用于图像识别）
BAIDU_APP_ID=你的百度APP_ID
BAIDU_API_KEY=你的百度API_KEY
BAIDU_SECRET_KEY=你的百度SECRET_KEY

# MySQL数据库配置（新增）
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=你的MySQL密码
MYSQL_DATABASE=fruit_health
```

### 步骤5: 初始化数据库
```bash
# 初始化基础表
python init_database.py

# 初始化饮食计划相关表
python init_diet_tables.py

# 如果是从旧版本升级，使用迁移脚本
python migrate_database.py
```

### 步骤6: 性能优化（可选）
```bash
# 创建性能索引和优化数据库
python optimize_performance.py
```

### 步骤7: 启动服务
```bash
python run.py
```

看到以下输出表示启动成功：
```
✅ 百度AI检测服务已启动
✅ 强制使用百度AI识别服务
✅ MySQL数据库连接成功
 * Running on http://0.0.0.0:5000
```

### 步骤8: 访问系统
打开浏览器访问: http://localhost:5000

## 🔑 API密钥获取指南

### 智谱AI密钥（推荐功能）
1. 访问: https://open.bigmodel.cn/
2. 注册并登录
3. 进入"API密钥"页面
4. 创建新密钥
5. 复制密钥到 `.env` 文件的 `ZHIPU_API_KEY`

### 百度AI密钥（图像识别）
1. 访问: https://console.bce.baidu.com/ai/
2. 注册并登录百度智能云
3. 进入"产品服务" -> "人工智能" -> "图像识别"
4. 创建应用
5. 开通"通用物体和场景识别"服务
6. 获取 APP_ID, API_KEY, SECRET_KEY
7. 复制到 `.env` 文件

## 📷 摄像头功能说明

### 浏览器要求
- Chrome / Edge (推荐)
- Firefox
- Safari

### 权限设置
首次使用摄像头时，浏览器会请求权限：
1. 点击"允许"
2. 如果拒绝了，需要在浏览器设置中重新开启

### 使用方法
1. 点击"启动摄像头"按钮
2. 允许浏览器访问摄像头
3. 将水果对准摄像头
4. 点击"拍照识别"
5. 系统自动识别并检查安全性

### 备选方案：上传图片
如果摄像头不可用，可以：
1. 点击"上传图片识别"按钮
2. 选择本地图片
3. 系统会识别图片中的水果

## 🌐 网络访问配置

### 局域网访问
如果需要在同一局域网的其他设备访问：

1. 查看本机IP地址
```bash
# Windows
ipconfig

# 找到 IPv4 地址，例如: 192.168.1.100
```

2. 其他设备访问
```
http://192.168.1.100:5000
```

3. 防火墙设置
```bash
# Windows需要允许5000端口
# 控制面板 -> Windows防火墙 -> 高级设置 -> 入站规则 -> 新建规则
# 选择端口 -> TCP -> 5000 -> 允许连接
```

## 🐛 常见问题

### 问题1: 依赖安装失败
**解决方案**:
```bash
# 使用清华镜像源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 如果还是失败，逐个安装
pip install flask flask-cors python-dotenv -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install numpy opencv-python pillow -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install ultralytics zhipuai baidu-aip -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 问题2: 摄像头无法启动
**可能原因**:
- 浏览器没有权限
- 摄像头被其他程序占用
- 使用HTTP而不是HTTPS（某些浏览器要求HTTPS）

**解决方案**:
- 检查浏览器权限设置
- 关闭其他使用摄像头的程序
- 使用 localhost 访问（不要用IP地址）
- 使用上传图片功能作为替代

### 问题3: 百度AI识别失败
**错误14 (认证失败)**:
- 检查 `.env` 文件中的密钥是否正确
- 确认百度AI控制台已开通"通用物体和场景识别"服务
- 访问: https://console.bce.baidu.com/ai/#/ai/imagerecognition/overview/index

**错误216202 (图片尺寸错误)**:
- 确保图片大于15KB
- 图片分辨率建议 > 200x200

### 问题4: 智谱AI推荐失败
**解决方案**:
- 检查 `ZHIPU_API_KEY` 是否正确
- 确认智谱AI账户有余额
- 检查网络连接

### 问题5: 端口5000被占用
**解决方案**:
```bash
# 修改 .env 文件
FLASK_PORT=5001

# 或者关闭占用5000端口的程序
# Windows查看端口占用
netstat -ano | findstr :5000

# 结束进程
taskkill /PID <进程ID> /F
```

### 问题6: MySQL连接失败
**解决方案**:
- 检查MySQL服务是否启动
- 验证 `.env` 文件中的数据库配置
- 确认数据库 `fruit_health` 已创建
- 检查用户权限

```bash
# 测试MySQL连接
mysql -u root -p
USE fruit_health;
SHOW TABLES;
```

### 问题7: 数据库表不存在
**解决方案**:
```bash
# 运行初始化脚本
python init_database.py
python init_diet_tables.py

# 或使用迁移脚本
python migrate_database.py
```

## 📝 快速检查清单

部署到新电脑前，确认：
- [ ] Python 3.8+ 已安装
- [ ] MySQL 5.7+ 已安装并运行
- [ ] 所有必需文件已复制
- [ ] `.env` 文件已配置（不要复制旧的.env）
- [ ] 智谱AI密钥已获取
- [ ] 百度AI密钥已获取并开通服务
- [ ] MySQL数据库 `fruit_health` 已创建
- [ ] requirements.txt 中的包已安装
- [ ] baidu-aip 已单独安装
- [ ] 数据库表已初始化（运行 init_database.py 和 init_diet_tables.py）
- [ ] 性能优化已执行（可选，运行 optimize_performance.py）
- [ ] 防火墙允许5000端口（如需局域网访问）

## 🎯 测试步骤

1. **启动测试**
```bash
python run.py
```
看到 "Running on http://0.0.0.0:5000" 和 "MySQL数据库连接成功" 表示成功

2. **访问测试**
浏览器打开 http://localhost:5000

3. **基础功能测试**
- 选择病人 ✓
- AI推荐功能 ✓
- 摄像头识别 ✓
- 上传图片识别 ✓
- 安全检查 ✓

4. **饮食计划功能测试**
- 自动生成今日计划 ✓
- 查看早中晚三餐推荐 ✓
- 标记已食用 ✓
- 手动添加摄入记录 ✓
- 重新生成计划 ✓

5. **提醒功能测试**
- 设置提醒时间 ✓
- 开启/关闭提醒 ✓
- 浏览器通知权限 ✓
- 接收桌面通知 ✓

6. **历史记录测试**
- 选择日期查看历史 ✓
- 查看摄入记录 ✓
- 查看完成率 ✓

7. **统计报告测试**
- 查看完成率图表 ✓
- 查看常吃水果排行 ✓
- 查看营养摄入汇总 ✓
- 切换统计周期 ✓

## 💾 备份建议

定期备份以下文件：
- `data/patients.json` (病人数据)
- `.env` (配置文件，注意安全)
- `models/` (训练模型，如果有)
- MySQL数据库 (使用mysqldump备份)

**MySQL数据库备份**:
```bash
# 备份数据库
mysqldump -u root -p fruit_health > backup_fruit_health.sql

# 恢复数据库
mysql -u root -p fruit_health < backup_fruit_health.sql
```

## 🔄 版本升级

从旧版本升级到新版本：

1. **备份数据**
```bash
# 备份病人数据
copy data\patients.json data\patients.json.backup

# 备份数据库
mysqldump -u root -p fruit_health > backup_before_upgrade.sql
```

2. **更新代码**
- 复制新版本的所有代码文件
- 保留 `.env` 文件（不要覆盖）
- 保留 `data/patients.json` 文件

3. **运行迁移脚本**
```bash
python migrate_database.py
```

4. **运行性能优化**
```bash
python optimize_performance.py
```

5. **测试功能**
- 启动系统并测试所有功能
- 验证数据完整性

## 📚 相关文档

- `README.md` - 项目概述和快速开始
- `DIET_PLAN_GUIDE.md` - 饮食计划功能详细指南
- `MYSQL_SETUP.md` - MySQL数据库配置详解
- `PERFORMANCE_OPTIMIZATION_GUIDE.md` - 性能优化指南
- `QUICK_START_MYSQL.md` - MySQL快速开始指南

---
**注意**: `.env` 文件包含敏感信息，不要上传到公开的代码仓库！
