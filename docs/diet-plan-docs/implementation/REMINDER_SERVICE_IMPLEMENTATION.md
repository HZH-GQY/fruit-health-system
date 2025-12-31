# ReminderService 实现文档

## 概述

ReminderService 是每日饮食计划与提醒功能的核心服务之一，负责管理患者的饮食提醒设置。

## 实现时间

2024年12月18日

## 文件位置

- 服务文件: `backend/services/reminder_service.py`
- 测试文件: `test_reminder_service.py`
- 综合测试: `test_reminder_comprehensive.py`

## 功能实现

### 1. get_reminders(patient_id)

获取患者的提醒设置。

**功能**:
- 查询患者的所有提醒设置（早餐、午餐、晚餐）
- 如果患者没有提醒设置，自动初始化默认设置
- 返回格式化的提醒数据

**验证需求**: 2.1

**测试结果**: ✅ 通过

### 2. update_reminder(patient_id, meal_time, reminder_time, enabled)

更新提醒设置。

**功能**:
- 更新指定餐次的提醒时间
- 启用或禁用提醒
- 支持同时更新时间和状态
- 如果提醒不存在，自动创建

**参数验证**:
- 验证患者ID是否存在
- 验证餐次是否有效（breakfast/lunch/dinner）
- 验证时间格式（HH:MM 或 HH:MM:SS）

**验证需求**: 2.2, 2.3

**测试结果**: ✅ 通过

### 3. get_reminder_content(patient_id, meal_time)

获取指定餐次的提醒内容。

**功能**:
- 查询今日该餐次的饮食计划
- 构建包含水果名称和数量的提醒消息
- 如果没有计划，返回提示消息

**返回内容**:
- 餐次信息（中英文）
- 患者姓名
- 提醒消息
- 水果列表（名称、数量、营养信息、注意事项）
- 是否有计划标志

**验证需求**: 2.5

**测试结果**: ✅ 通过

### 4. _initialize_default_reminders(patient_id)

初始化默认提醒设置（私有方法）。

**功能**:
- 为新患者创建默认提醒设置
- 默认时间：
  - 早餐: 08:00
  - 午餐: 12:00
  - 晚餐: 18:00
- 默认状态：全部启用

**测试结果**: ✅ 通过

## 数据库交互

### 使用的表

- `reminders`: 提醒设置表
- `diet_plans`: 饮食计划表（用于获取提醒内容）
- `patients`: 患者表（用于验证和获取患者信息）

### SQL 操作

1. **查询提醒设置**
```sql
SELECT id, meal_time, reminder_time, enabled, created_at, updated_at
FROM reminders
WHERE patient_id = %s
ORDER BY FIELD(meal_time, 'breakfast', 'lunch', 'dinner')
```

2. **更新提醒设置**
```sql
UPDATE reminders
SET reminder_time = %s, enabled = %s, updated_at = CURRENT_TIMESTAMP
WHERE patient_id = %s AND meal_time = %s
```

3. **插入新提醒**
```sql
INSERT INTO reminders (patient_id, meal_time, reminder_time, enabled)
VALUES (%s, %s, %s, %s)
```

4. **查询提醒内容**
```sql
SELECT fruit_name, amount, recommended_time, nutrition_info, notes
FROM diet_plans
WHERE patient_id = %s AND plan_date = %s AND meal_time = %s
ORDER BY id
```

## 错误处理

### 验证检查

1. **患者验证**: 检查患者ID是否存在
2. **餐次验证**: 只接受 breakfast/lunch/dinner
3. **时间格式验证**: 支持 HH:MM 或 HH:MM:SS 格式
4. **时间有效性验证**: 检查时间是否在有效范围内（00:00-23:59）

### 错误响应格式

```json
{
    "success": false,
    "error": "错误描述"
}
```

## 测试覆盖

### 功能测试

✅ 获取提醒设置
✅ 更新提醒时间
✅ 启用/禁用提醒
✅ 获取提醒内容
✅ 默认提醒初始化

### 错误处理测试

✅ 不存在的患者
✅ 无效的餐次
✅ 无效的时间格式
✅ 无效的时间值

### 需求验证测试

✅ 需求 2.1: 显示三个默认提醒时间
✅ 需求 2.2: 保存修改的提醒时间
✅ 需求 2.3: 更新提醒启用/禁用状态
✅ 需求 2.5: 提醒内容包含水果名称和数量

## 使用示例

### 1. 获取提醒设置

```python
from backend.services.reminder_service import ReminderService

service = ReminderService()
result = service.get_reminders(patient_id=1)

if result['success']:
    for reminder in result['reminders']:
        print(f"{reminder['meal_time_cn']}: {reminder['reminder_time']}")
```

### 2. 更新提醒时间

```python
# 更新早餐提醒时间
result = service.update_reminder(
    patient_id=1,
    meal_time='breakfast',
    reminder_time='07:30'
)
```

### 3. 禁用提醒

```python
# 禁用午餐提醒
result = service.update_reminder(
    patient_id=1,
    meal_time='lunch',
    enabled=False
)
```

### 4. 获取提醒内容

```python
# 获取早餐提醒内容
result = service.get_reminder_content(
    patient_id=1,
    meal_time='breakfast'
)

if result['success']:
    content = result['content']
    print(content['message'])
    for fruit in content['fruits']:
        print(f"- {fruit['fruit_name']}: {fruit['amount']}")
```

## 与其他服务的集成

### DietPlanService

- `get_reminder_content()` 方法依赖 `diet_plans` 表中的数据
- 需要先生成饮食计划，提醒内容才会包含水果信息

### PatientDatabase

- 所有方法都使用 `PatientDatabase` 验证患者是否存在
- 获取患者姓名用于个性化提醒消息

## 下一步

1. ✅ 实现 ReminderService（已完成）
2. ⏭️ 实现 IntakeRecordService（任务4）
3. ⏭️ 实现 StatisticsService（任务5）
4. ⏭️ 实现 API 端点（任务6-9）
5. ⏭️ 实现前端页面（任务10-14）

## 注意事项

1. **时间格式**: MySQL TIME 类型可能返回 `8:00:00` 而不是 `08:00:00`，这是正常的
2. **自动初始化**: 首次获取提醒时会自动创建默认设置
3. **依赖关系**: 提醒内容依赖于饮食计划，需要先生成计划
4. **并发安全**: 当前实现不处理并发更新，如需要可添加事务锁

## 测试命令

```bash
# 运行基础功能测试
python test_reminder_service.py

# 运行需求验证测试
python test_reminder_comprehensive.py
```

## 总结

ReminderService 已成功实现并通过所有测试。该服务提供了完整的提醒管理功能，包括：

- ✅ 获取和显示提醒设置
- ✅ 更新提醒时间和状态
- ✅ 获取个性化提醒内容
- ✅ 自动初始化默认设置
- ✅ 完善的错误处理和验证

所有需求（2.1, 2.2, 2.3, 2.5）均已实现并验证通过。
