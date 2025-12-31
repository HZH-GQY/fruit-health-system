# 统计API快速参考

## API端点

### 1. GET /api/statistics/weekly
获取本周统计数据

**参数：**
- `patient_id` (必需): 病人ID

**成功响应 (200)：**
```json
{
  "success": true,
  "patient_name": "张三",
  "completion_rate": 79.17,
  "week_start": "2025-12-15",
  "week_end": "2025-12-18",
  "total_planned": 24,
  "total_completed": 19,
  "daily_stats": [...],
  "top_fruits": [...],
  "nutrition": {...}
}
```

**错误响应：**
- `400` - 缺少或无效的参数
- `404` - 病人不存在
- `500` - 服务器错误

---

### 2. GET /api/statistics/report
获取统计报告

**参数：**
- `patient_id` (必需): 病人ID
- `days` (可选): 统计天数，默认7，范围1-90

**成功响应 (200)：**
```json
{
  "success": true,
  "patient_name": "张三",
  "start_date": "2025-12-12",
  "end_date": "2025-12-18",
  "days": 7,
  "history": [...],
  "statistics": {...},
  "top_fruits": [...],
  "nutrition": {...}
}
```

**错误响应：**
- `400` - 缺少或无效的参数
- `404` - 病人不存在
- `500` - 服务器错误

---

## 使用示例

### JavaScript (Fetch API)

```javascript
// 获取本周统计
async function getWeeklyStats(patientId) {
  const response = await fetch(
    `/api/statistics/weekly?patient_id=${patientId}`
  );
  const data = await response.json();
  
  if (data.success) {
    console.log('完成率:', data.completion_rate + '%');
    console.log('常吃水果:', data.top_fruits);
  }
}

// 获取统计报告
async function getReport(patientId, days = 7) {
  const response = await fetch(
    `/api/statistics/report?patient_id=${patientId}&days=${days}`
  );
  const data = await response.json();
  
  if (data.success) {
    console.log('历史记录:', data.history);
    console.log('总完成率:', data.statistics.overall_completion_rate + '%');
  }
}
```

### Python (requests)

```python
import requests

# 获取本周统计
def get_weekly_stats(patient_id):
    response = requests.get(
        'http://localhost:5000/api/statistics/weekly',
        params={'patient_id': patient_id}
    )
    data = response.json()
    
    if data['success']:
        print(f"完成率: {data['completion_rate']}%")
        print(f"常吃水果: {data['top_fruits']}")

# 获取统计报告
def get_report(patient_id, days=7):
    response = requests.get(
        'http://localhost:5000/api/statistics/report',
        params={'patient_id': patient_id, 'days': days}
    )
    data = response.json()
    
    if data['success']:
        print(f"历史记录: {len(data['history'])} 天")
        print(f"总完成率: {data['statistics']['overall_completion_rate']}%")
```

### cURL

```bash
# 获取本周统计
curl "http://localhost:5000/api/statistics/weekly?patient_id=1"

# 获取7天报告
curl "http://localhost:5000/api/statistics/report?patient_id=1&days=7"

# 获取30天报告
curl "http://localhost:5000/api/statistics/report?patient_id=1&days=30"
```

---

## 响应数据结构

### weekly 响应

```typescript
interface WeeklyResponse {
  success: boolean;
  patient_name: string;
  completion_rate: number;        // 百分比
  week_start: string;             // YYYY-MM-DD
  week_end: string;               // YYYY-MM-DD
  total_planned: number;
  total_completed: number;
  daily_stats: DailyStat[];
  top_fruits: TopFruit[];
  nutrition: NutritionSummary;
}

interface DailyStat {
  date: string;                   // YYYY-MM-DD
  planned: number;
  completed: number;
  completion_rate: number;        // 百分比
}

interface TopFruit {
  fruit_name: string;
  count: number;
  dates: string[];                // YYYY-MM-DD 数组
}

interface NutritionSummary {
  total_intake: number;
  fruit_variety: number;
  avg_daily_intake: number;
  by_meal_time: {
    [key: string]: {
      meal_time_cn: string;
      count: number;
    }
  };
  manual_intake_count: number;
}
```

### report 响应

