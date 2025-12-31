# 🗄️ MySQL数据库配置指南

## 📋 概述

项目已升级为使用MySQL数据库存储病人数据，替代原来的JSON文件存储。

## 🔧 安装MySQL

### Windows
1. 下载MySQL安装包：https://dev.mysql.com/downloads/mysql/
2. 运行安装程序，选择"Developer Default"
3. 设置root密码（记住这个密码）
4. 完成安装

### Mac
```bash
# 使用Homebrew安装
brew install mysql

# 启动MySQL服务
brew services start mysql

# 设置root密码
mysql_secure_installation
```

### Linux (Ubuntu/Debian)
```bash
# 安装MySQL
sudo apt update
sudo apt install mysql-server

# 启动MySQL服务
sudo systemctl start mysql

# 设置root密码
sudo mysql_secure_installation
```

## ⚙️ 配置步骤

### 1. 安装Python依赖
```bash
pip install pymysql -i https://pypi.tuna.tsinghua.edu.cn/simple
```

或者安装所有依赖：
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 2. 配置数据库连接

编辑 `.env` 文件，添加MySQL配置：

```env
# MySQL数据库配置
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=你的MySQL密码
MYSQL_DATABASE=fruit_system
```

**重要**：
- `MYSQL_HOST`: 数据库服务器地址（本地使用localhost）
- `MYSQL_PORT`: 端口号（默认3306）
- `MYSQL_USER`: 数据库用户名（默认root）
- `MYSQL_PASSWORD`: 你设置的MySQL密码
- `MYSQL_DATABASE`: 数据库名称（fruit_system）

### 3. 初始化数据库

运行初始化脚本：
```bash
python init_database.py
```

这个脚本会：
- ✅ 创建数据库 `fruit_system`
- ✅ 创建9个数据表
- ✅ 插入示例数据（5个病人）
- ✅ 验证数据完整性

### 4. 验证安装

如果看到以下输出，说明安装成功：
```
============================================================
✅ 数据库初始化完成！
============================================================

下一步:
1. 确认 .env 文件中的数据库配置正确
2. 运行 python run.py 启动服务
3. 访问 http://localhost:5000
```

## 📊 数据库结构

### 核心表

#### 1. patients - 病人基本信息
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 病人ID（主键）|
| name | VARCHAR(50) | 姓名 |
| age | INT | 年龄 |
| gender | ENUM | 性别（男/女/未知）|
| phone | VARCHAR(20) | 联系电话 |
| created_at | TIMESTAMP | 创建时间 |

#### 2. conditions - 疾病表
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 疾病ID（主键）|
| condition_name | VARCHAR(50) | 疾病名称 |
| description | TEXT | 疾病描述 |

#### 3. allergies - 过敏源表
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 过敏源ID（主键）|
| allergy_name | VARCHAR(50) | 过敏源名称 |
| description | TEXT | 过敏源描述 |

#### 4. restrictions - 饮食限制表
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 限制ID（主键）|
| restriction_name | VARCHAR(50) | 限制名称 |
| description | TEXT | 限制描述 |

### 关联表

- **patient_conditions**: 病人-疾病关联
- **patient_allergies**: 病人-过敏关联
- **patient_restrictions**: 病人-饮食限制关联

### 记录表（可选）

- **detection_records**: 识别记录
- **recommendation_records**: 推荐记录

## 🎯 示例数据

初始化后会创建5个示例病人：

| ID | 姓名 | 年龄 | 疾病 | 过敏 | 限制 |
|----|------|------|------|------|------|
| 1 | 张三 | 65 | 糖尿病、高血压 | 芒果 | - |
| 2 | 李四 | 58 | 肾病 | - | 杨桃、香蕉 |
| 3 | 王五 | 72 | 糖尿病 | 猕猴桃 | - |
| 4 | 赵六 | 45 | 高血压、心脏病 | - | - |
| 5 | 钱七 | 68 | 痛风 | - | - |

## 🔍 常用SQL查询

### 查询所有病人
```sql
SELECT * FROM patients;
```

### 查询病人及其疾病
```sql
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
INSERT INTO patients (name, age, gender, phone)
VALUES ('新病人', 50, '男', '13800138000');
```

