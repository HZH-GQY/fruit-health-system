# 饮食计划API快速参考

## 快速开始

### 1. 获取今日计划
```bash
curl "http://localhost:5000/api/diet-plan/today?patient_id=1"
```

### 2. 生成新计划
```bash
curl -X POST http://localhost:5000/api/diet-plan/generate \
  -H "Content-Type: application/json" \
  -d '{"patient_id": 1}'
```

### 3. 获取历史记录
```bash
curl "http://localhost:5000/api/diet-plan/history?patient_id=1&days=7"
```

## JavaScript示例

```javascript
// 获取今日计划
const response = await fetch('/api/diet-plan/today?patient_id=1');
const data = await response.json();

// 生成计划
const response = await fetch('/api/diet-plan/generate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ patient_id: 1 })
});

// 获取历史
const response = await fetch('/api/diet-plan/history?patient_id=1&days=7');
```

## 响应格式

### 成功响应
```json
{
    "success": true,
    "plan": {
        "breakfast": [...],
        "lunch": [...],
        "dinner": [...]
    }
}
```

### 错误响应
```json
{
    "success": false,
    "error": "错误描述"
}
```

## HTTP状态码

- `200` - 成功
- `400` - 请求参数错误
- `404` - 资源不存在
- `409` - 冲突（计划已存在）
- `500` - 服务器错误

## 常见问题

### Q: 如何重新生成已存在的计划？
A: 在请求中添加 `"regenerate": true`

### Q: 历史记录为什么是空的？
A: 只返回有计划的日期，如果某天没有生成计划则不会出现

### Q: 日期格式是什么？
A: 必须使用 `YYYY-MM-DD` 格式，如 `2024-01-15`

## 完整文档

详细文档请参考: [DIET_PLAN_API.md](DIET_PLAN_API.md)
