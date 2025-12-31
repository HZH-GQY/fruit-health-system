# API 文档

## 基础信息
- 基础URL: `http://localhost:5000/api`
- 数据格式: JSON

## 接口列表

### 饮食计划相关接口

详细文档请参考: [饮食计划API文档](../DIET_PLAN_API.md)

- `GET /api/diet-plan/today` - 获取今日饮食计划
- `POST /api/diet-plan/generate` - 生成饮食计划
- `GET /api/diet-plan/history` - 获取历史饮食计划

### 病人管理接口

### 1. 获取所有病人
```
GET /api/patients
```

**响应示例:**
```json
[
  {
    "id": 1,
    "name": "张三",
    "age": 65,
    "conditions": ["糖尿病", "高血压"],
    "allergies": ["芒果"],
    "restrictions": []
  }
]
```

### 2. 获取病人详情
```
GET /api/patient/<patient_id>
```

**响应示例:**
```json
{
  "id": 1,
  "name": "张三",
  "age": 65,
  "conditions": ["糖尿病", "高血压"],
  "allergies": ["芒果"],
  "restrictions": []
}
```

### 3. AI推荐水果
```
POST /api/recommend
Content-Type: application/json

{
  "patient_id": 1
}
```

**响应示例:**
```json
{
  "success": true,
  "recommendations": "推荐内容...",
  "patient_name": "张三"
}
```

### 4. 检测水果
```
POST /api/detect
Content-Type: multipart/form-data

image: <图片文件>
```

**响应示例:**
```json
{
  "success": true,
  "detections": [
    {
      "fruit": "苹果",
      "confidence": 0.92,
      "english_name": "apple"
    }
  ]
}
```

### 5. 检查安全性
```
POST /api/check-safety
Content-Type: application/json

{
  "patient_id": 1,
  "fruit_name": "苹果"
}
```

**响应示例:**
```json
{
  "safe": false,
  "fruit": "苹果",
  "patient_name": "张三",
  "reasons": ["糖尿病患者不宜食用苹果"],
  "alert_level": "danger",
  "message": "⚠️ 警告！张三不能食用苹果！"
}
```
