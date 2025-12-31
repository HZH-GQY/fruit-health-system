# 每日饮食计划与提醒 - 设计文档

## 概述

本设计文档描述了每日饮食计划与提醒功能的技术实现方案。该功能为家庭病人提供个性化的每日水果饮食计划，通过浏览器通知API实现定时提醒，并记录和统计病人的实际饮食情况。

## 架构

### 系统架构图

```
┌─────────────────────────────────────────────────────────────┐
│                        前端层 (Frontend)                      │
├─────────────────────────────────────────────────────────────┤
│  - 饮食计划页面 (Diet Plan Page)                             │
│  - 提醒设置页面 (Reminder Settings)                          │
│  - 历史记录页面 (History Page)                               │
│  - 统计报告页面 (Statistics Page)                            │
│  - 浏览器通知管理 (Notification Manager)                     │
└─────────────────────────────────────────────────────────────┘
                            ↓ HTTP/REST API
┌─────────────────────────────────────────────────────────────┐
│                        后端层 (Backend)                       │
├─────────────────────────────────────────────────────────────┤
│  - DietPlanService (饮食计划服务)                            │
│  - ReminderService (提醒服务)                                │
│  - IntakeRecordService (摄入记录服务)                        │
│  - StatisticsService (统计服务)                              │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                      数据库层 (Database)                      │
├─────────────────────────────────────────────────────────────┤
│  - diet_plans (饮食计划表)                                   │
│  - reminders (提醒设置表)                                     │
│  - intake_records (摄入记录表)                               │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                      外部服务 (External)                      │
├─────────────────────────────────────────────────────────────┤
│  - 智谱AI GLM-4 (AI推荐引擎)                                 │
└─────────────────────────────────────────────────────────────┘
```

### 技术栈

**前端**:
- HTML5 + CSS3 + JavaScript (ES6+)
- Notification API (浏览器通知)
- LocalStorage (本地缓存)
- Chart.js (数据可视化)

**后端**:
- Python 3.x + Flask
- 智谱AI SDK (zhipuai)
- MySQL (数据存储)

## 组件和接口

### 1. DietPlanService (饮食计划服务)

**职责**: 生成和管理每日饮食计划

**方法**:
```python
class DietPlanService:
    def generate_daily_plan(patient_id: int, date: str) -> dict
    def get_plan_by_date(patient_id: int, date: str) -> dict
    def get_current_plan(patient_id: int) -> dict
    def regenerate_plan(patient_id: int, date: str) -> dict
```

**AI生成逻辑**:
- 使用智谱AI GLM-4分析病人健康信息
- 生成早餐、午餐、晚餐三个时段的水果建议
- 每种水果包含：名称、数量、食用时间、营养价值、注意事项

### 2. ReminderService (提醒服务)

**职责**: 管理提醒设置

**方法**:
```python
class ReminderService:
    def get_reminders(patient_id: int) -> list
    def update_reminder(patient_id: int, meal_time: str, time: str, enabled: bool) -> dict
    def get_reminder_content(patient_id: int, meal_time: str) -> dict
```

**提醒时段**:
- breakfast (早餐): 默认 08:00
- lunch (午餐): 默认 12:00
- dinner (晚餐): 默认 18:00

### 3. IntakeRecordService (摄入记录服务)

**职责**: 记录和管理实际摄入

**方法**:
```python
class IntakeRecordService:
    def mark_as_consumed(patient_id: int, plan_item_id: int) -> dict
    def unmark_consumed(patient_id: int, record_id: int) -> dict
    def add_manual_intake(patient_id: int, fruit_name: str, amount: str) -> dict
    def get_daily_records(patient_id: int, date: str) -> list
```

### 4. StatisticsService (统计服务)

**职责**: 生成统计报告

**方法**:
```python
class StatisticsService:
    def get_weekly_completion_rate(patient_id: int) -> float
    def get_top_fruits(patient_id: int, days: int) -> list
    def get_nutrition_summary(patient_id: int, days: int) -> dict
    def get_history(patient_id: int, days: int) -> list
```

## 数据模型

### diet_plans (饮食计划表)

```sql
CREATE TABLE diet_plans (
    id INT PRIMARY KEY AUTO_INCREMENT,
    patient_id INT NOT NULL,
    plan_date DATE NOT NULL,
    meal_time ENUM('breakfast', 'lunch', 'dinner') NOT NULL,
    fruit_name VARCHAR(50) NOT NULL,
    amount VARCHAR(50) NOT NULL,
    recommended_time TIME NOT NULL,
    nutrition_info TEXT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id),
    UNIQUE KEY unique_plan (patient_id, plan_date, meal_time, fruit_name)
);
```

### reminders (提醒设置表)

```sql
CREATE TABLE reminders (
    id INT PRIMARY KEY AUTO_INCREMENT,
    patient_id INT NOT NULL,
    meal_time ENUM('breakfast', 'lunch', 'dinner') NOT NULL,
    reminder_time TIME NOT NULL,
    enabled BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id),
    UNIQUE KEY unique_reminder (patient_id, meal_time)
);
```

### intake_records (摄入记录表)

```sql
CREATE TABLE intake_records (
    id INT PRIMARY KEY AUTO_INCREMENT,
    patient_id INT NOT NULL,
    plan_item_id INT,
    fruit_name VARCHAR(50) NOT NULL,
    amount VARCHAR(50),
    consumed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_manual BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (patient_id) REFERENCES patients(id),
    FOREIGN KEY (plan_item_id) REFERENCES diet_plans(id) ON DELETE SET NULL
);
```

