# 🚀 MySQL版本快速开始

## 📋 前提条件

- ✅ Python 3.8+
- ✅ MySQL 5.7+ 或 8.0+

## ⚡ 5步快速启动

### 步骤1: 安装MySQL（如果还没有）

**Windows**: 
- 下载安装包: https://dev.mysql.com/downloads/mysql/
- 安装时设置root密码

**Mac**:
```bash
brew install mysql
brew services start mysql
```

**Linux**:
```bash
sudo apt install mysql-server
sudo systemctl start mysql
```

### 步骤2: 安装Python依赖

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

关键依赖：
- `pymysql` - MySQL数据库驱动

### 步骤3: 配置数据库连接

编辑 `.env` 文件，修改MySQL配置：

```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=你的MySQL密码
MYSQL_DATABASE=fruit_system
```

### 步骤4: 初始化数据库

```bash
python init_database.py
```

看到以下输出表示成功：
```
============================================================
✅ 数据库初始化完成！
============================================================
```

这会创建：
- ✅ 数据库 `fruit_system`
- ✅ 9个数据表
- ✅ 5个示例病人数据

### 步骤5: 启动服务

```bash
python run.py
```

看到以下输出表示成功：
```
✅ MySQL数据库连接成功
✅ 百度AI检测服务已启动
✅ 强制使用百度AI识别服务
 * Running on http://0.0.0.0:5000
```

### 步骤6: 访问系统

打开浏览器：http://localhost:5000

## 🎯 验证功能

1. **查看病人列表** - 应该显示5个病人
2. **选择病人** - 选择"张三"
3. **AI推荐** - 点击"获取推荐"
4. **图像识别** - 上传水果图片
5. **安全检查** - 输入水果名称

## 🔧 数据库管理

### 查看数据
```bash
# 登录MySQL
mysql -u root -p

# 使用数据库
USE fruit_system;

# 查看所有病人
SELECT * FROM patients;

# 查看病人及其疾病
SELECT 
    p.name,
    p.age,
    GROUP_CONCAT(c.condition_name) as conditions
FROM patients p
LEFT JOIN patient_conditions pc ON p.id = pc.patient_id
LEFT JOIN conditions c ON pc.condition_id = c.id
GROUP BY p.id;
```

### 添加新病人
```sql
-- 添加病人基本信息
INSERT INTO patients (name, age, gender, phone)
VALUES ('新病人', 50, '男', '13800138000');

-- 获取刚插入的病人ID
SELECT LAST_INSERT_ID();

-- 为病人添加疾病（假设病人ID是6，糖尿病ID是1）
INSERT INTO patient_conditions (patient_id, condition_id)
VALUES (6, 1);
```

## 🐛 常见问题

### Q1: 连接失败
```
❌ 数据库连接失败: Can't connect to MySQL server
```

**解决**:
1. 检查MySQL是否启动
2. 检查 `.env` 中的密码是否正确
3. 检查端口3306是否被占用

### Q2: 认证失败
```
❌ Access denied for user 'root'@'localhost'
```

**解决**:
1. 确认密码正确
2. 重置MySQL密码

### Q3: 数据库不存在
```
❌ Unknown database 'fruit_system'
```

**解决**:
运行初始化脚本：
```bash
python init_database.py
```

### Q4: pymysql未安装
```
❌ ModuleNotFoundError: No module named 'pymysql'
```

**解决**:
```bash
pip install pymysql
```

## 📊 数据库结构

```
fruit_system (数据库)
├── patients (病人表)
├── conditions (疾病表)
├── allergies (过敏源表)
├── restrictions (饮食限制表)
├── patient_conditions (病人-疾病关联)
├── patient_allergies (病人-过敏关联)
├── patient_restrictions (病人-限制关联)
├── detection_records (识别记录)
└── recommendation_records (推荐记录)
```

## 🔄 从JSON迁移到MySQL

如果你之前使用JSON文件存储：

### 旧版本（JSON）
```python
# data/patients.json
{
  "patients": [...]
}
```

### 新版本（MySQL）
```python
# backend/database/patient_db.py
class PatientDatabase:
    def __init__(self):
        self.db = MySQLDatabase()
```

**优势**:
- ✅ 更好的性能
- ✅ 支持复杂查询
- ✅ 数据完整性约束
- ✅ 并发访问支持
- ✅ 易于扩展

## 📝 API不变

前端代码无需修改，API接口保持不变：
- `GET /api/patients` - 获取所有病人
- `GET /api/patient/<id>` - 获取单个病人
- `POST /api/recommend` - AI推荐
- `POST /api/detect` - 图像识别
- `POST /api/check-safety` - 安全检查

## 🎓 学习资源

- MySQL官方文档: https://dev.mysql.com/doc/
- PyMySQL文档: https://pymysql.readthedocs.io/
- SQL教程: https://www.runoob.com/sql/sql-tutorial.html

## ✅ 完整检查清单

部署前确认：
- [ ] MySQL已安装并启动
- [ ] Python依赖已安装（pymysql）
- [ ] .env文件已配置数据库连接
- [ ] 运行init_database.py成功
- [ ] 可以查询到5个示例病人
- [ ] Flask服务启动成功
- [ ] 浏览器可以访问系统
- [ ] 可以选择病人并获取推荐
- [ ] 图像识别功能正常
- [ ] 安全检查功能正常

---

**恭喜！你已经成功升级到MySQL版本！** 🎉

如有问题，请查看 `MYSQL_SETUP.md` 获取详细帮助。
