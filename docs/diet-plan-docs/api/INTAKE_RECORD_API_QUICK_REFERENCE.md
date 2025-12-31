# 摄入记录API快速参考

## API端点总览

| 方法 | 端点 | 说明 |
|------|------|------|
| POST | `/api/intake/mark` | 标记计划中的水果为已食用 |
| DELETE | `/api/intake/:record_id` | 取消已食用标记 |
| POST | `/api/intake/manual` | 手动添加计划外的水果 |
| GET | `/api/intake/daily` | 获取每日摄入记录 |

---

## 快速示例

### 1. 标记为已食用

```bash
curl -X POST http://localhost:5000/api/intake/mark \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": 1,
    "plan_item_id": 123
  }'
```

### 2. 取消已食用标记

```bash
curl -X DELETE "http://localhost:5000/api/intake/456?patient_id=1"
```

### 3. 手动添加摄入记录

```bash
curl -X POST http://localhost:5000/api/intake/manual \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": 1,
    "fruit_name": "西瓜",
    "amount": "200克"
  }'
```

### 4. 获取每日摄入记录

```bash
# 获取今日记录
curl "http://localhost:5000/api/intake/daily?patient_id=1"

# 获取指定日期记录
curl "http://localhost:5000/api/intake/daily?patient_id=1&date=2024-01-15"
```

---

## JavaScript示例

### 标记为已食用

```javascript
async function markAsConsumed(patientId, planItemId) {
  const response = await fetch('/api/intake/mark', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      patient_id: patientId,
      plan_item_id: planItemId
    })
  });
  return response.json();
}

// 使用
const result = await markAsConsumed(1, 123);
if (result.success) {
  console.log('标记成功:', result.record);
}
```

### 取消已食用标记

```javascript
async function unmarkConsumed(patientId, recordId) {
  const response = await fetch(
    `/api/intake/${recordId}?patient_id=${patientId}`,
    { method: 'DELETE' }
  );
  return response.json();
}

// 使用
const result = await unmarkConsumed(1, 456);
if (result.success) {
  console.log('取消成功:', result.message);
}
```

### 手动添加摄入记录

```javascript
async function addManualIntake(patientId, fruitName, amount) {
  const response = await fetch('/api/intake/manual', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      patient_id: patientId,
      fruit_name: fruitName,
      amount: amount
    })
  });
  return response.json();
}

// 使用
const result = await addManualIntake(1, '西瓜', '200克');
if (result.success) {
  console.log('添加成功:', result.record);
  console.log('安全检查:', result.safety_check);
} else if (result.is_safety_warning) {
  alert('安全警告: ' + result.error);
}
```

### 获取每日摄入记录

```javascript
async function getDailyRecords(patientId, date = null) {
  let url = `/api/intake/daily?patient_id=${patientId}`;
  if (date) {
    url += `&date=${date}`;
  }
  const response = await fetch(url);
  return response.json();
}

// 使用
const result = await getDailyRecords(1);
if (result.success) {
  console.log(`共 ${result.total_count} 条记录`);
  result.records.forEach(record => {
    console.log(`${record.fruit_name} - ${record.amount}`);
  });
}
```

---

## 响应状态码

| 状态码 | 说明 |
|--------|------|
| 200 | 请求成功 |
| 201 | 资源创建成功 |
| 400 | 请求参数错误 |
| 403 | 安全检查失败（手动添加时） |
| 404 | 资源不存在 |
| 409 | 资源冲突（已标记过） |
| 500 | 服务器错误 |

---

## 常见错误

### 缺少必需参数

```json
{
  "success": false,
  "error": "缺少必需参数: patient_id"
}
```

### 参数类型错误

```json
{
  "success": false,
  "error": "patient_id必须是整数"
}
```

### 病人不存在

```json
{
  "success": false,
  "error": "病人ID 1 不存在"
}
```

### 已标记过

```json
{
  "success": false,
  "error": "该水果已标记为已食用"
}
```

### 安全警告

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

---

## 完整工作流程

```javascript
// 1. 获取今日饮食计划
const plan = await fetch('/api/diet-plan/today?patient_id=1')
  .then(r => r.json());

// 2. 显示计划给用户
displayPlan(plan.plan);

// 3. 用户点击"已食用"按钮
async function onMarkConsumed(planItemId) {
  const result = await fetch('/api/intake/mark', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      patient_id: 1,
      plan_item_id: planItemId
    })
  }).then(r => r.json());
  
  if (result.success) {
    // 更新UI，显示为已食用
    updateUIAsConsumed(planItemId);
    showSuccess('标记成功');
  } else {
    showError(result.error);
  }
}

// 4. 用户手动添加计划外的水果
async function onAddManualFruit(fruitName, amount) {
  const result = await fetch('/api/intake/manual', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      patient_id: 1,
      fruit_name: fruitName,
      amount: amount
    })
  }).then(r => r.json());
  
  if (result.success) {
    showSuccess('添加成功');
    // 刷新摄入记录列表
    refreshIntakeRecords();
  } else if (result.is_safety_warning) {
    showWarning(result.error);
  } else {
    showError(result.error);
  }
}

// 5. 查看今日摄入记录
async function refreshIntakeRecords() {
  const result = await fetch('/api/intake/daily?patient_id=1')
    .then(r => r.json());
  
  if (result.success) {
    displayRecords(result.records);
  }
}

// 6. 取消误标记
async function onUnmark(recordId) {
  const result = await fetch(`/api/intake/${recordId}?patient_id=1`, {
    method: 'DELETE'
  }).then(r => r.json());
  
  if (result.success) {
    showSuccess('取消成功');
    refreshIntakeRecords();
  } else {
    showError(result.error);
  }
}
```

---

## 测试命令

```bash
# 运行单元测试
python test_intake_api_unit.py

# 运行集成测试（需要服务器运行）
python test_intake_api.py
```

---

## 相关文档

- [完整API文档](INTAKE_RECORD_API.md)
- [饮食计划API](DIET_PLAN_API_QUICK_REFERENCE.md)
- [提醒API](REMINDER_API_QUICK_REFERENCE.md)