### 为病人添加疾病
```sql
-- 先获取病人ID和疾病ID
INSERT INTO patient_conditions (patient_id, condition_id)
VALUES (1, 1);
```

## 🐛 常见问题

### 问题1: 连接失败
**错误**: `Can't connect to MySQL server`

**解决方案**:
1. 检查MySQL服务是否启动
   ```bash
   # Windows
   net start mysql
   
   # Mac
   brew services start mysql
   
   # Linux
   sudo systemctl start mysql
   ```

2. 检查 `.env` 中的配置是否正确
3. 检查防火墙是否阻止了3306端口

### 问题2: 认证失败
**错误**: `Access denied for user 'root'@'localhost'`

**解决方案**:
1. 检查密码是否正确
2. 重置MySQL密码：
   ```bash
   # Mac/Linux
   sudo mysql
   ALTER USER 'root'@'localhost' IDENTIFIED BY '新密码';
   FLUSH PRIVILEGES;
   
   # Windows
   # 使用MySQL Workbench重置密码
   ```

### 问题3: 数据库不存在
**错误**: `Unknown database 'fruit_system'`

**解决方案**:
运行初始化脚本：
```bash
python init_database.py
```

### 问题4: 表已存在
**错误**: `Table 'patients' already exists`

**解决方案**:
这是正常的，说明表已经创建过了。如果需要重新创建：
```sql
DROP DATABASE fruit_system;
```
然后重新运行 `python init_database.py`

### 问题5: pymysql模块未找到
**错误**: `ModuleNotFoundError: No module named 'pymysql'`

**解决方案**:
```bash
pip install pymysql
```

## 🔐 安全建议

### 生产环境
1. **不要使用root用户**
   ```sql
   -- 创建专用用户
   CREATE USER 'fruit_user'@'localhost' IDENTIFIED BY '强密码';
   GRANT ALL PRIVILEGES ON fruit_system.* TO 'fruit_user'@'localhost';
   FLUSH PRIVILEGES;
   ```

2. **使用强密码**
   - 至少12位
   - 包含大小写字母、数字、特殊字符

3. **限制远程访问**
   - 只允许必要的IP访问
   - 使用防火墙规则

4. **定期备份**
   ```bash
   # 备份数据库
   mysqldump -u root -p fruit_system > backup.sql
   
   # 恢复数据库
   mysql -u root -p fruit_system < backup.sql
   ```

## 📝 数据库管理工具

### 推荐工具
1. **MySQL Workbench** (官方工具)
   - 下载: https://dev.mysql.com/downloads/workbench/
   - 功能: 可视化管理、查询、设计

2. **phpMyAdmin** (Web界面)
   - 适合: 熟悉Web界面的用户

3. **DBeaver** (跨平台)
   - 下载: https://dbeaver.io/
   - 功能: 支持多种数据库

4. **Navicat** (商业软件)
   - 功能强大，但需要付费

## 🚀 启动项目

配置完成后：

```bash
# 1. 确认MySQL服务运行中
# 2. 确认数据库已初始化
# 3. 启动Flask服务
python run.py

# 4. 访问系统
# http://localhost:5000
```

## 📊 性能优化

### 索引优化
数据库已经创建了必要的索引：
- 主键索引
- 外键索引
- 常用查询字段索引

### 查询优化
- 使用JOIN代替子查询
- 使用GROUP_CONCAT合并多行数据
- 添加WHERE条件限制结果集

### 连接池（高级）
如果需要处理大量并发，可以使用连接池：
```python
from dbutils.pooled_db import PooledDB
import pymysql

pool = PooledDB(
    creator=pymysql,
    maxconnections=10,
    host='localhost',
    user='root',
    password='password',
    database='fruit_system'
)
```

## ✅ 检查清单

部署前确认：
- [ ] MySQL已安装并启动
- [ ] .env文件已配置数据库连接
- [ ] pymysql已安装
- [ ] 运行init_database.py成功
- [ ] 可以查询到示例数据
- [ ] Flask服务可以正常启动
- [ ] 前端可以获取病人列表

---

**祝你配置顺利！** 🎉

如有问题，请检查错误信息并参考常见问题部分。
