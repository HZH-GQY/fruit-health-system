# 提醒API快速参考

## API端点总览

| 方法 | 端点 | 描述 |
|------|------|------|
| GET | /api/reminders | 获取提醒设置 |
| PUT | /api/reminders/:meal_time | 更新提醒设置 |
| GET | /api/reminders/content/:meal_time | 获取提醒内容 |

## 1. 获取提醒设置

```
GET /api/reminders?patient_id=1
```

**响应:**
```json
{
  "success": true,
  "patient_name": "张三",
  "reminders": [
    {
      "id": 6,
      "meal_time": "breakfast",
      "meal_time_cn": "早餐",
      "reminder_time": "8:00:00",
      "enabled": true
    }
  ]
}
```

## 2. 更新提醒设置

```
PUT /api/reminders/breakfast
Content-Type: application/json

{
  "patient_id": 1,
  "time": "07:30",
  "enabled": true
}
```

**响应:**
```json
{
  "success": true,
  "patient_name": "张三",
  "reminder": {
    "id": 6,
    "meal_time": "breakfast",
    "meal_time_cn": "早餐",
    "reminder_time": "7:30:00",
    "enabled": true
  }
}
```

## 3. 获取提醒内容

```
GET /api/reminders/content/breakfast?patient_id=1
```

**响应:**
```json
{
  "success": true,
  "content": {
    "meal_time": "breakfast",
    "meal_time_cn": "早餐",
    "patient_name": "张三",
    "message": "您好，张三！现在是早餐时间，建议食用：苹果(1个)、蓝莓(半杯)。",
    "has_plan": true,
    "fruits": [
      {
        "fruit_name": "苹果",
        "amount": "1个",
        "recommended_time": "8:00:00",
        "nutrition_info": "低糖分，富含膳食纤维",
        "notes": "避免空腹食用"
      }
    ]
  }
}
```

## 参数说明

### meal_time 值
- `breakfast` - 早餐
- `lunch` - 午餐
- `dinner` - 晚餐

### 时间格式
- `HH:MM` (例如: "07:30")
- `HH:MM:SS` (例如: "07:30:00")

## 错误码

| 状态码 | 说明 |
|--------|------|
| 400 | 参数错误 |
| 404 | 病人不存在 |
| 500 | 服务器错误 |

## 使用示例

### JavaScript (Fetch API)
```javascript
// 获取提醒设置
const reminders = await fetch('/api/reminders?patient_id=1')
  .then(res => res.json());

// 更新提醒
const result = await fetch('/api/reminders/breakfast', {
  method: 'PUT',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    patient_id: 1,
    time: '07:30',
    enabled: true
  })
}).then(res => res.json());

// 获取提醒内容
const content = await fetch('/api/reminders/content/breakfast?patient_id=1')
  .then(res => res.json());
```

### Python (requests)
```python
import requests

# 获取提醒设置
response = requests.get('http://localhost:5000/api/reminders', 
                       params={'patient_id': 1})
reminders = response.json()

# 更新提醒
response = requests.put('http://localhost:5000/api/reminders/breakfast',
                       json={'patient_id': 1, 'time': '07:30', 'enabled': True})
result = response.json()

# 获取提醒内容
response = requests.get('http://localhost:5000/api/reminders/content/breakfast',
                       params={'patient_id': 1})
content = response.json()
```

## 测试

运行测试脚本:
```bash
python test_reminder_api.py
```

确保Flask服务器正在运行:
```bash
python run.py
```
