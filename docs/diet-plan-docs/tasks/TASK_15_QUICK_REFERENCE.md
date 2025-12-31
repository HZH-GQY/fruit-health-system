# Task 15: 饮食计划前端逻辑 - 快速参考

## 核心函数速查

### 1. loadTodayPlan()
**用途**: 加载今日饮食计划

**调用时机**:
- 病人切换时（自动）
- 生成计划后（自动）
- 标记已食用后（自动）

**示例**:
```javascript
await loadTodayPlan();
```

---

### 2. generatePlan()
**用途**: 生成新的饮食计划

**调用时机**:
- 用户点击"生成今日计划"按钮
- 用户点击"重新生成"按钮

**示例**:
```javascript
await generatePlan();
```

---

### 3. markAsConsumed(planItemId)
**用途**: 标记水果为已食用

**参数**:
- `planItemId`: 计划项ID

**示例**:
```javascript
await markAsConsumed(123);
```

---

### 4. toggleConsumed(planItemId, isCurrentlyConsumed)
**用途**: 切换已食用状态

**参数**:
- `planItemId`: 计划项ID
- `isCurrentlyConsumed`: 当前是否已标记（boolean）

**示例**:
```javascript
// 标记为已食用
await toggleConsumed(123, false);

// 取消标记
await toggleConsumed(123, true);
```

---

### 5. addManualIntake()
**用途**: 手动添加摄入记录

**调用时机**:
- 用户食用了计划外的水果

**示例**:
```javascript
await addManualIntake();
// 会弹出输入框让用户输入水果名称和数量
```

---

## HTML 元素 ID 参考

### 按钮
- `generatePlanBtn` - 生成今日计划按钮
- `refreshPlanBtn` - 重新生成按钮

### 容器
- `todayPlan` - 今日计划容器
- `breakfastSection` - 早餐区域
- `lunchSection` - 午餐区域
- `dinnerSection` - 晚餐区域

### 水果列表
- `breakfastFruits` - 早餐水果列表
- `lunchFruits` - 午餐水果列表
- `dinnerFruits` - 晚餐水果列表

### 状态显示
- `breakfastStatus` - 早餐完成状态
- `lunchStatus` - 午餐完成状态
- `dinnerStatus` - 晚餐完成状态

---

## API 端点参考

### 获取今日计划
```
GET /api/diet-plan/today?patient_id={id}
```

### 生成新计划
```
POST /api/diet-plan/generate
Body: { patient_id, date }
```

### 标记已食用
```
POST /api/intake/mark
Body: { patient_id, plan_item_id }
```

### 取消标记
```
DELETE /api/intake/{record_id}?patient_id={id}
```

### 手动添加摄入
```
POST /api/intake/manual
Body: { patient_id, fruit_name, amount }
```

### 获取每日摄入记录
```
GET /api/intake/daily?patient_id={id}&date={date}
```

---

## 数据结构参考

### 计划对象 (Plan)
```javascript
{
  breakfast: [
    {
      id: 1,
      fruit_name: "苹果",
      amount: "1个",
      recommended_time: "08:00",
      nutrition_info: "富含维生素C",
      notes: "饭后食用",
      consumed: false
    }
  ],
  lunch: [...],
  dinner: [...]
}
```

### 摄入记录 (Intake Record)
```javascript
{
  id: 1,
  patient_id: 1,
  plan_item_id: 1,
  fruit_name: "苹果",
  amount: "1个",
  consumed_at: "2024-01-15 08:30:00",
  is_manual: false
}
```

---

## 常见使用场景

### 场景1: 用户首次使用
```javascript
// 1. 用户选择病人
// 2. 自动调用 loadTodayPlan()
// 3. 如果没有计划，显示空状态
// 4. 用户点击"生成今日计划"
// 5. 调用 generatePlan()
// 6. 自动重新加载并显示计划
```

### 场景2: 标记已食用
```javascript
// 1. 用户点击水果卡片上的"标记已食用"按钮
// 2. 调用 toggleConsumed(itemId, false)
// 3. 发送API请求标记
// 4. 自动重新加载计划
// 5. UI更新，卡片变绿，显示✓标记
```

### 场景3: 手动添加摄入
```javascript
// 1. 用户食用了计划外的水果
// 2. 调用 addManualIntake()
// 3. 弹出输入框
// 4. 用户输入水果名称和数量
// 5. 发送API请求
// 6. 显示成功消息
// 7. 如果水果不安全，显示警告
```

---

## 调试技巧

### 查看当前病人
```javascript
console.log('当前病人:', currentPatient);
```

### 查看计划数据
```javascript
// 在浏览器控制台
fetch('http://localhost:5000/api/diet-plan/today?patient_id=1')
  .then(r => r.json())
  .then(d => console.log(d));
```

### 测试生成计划
```javascript
// 在浏览器控制台
generatePlan();
```

### 查看所有摄入记录
```javascript
// 在浏览器控制台
fetch('http://localhost:5000/api/intake/daily?patient_id=1&date=2024-01-15')
  .then(r => r.json())
  .then(d => console.log(d));
```

---

## 错误处理

### 常见错误及解决方案

#### 错误: "请先选择病人"
**原因**: currentPatient 为 null
**解决**: 确保在下拉框中选择了病人

#### 错误: "获取今日计划失败"
**原因**: API请求失败或后端错误
**解决**: 
1. 检查后端服务器是否运行
2. 检查浏览器控制台的网络请求
3. 检查后端日志

#### 错误: "生成计划失败"
**原因**: AI服务不可用或病人信息不完整
**解决**:
1. 检查智谱AI API密钥配置
2. 确保病人有完整的健康信息
3. 查看后端错误日志

#### 错误: "标记失败"
**原因**: 计划项不存在或已被删除
**解决**:
1. 重新加载计划
2. 检查计划项ID是否正确

---

## 性能优化建议

### 1. 避免频繁重新加载
```javascript
// 不好的做法
await markAsConsumed(1);
await loadTodayPlan();
await markAsConsumed(2);
await loadTodayPlan();

// 好的做法
await markAsConsumed(1);
await markAsConsumed(2);
await loadTodayPlan(); // 只加载一次
```

### 2. 使用本地缓存（未来优化）
```javascript
// 缓存今日计划
localStorage.setItem('today_plan', JSON.stringify(plan));

// 读取缓存
const cached = localStorage.getItem('today_plan');
```

### 3. 批量操作（未来优化）
```javascript
// 批量标记多个水果
await markMultipleAsConsumed([1, 2, 3]);
```

---

## 扩展功能建议

### 1. 添加动画效果
```javascript
// 标记时添加动画
element.classList.add('marking');
await markAsConsumed(id);
element.classList.add('marked');
```

### 2. 添加拖拽排序
```javascript
// 允许用户调整水果顺序
// 使用 HTML5 Drag and Drop API
```

### 3. 添加分享功能
```javascript
// 分享今日计划
async function sharePlan() {
  const plan = await loadTodayPlan();
  // 生成分享链接或图片
}
```

---

## 相关文档

- [需求文档](./requirements.md)
- [设计文档](./design.md)
- [任务列表](./tasks.md)
- [完整总结](./TASK_15_DIET_PLAN_FRONTEND_SUMMARY.md)
- [测试文件](../test_diet_plan_frontend.html)
