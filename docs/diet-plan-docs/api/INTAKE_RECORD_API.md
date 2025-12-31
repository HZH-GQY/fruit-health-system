# 摄入记录API文档

## 概述

摄入记录API提供了管理病人实际水果摄入情况的功能，包括标记计划中的水果为已食用、取消标记、手动添加计划外的水果摄入记录，以及查询每日摄入记录。

## API端点

### 1. 标记为已食用

标记饮食计划中的水果为已食用。

**端点**: `POST /api/intake/mark`

**请求参数**:
```json
{
  "patient_id": 1,           // 必需，患者ID（整数）
  "plan_item_id": 123        // 必需，饮食计划项ID（整数）
}
```

**成功响应** (201 Created):
```json
{
  "success": true,
  "record": {
    "id": 456,
    "patient_id": 1,
    "plan_item_id": 123,
    "fruit_name": "苹果",
    "amount": "1个",
    "consumed_at": "2024-01-15 10:30:00",
    "is_manual": false,
    "plan_date": "2024-01-15",
    "meal_time": "breakfast"
  },
  "patient_name": "张三"
}
```

**错误响应**:
- `400 Bad Request`: 参数错误或验证失败
  ```json
  {
    "success": false,
    "error": "缺少必需参数: patient_id"
  }
  ```
- `404 Not Found`: 病人或计划项不存在
  ```json
  {
    "success": false,
    "error": "病人ID 1 不存在"
  }
  ```
- `409 Conflict`: 该水果已标记为已食用
  ```json
  {
    "success": false,
    "error": "该水果已标记为已食用"
  }
  ```

**使用示例**:
```javascript
// 标记早餐的苹果为已食用
fetch('/api/intake/mark', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    patient_id: 1,
    plan_item_id: 123
  })
})
.then(response => response.json())
.then(data => {
  if (data.success) {
    console.log('标记成功:', data.record);
  }
});
```

---

### 2. 取消已食用标记

删除摄入记录，取消已食用标记。

**端点**: `DELETE /api/intake/:record_id`

**URL参数**:
- `record_id`: 摄入记录ID（整数）

**查询参数**:
- `patient_id`: 必需，患者ID（整数）

**成功响应** (200 OK):
```json
{
  "success": true,
  "message": "已取消 苹果 的已食用标记",
  "patient_name": "张三"
}
```

**错误响应**:
- `400 Bad Request`: 参数错误或记录不属于该患者
  ```json
  {
    "success": false,
    "error": "缺少必需参数: patient_id"
  }
  ```
- `404 Not Found`: 病人或记录不存在
  ```json
  {
    "success": false,
    "error": "摄入记录ID 456 不存在"
  }
  ```

**使用示例**:
```javascript
// 取消记录ID为456的已食用标记
fetch('/api/intake/456?patient_id=1', {
  method: 'DELETE'
})
.then(response => response.json())
.then(data => {
  if (data.success) {
    console.log('取消成功:', data.message);
  }
});
```

---

### 3. 手动添加摄入记录

手动添加计划外的水果摄入记录，系统会自动进行安全检查。

**端点**: `POST /api/intake/manual`

**请求参数**:
```json
{
  "patient_id": 1,           // 必需，患者ID（整数）
  "fruit_name": "西瓜",      // 必需，水果名称（非空字符串）
  "amount": "200克"          // 可选，食用量（字符串）
}
```

**成功响应** (201 Created):
```json
{
  "success": true,
  "record": {
    "id": 789,
    "patient_id": 1,
    "plan_item_id": null,
    "fruit_name": "西瓜",
    "amount": "200克",
    "consumed_at": "2024-01-15 14:30:00",
    "is_manual": true
  },
  "patient_name": "张三",
  "safety_check": {
    "is_safe": true,
    "warning": null,
    "recommendation": "该水果对您是安全的"
  }
}
```

**错误响应**:
- `400 Bad Request`: 参数错误
  ```json
  {
    "success": false,
    "error": "fruit_name必须是非空字符串"
  }
  ```
- `403 Forbidden`: 安全警告（水果不安全）
  ```json
  {
    "success": false,
    "error": "安全警告: 该水果可能引起过敏反应",
    "is_safety_warning": true,
    "warning_details": {
      "is_safe": false,
      "warning": "该水果可能引起过敏反应",
      "recommendation": "建议避免食用"
    }
  }
  ```
- `404 Not Found`: 病人不存在

**使用示例**:
```javascript
// 手动添加西瓜摄入记录
fetch('/api/intake/manual', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    patient_id: 1,
    fruit_name: '西瓜',
    amount: '200克'
  })
})
.then(response => response.json())
.then(data => {
  if (data.success) {
    console.log('添加成功:', data.record);
    console.log('安全检查:', data.safety_check);
  } else if (data.is_safety_warning) {
    console.warn('安全警告:', data.error);
  }
});
```

---

### 4. 获取每日摄入记录

获取指定日期的所有摄入记录。

**端点**: `GET /api/intake/daily`

**查询参数**:
- `patient_id`: 必需，患者ID（整数）
- `date`: 可选，日期（格式：YYYY-MM-DD），默认为今天

**成功响应** (200 OK):
```json
{
  "success": true,
  "records": [
    {
      "id": 456,
      "patient_id": 1,
      "plan_item_id": 123,
      "fruit_name": "苹果",
      "amount": "1个",
      "consumed_at": "2024-01-15 08:30:00",
      "is_manual": false,
      "meal_time": "breakfast",
      "plan_date": "2024-01-15"
    },
    {
      "id": 789,
      "patient_id": 1,
      "plan_item_id": null,
      "fruit_name": "西瓜",
      "amount": "200克",
      "consumed_at": "2024-01-15 14:30:00",
      "is_manual": true,
      "meal_time": null,
      "plan_date": null
    }
  ],
  "record_date": "2024-01-15",
  "patient_name": "张三",
  "total_count": 2
}
```