## API端点设计

### 饮食计划相关

```
GET  /api/diet-plan/today
     获取今日饮食计划
     参数: patient_id
     返回: { success, plan: { breakfast: [], lunch: [], dinner: [] } }

POST /api/diet-plan/generate
     生成指定日期的饮食计划
     参数: { patient_id, date }
     返回: { success, plan }

GET  /api/diet-plan/history
     获取历史计划
     参数: patient_id, days (默认7)
     返回: { success, history: [] }
```

### 提醒相关

```
GET  /api/reminders
     获取提醒设置
     参数: patient_id
     返回: { success, reminders: [] }

PUT  /api/reminders/:meal_time
     更新提醒设置
     参数: { patient_id, time, enabled }
     返回: { success, reminder }

GET  /api/reminders/content/:meal_time
     获取提醒内容
     参数: patient_id
     返回: { success, content: { fruits: [], message } }
```

### 摄入记录相关

```
POST /api/intake/mark
     标记为已食用
     参数: { patient_id, plan_item_id }
     返回: { success, record }

DELETE /api/intake/:record_id
      取消已食用标记
      参数: patient_id
      返回: { success }

POST /api/intake/manual
     手动添加摄入记录
     参数: { patient_id, fruit_name, amount }
     返回: { success, record }

GET  /api/intake/daily
     获取每日摄入记录
     参数: patient_id, date
     返回: { success, records: [] }
```

### 统计相关

```
GET  /api/statistics/weekly
     获取本周统计
     参数: patient_id
     返回: { success, completion_rate, top_fruits, nutrition }

GET  /api/statistics/report
     获取统计报告
     参数: patient_id, days (默认7)
     返回: { success, report }
```

## 错误处理

### 错误码定义

- `400` - 请求参数错误
- `404` - 资源不存在（病人、计划等）
- `500` - 服务器内部错误
- `503` - AI服务不可用

### 错误响应格式

```json
{
    "success": false,
    "error": "错误描述",
    "code": "ERROR_CODE"
}
```

## 前端实现细节

### 浏览器通知实现

```javascript
// 1. 请求通知权限
async function requestNotificationPermission() {
    if ('Notification' in window) {
        const permission = await Notification.requestPermission();
        return permission === 'granted';
    }
    return false;
}

// 2. 发送通知
function sendNotification(title, body, icon) {
    if (Notification.permission === 'granted') {
        new Notification(title, {
            body: body,
            icon: icon,
            badge: '/images/badge.png',
            tag: 'diet-reminder',
            requireInteraction: true
        });
    }
}

// 3. 定时检查
function checkReminders() {
    setInterval(async () => {
        const now = new Date();
        const currentTime = `${now.getHours()}:${now.getMinutes()}`;
        
        // 检查是否到达提醒时间
        const reminders = await fetchReminders();
        reminders.forEach(reminder => {
            if (reminder.time === currentTime && reminder.enabled) {
                const content = await fetchReminderContent(reminder.meal_time);
                sendNotification(
                    `${reminder.meal_time_cn}水果提醒`,
                    content.message,
                    '/images/fruit-icon.png'
                );
            }
        });
    }, 60000); // 每分钟检查一次
}
```

### 本地存储策略

```javascript
// 缓存今日计划
localStorage.setItem('today_plan', JSON.stringify(plan));

// 缓存提醒设置
localStorage.setItem('reminders', JSON.stringify(reminders));

// 离线模式支持
function getCachedPlan() {
    const cached = localStorage.getItem('today_plan');
    return cached ? JSON.parse(cached) : null;
}
```

## 测试策略

### 单元测试

- 测试DietPlanService的计划生成逻辑
- 测试ReminderService的时间计算
- 测试IntakeRecordService的记录管理
- 测试StatisticsService的统计计算

### 集成测试

- 测试完整的计划生成流程
- 测试提醒触发流程
- 测试摄入记录和统计生成流程

### 前端测试

- 测试浏览器通知权限请求
- 测试定时检查逻辑
- 测试UI交互和数据展示

## 性能考虑

### 数据库优化

- 为 `patient_id` 和 `plan_date` 创建索引
- 定期清理30天前的历史数据
- 使用数据库连接池

### 缓存策略

- 今日计划缓存到LocalStorage
- 提醒设置缓存到LocalStorage
- API响应使用短期缓存（5分钟）

### AI调用优化

- 批量生成多天计划减少API调用
- 缓存AI生成的计划模板
- 失败时使用备用模板

## 安全考虑

### 数据验证

- 验证patient_id的有效性
- 验证日期格式和范围
- 验证水果名称的安全性

### 权限控制

- 病人只能访问自己的数据
- 验证所有API请求的patient_id

## 部署说明

### 数据库迁移

```bash
# 创建新表
python init_database.py --add-diet-tables

# 初始化默认提醒设置
python init_reminders.py
```

### 前端部署

- 确保浏览器支持Notification API
- 配置HTTPS（通知API需要安全上下文）
- 添加Service Worker支持离线功能（可选）

### 后端部署

- 配置智谱AI API密钥
- 设置定时任务自动生成每日计划
- 配置日志记录

## 未来扩展

1. **移动端推送** - 集成Firebase/极光推送
2. **家属监控** - 家属可远程查看病人饮食情况
3. **智能调整** - 根据历史数据自动优化计划
4. **语音提醒** - 使用TTS播报提醒内容
5. **微信通知** - 通过微信公众号发送提醒