```typescript
interface ReportResponse {
  success: boolean;
  patient_name: string;
  start_date: string;             // YYYY-MM-DD
  end_date: string;               // YYYY-MM-DD
  days: number;
  history: HistoryDay[];
  statistics: OverallStats;
  top_fruits: TopFruit[];
  nutrition: NutritionSummary;
}

interface HistoryDay {
  date: string;                   // YYYY-MM-DD
  breakfast: PlanItem[];
  lunch: PlanItem[];
  dinner: PlanItem[];
  total_planned: number;
  total_completed: number;
  completion_rate: number;        // 百分比
}

interface PlanItem {
  plan_item_id: number;
  fruit_name: string;
  amount: string;
  recommended_time: string;       // HH:MM:SS
  nutrition_info: string | null;
  notes: string | null;
  is_completed: boolean;
  intake_record_id: number | null;
  consumed_at: string | null;    // YYYY-MM-DD HH:MM:SS
}

interface OverallStats {
  total_planned: number;
  total_completed: number;
  overall_completion_rate: number; // 百分比
}
```

---

## 错误处理

### 常见错误

```javascript
// 处理错误
async function handleStatisticsRequest(patientId) {
  try {
    const response = await fetch(
      `/api/statistics/weekly?patient_id=${patientId}`
    );
    const data = await response.json();
    
    if (!data.success) {
      switch (response.status) {
        case 400:
          console.error('参数错误:', data.error);
          break;
        case 404:
          console.error('病人不存在:', data.error);
          break;
        case 500:
          console.error('服务器错误:', data.error);
          break;
      }
      return null;
    }
    
    return data;
  } catch (error) {
    console.error('网络错误:', error);
    return null;
  }
}
```

---

## 前端集成示例

### 显示本周统计

```javascript
async function displayWeeklyStats(patientId) {
  const data = await fetch(
    `/api/statistics/weekly?patient_id=${patientId}`
  ).then(r => r.json());
  
  if (data.success) {
    // 显示完成率
    document.getElementById('completion-rate').textContent = 
      data.completion_rate + '%';
    
    // 显示常吃水果
    const fruitList = document.getElementById('top-fruits');
    fruitList.innerHTML = data.top_fruits
      .slice(0, 5)
      .map(fruit => `
        <li>${fruit.fruit_name}: ${fruit.count}次</li>
      `)
      .join('');
    
    // 使用 Chart.js 绘制图表
    new Chart(document.getElementById('completion-chart'), {
      type: 'line',
      data: {
        labels: data.daily_stats.map(d => d.date),
        datasets: [{
          label: '完成率',
          data: data.daily_stats.map(d => d.completion_rate)
        }]
      }
    });
  }
}
```

### 显示历史报告

```javascript
async function displayReport(patientId, days = 7) {
  const data = await fetch(
    `/api/statistics/report?patient_id=${patientId}&days=${days}`
  ).then(r => r.json());
  
  if (data.success) {
    // 显示历史记录
    const historyContainer = document.getElementById('history');
    historyContainer.innerHTML = data.history.map(day => `
      <div class="history-day">
        <h3>${day.date}</h3>
        <p>完成率: ${day.completion_rate}%</p>
        <div class="meals">
          <div>早餐: ${day.breakfast.length}项</div>
          <div>午餐: ${day.lunch.length}项</div>
          <div>晚餐: ${day.dinner.length}项</div>
        </div>
      </div>
    `).join('');
    
    // 显示总体统计
    document.getElementById('overall-rate').textContent = 
      data.statistics.overall_completion_rate + '%';
  }
}
```

---

## 性能优化建议

1. **缓存策略**
   ```javascript
   // 缓存本周统计（5分钟）
   const cache = new Map();
   const CACHE_TTL = 5 * 60 * 1000;
   
   async function getCachedWeeklyStats(patientId) {
     const cacheKey = `weekly_${patientId}`;
     const cached = cache.get(cacheKey);
     
     if (cached && Date.now() - cached.timestamp < CACHE_TTL) {
       return cached.data;
     }
     
     const data = await fetch(
       `/api/statistics/weekly?patient_id=${patientId}`
     ).then(r => r.json());
     
     cache.set(cacheKey, {
       data,
       timestamp: Date.now()
     });
     
     return data;
   }
   ```

2. **分页加载历史**
   ```javascript
   // 先加载7天，需要时再加载更多
   async function loadHistory(patientId) {
     // 先加载7天
     let data = await getReport(patientId, 7);
     displayHistory(data.history);
     
     // 用户点击"加载更多"时
     document.getElementById('load-more').onclick = async () => {
       data = await getReport(patientId, 30);
       displayHistory(data.history);
     };
   }
   ```

---

## 测试

### 单元测试
```bash
python test_statistics_api_unit.py
```

### 集成测试（需要服务器运行）
```bash
# 启动服务器
python run.py

# 在另一个终端运行测试
python test_statistics_api.py
```
