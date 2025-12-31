# 饮食计划API端点文档

本文档描述了饮食计划功能的三个API端点的使用方法。

## 1. 获取今日饮食计划

**端点**: `GET /api/diet-plan/today`

**描述**: 获取指定病人的今日饮食计划。如果今日计划不存在，会自动生成一个。

**请求参数**:
- `patient_id` (必需): 病人ID，整数类型

**请求示例**:
```
GET /api/diet-plan/today?patient_id=1
```

**成功响应** (200):
```json
{
    "success": true,
    "plan": {
        "breakfast": [
            {
                "id": 1,
                "fruit_name": "苹果",
                "amount": "1个",
                "recommended_time": "08:00:00",
                "nutrition_info": "富含维生素C和膳食纤维",
                "notes": "建议饭后半小时食用"
            }
        ],
        "lunch": [...],
        "dinner": [...]
    },
    "patient_name": "张三",
    "plan_date": "2024-01-15"
}
```

**错误响应**:
- `400`: 缺少patient_id参数或格式错误
- `404`: 病人不存在
- `500`: 服务器错误

---

## 2. 生成饮食计划

**端点**: `POST /api/diet-plan/generate`

**描述**: 为指定病人生成指定日期的饮食计划。可以选择重新生成已存在的计划。

**请求体**:
```json
{
    "patient_id": 1,           // 必需: 病人ID
    "date": "2024-01-20",      // 可选: 计划日期，默认为今天
    "regenerate": false        // 可选: 是否重新生成，默认false
}
```

**请求示例**:
```bash
# 生成今天的计划
curl -X POST http://localhost:5000/api/diet-plan/generate \
  -H "Content-Type: application/json" \
  -d '{"patient_id": 1}'

# 生成指定日期的计划
curl -X POST http://localhost:5000/api/diet-plan/generate \
  -H "Content-Type: application/json" \
  -d '{"patient_id": 1, "date": "2024-01-20"}'

# 重新生成计划
curl -X POST http://localhost:5000/api/diet-plan/generate \
  -H "Content-Type: application/json" \
  -d '{"patient_id": 1, "date": "2024-01-20", "regenerate": true}'
```

**成功响应** (200):
```json
{
    "success": true,
    "plan": {
        "breakfast": [...],
        "lunch": [...],
        "dinner": [...]
    },
    "patient_name": "张三",
    "plan_date": "2024-01-20"
}
```

**错误响应**:
- `400`: 请求体为空、缺少必需参数或参数格式错误
- `404`: 病人不存在
- `409`: 计划已存在（当regenerate=false时）
- `500`: 服务器错误

---

## 3. 获取历史饮食计划

**端点**: `GET /api/diet-plan/history`

**描述**: 获取指定病人的历史饮食计划记录。

**请求参数**:
- `patient_id` (必需): 病人ID，整数类型
- `days` (可选): 查询天数，默认7天，范围1-90

**请求示例**:
```
# 获取最近7天的历史记录
GET /api/diet-plan/history?patient_id=1

# 获取最近3天的历史记录
GET /api/diet-plan/history?patient_id=1&days=3
```

**成功响应** (200):
```json
{
    "success": true,
    "history": [
        {
            "date": "2024-01-15",
            "plan": {
                "breakfast": [...],
                "lunch": [...],
                "dinner": [...]
            }
        },
        {
            "date": "2024-01-14",
            "plan": {
                "breakfast": [...],
                "lunch": [...],
                "dinner": [...]
            }
        }
    ],
    "patient_name": "张三",
    "days": 7
}
```

**注意**: 
- `history` 数组按日期倒序排列（最新的在前）
- 只返回有计划的日期，如果某天没有计划则不会出现在结果中

**错误响应**:
- `400`: 缺少patient_id参数、参数格式错误或days超出范围
- `404`: 病人不存在
- `500`: 服务器错误

---

## 错误响应格式

所有错误响应都遵循以下格式：

```json
{
    "success": false,
    "error": "错误描述信息"
}
```

---

## 使用示例

### JavaScript (前端)

```javascript
// 获取今日计划
async function getTodayPlan(patientId) {
    const response = await fetch(`/api/diet-plan/today?patient_id=${patientId}`);
    const data = await response.json();
    
    if (data.success) {
        console.log('今日计划:', data.plan);
    } else {
        console.error('错误:', data.error);
    }
}

// 生成新计划
async function generatePlan(patientId, date = null) {
    const response = await fetch('/api/diet-plan/generate', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            patient_id: patientId,
            date: date
        })
    });
    
    const data = await response.json();
    
    if (data.success) {
        console.log('计划生成成功:', data.plan);
    } else {
        console.error('错误:', data.error);
    }
}

// 获取历史记录
async function getHistory(patientId, days = 7) {
    const response = await fetch(`/api/diet-plan/history?patient_id=${patientId}&days=${days}`);
    const data = await response.json();
    
    if (data.success) {
        console.log('历史记录:', data.history);
    } else {
        console.error('错误:', data.error);
    }
}
```

### Python (测试)

```python
import requests

BASE_URL = "http://localhost:5000"

# 获取今日计划
response = requests.get(f"{BASE_URL}/api/diet-plan/today?patient_id=1")
print(response.json())

# 生成新计划
response = requests.post(
    f"{BASE_URL}/api/diet-plan/generate",
    json={"patient_id": 1, "date": "2024-01-20"}
)
print(response.json())

# 获取历史记录
response = requests.get(f"{BASE_URL}/api/diet-plan/history?patient_id=1&days=7")
print(response.json())
```

---

## 注意事项

1. **自动生成**: `GET /api/diet-plan/today` 会在没有今日计划时自动生成，这是为了提供更好的用户体验。

2. **日期格式**: 所有日期参数必须使用 `YYYY-MM-DD` 格式（如：2024-01-15）。

3. **重新生成**: 如果需要重新生成已存在的计划，必须在请求中设置 `regenerate: true`。

4. **AI生成**: 计划生成使用智谱AI GLM-4模型，可能需要几秒钟时间。

5. **病人验证**: 所有端点都会验证病人是否存在，确保数据安全。

6. **历史记录**: 历史记录只返回有计划的日期，空白日期不会出现在结果中。

---

## 相关文档

- [饮食计划服务实现](DIET_PLAN_SERVICE_IMPLEMENTATION.md)
- [数据库表结构](diet_tables_schema.sql)
- [完整API文档](docs/API.md)