**错误响应**:
- `400 Bad Request`: 参数错误
  ```json
  {
    "success": false,
    "error": "日期格式错误，应为 YYYY-MM-DD"
  }
  ```
- `404 Not Found`: 病人不存在

**使用示例**:
```javascript
// 获取今日摄入记录
fetch('/api/intake/daily?patient_id=1')
  .then(response => response.json())
  .then(data => {
    if (data.success) {
      console.log(`共 ${data.total_count} 条记录`);
      data.records.forEach(record => {
        console.log(`${record.fruit_name} - ${record.amount}`);
      });
    }
  });

// 获取指定日期的摄入记录
fetch('/api/intake/daily?patient_id=1&date=2024-01-10')
  .then(response => response.json())
  .then(data => {
    if (data.success) {
      console.log(`${data.record_date} 的记录:`, data.records);
    }
  });
```

---

## 数据模型

### IntakeRecord（摄入记录）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | integer | 记录ID |
| patient_id | integer | 患者ID |
| plan_item_id | integer/null | 关联的饮食计划项ID（手动添加时为null） |
| fruit_name | string | 水果名称 |
| amount | string | 食用量 |
| consumed_at | datetime | 食用时间 |
| is_manual | boolean | 是否手动添加 |
| meal_time | string/null | 餐次（breakfast/lunch/dinner，手动添加时为null） |
| plan_date | date/null | 计划日期（手动添加时为null） |

---

## 业务逻辑

### 标记为已食用

1. 验证患者和计划项是否存在
2. 验证计划项是否属于该患者
3. 检查是否已经标记过
4. 创建摄入记录
5. 返回记录详情

### 取消已食用标记

1. 验证患者和记录是否存在
2. 验证记录是否属于该患者
3. 删除摄入记录
4. 返回操作结果

### 手动添加摄入记录

1. 验证患者是否存在
2. 验证水果名称不为空
3. **安全检查**：使用AI检查水果对患者是否安全
   - 检查过敏史
   - 检查疾病冲突
   - 检查饮食限制
4. 如果安全，创建摄入记录
5. 返回记录详情和安全检查结果

### 获取每日摄入记录

1. 验证患者是否存在
2. 验证日期格式（如果提供）
3. 查询指定日期的所有摄入记录
4. 返回记录列表和统计信息

---

## 安全检查

手动添加摄入记录时，系统会自动进行安全检查：

1. **过敏检查**：检查水果是否在患者的过敏史中
2. **疾病冲突检查**：检查水果是否与患者的疾病相冲突
3. **饮食限制检查**：检查水果是否违反患者的饮食限制

如果检查发现风险，API会返回403状态码和详细的警告信息。

---

## 错误处理

所有API端点都遵循统一的错误处理规范：

### 错误响应格式

```json
{
  "success": false,
  "error": "错误描述信息"
}
```

### HTTP状态码

- `200 OK`: 请求成功
- `201 Created`: 资源创建成功
- `400 Bad Request`: 请求参数错误
- `403 Forbidden`: 安全检查失败
- `404 Not Found`: 资源不存在
- `409 Conflict`: 资源冲突
- `500 Internal Server Error`: 服务器内部错误

---

## 使用场景

### 场景1：病人按计划食用水果

```javascript
// 1. 获取今日计划
const plan = await fetch('/api/diet-plan/today?patient_id=1')
  .then(r => r.json());

// 2. 病人吃了早餐的苹果，标记为已食用
const breakfastApple = plan.plan.breakfast.find(f => f.fruit_name === '苹果');
await fetch('/api/intake/mark', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    patient_id: 1,
    plan_item_id: breakfastApple.id
  })
});

// 3. 查看今日摄入记录
const records = await fetch('/api/intake/daily?patient_id=1')
  .then(r => r.json());
console.log('今日已食用:', records.records);
```

### 场景2：病人食用计划外的水果

```javascript
// 病人吃了计划外的西瓜
const result = await fetch('/api/intake/manual', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    patient_id: 1,
    fruit_name: '西瓜',
    amount: '200克'
  })
}).then(r => r.json());

if (result.success) {
  console.log('添加成功');
  console.log('安全检查:', result.safety_check);
} else if (result.is_safety_warning) {
  alert('警告: ' + result.error);
}
```

### 场景3：病人误标记，需要取消

```javascript
// 1. 获取今日摄入记录
const records = await fetch('/api/intake/daily?patient_id=1')
  .then(r => r.json());

// 2. 找到误标记的记录
const wrongRecord = records.records.find(r => r.fruit_name === '苹果');

// 3. 取消标记
await fetch(`/api/intake/${wrongRecord.id}?patient_id=1`, {
  method: 'DELETE'
});
```

---

## 注意事项

1. **安全检查**：手动添加摄入记录时会进行AI安全检查，可能需要几秒钟
2. **唯一性**：同一个计划项只能标记一次为已食用
3. **权限验证**：所有操作都会验证记录是否属于指定患者
4. **日期格式**：日期参数必须使用 `YYYY-MM-DD` 格式
5. **时区**：所有时间戳使用服务器本地时区

---

## 相关API

- [饮食计划API](DIET_PLAN_API.md) - 生成和管理每日饮食计划
- [提醒API](REMINDER_API_QUICK_REFERENCE.md) - 设置和管理饮食提醒
- [统计API](docs/API.md) - 查看饮食统计报告

---

## 更新日志

### 2024-01-15
- ✅ 实现所有摄入记录API端点
- ✅ 添加安全检查功能
- ✅ 完善错误处理和参数验证
- ✅ 编写完整的API文档
