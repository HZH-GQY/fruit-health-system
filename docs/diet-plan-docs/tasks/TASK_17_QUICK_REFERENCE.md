# Task 17 快速参考指南

## 📊 统计报告前端功能

### 核心函数

| 函数名 | 位置 | 功能 |
|--------|------|------|
| `initStatisticsFeature()` | main.js:1969 | 初始化统计功能 |
| `loadStatistics()` | main.js:2006 | 加载统计数据 |
| `drawCompletionChart()` | main.js:2114 | 绘制完成率图表 |
| `displayTopFruits()` | main.js:2195 | 显示水果排行榜 |
| `drawNutritionChart()` | main.js:2268 | 绘制营养图表 |
| `generateDietSuggestions()` | main.js:2405 | 生成饮食建议 |

### 使用方法

```javascript
// 1. 初始化（在页面加载时自动调用）
initStatisticsFeature();

// 2. 加载统计数据
loadStatistics();

// 3. 手动绘制图表（通常由loadStatistics自动调用）
drawCompletionChart(dailyCompletionData);
drawNutritionChart(nutritionSummary);
```

### API 端点

```
GET /api/statistics/report?patient_id={id}&days={7|14|30}
```

### 测试文件

- `test_statistics_frontend.html` - 包含7个独立测试用例

### 关键特性

✅ 完成率折线图  
✅ 常吃水果排行榜  
✅ 营养摄入柱状图  
✅ 智能饮食建议  
✅ 数据不足警告  
✅ 多周期选择（7/14/30天）  
✅ 响应式设计  
✅ 错误处理

### 数据要求

- 最少数据天数: 3天
- 推荐数据天数: 7天以上
- 支持统计周期: 7天、14天、30天

### 图表配置

**完成率图表**:
- 类型: 折线图
- 颜色: 青色 (#4BC0C0)
- Y轴: 0-100%

**营养图表**:
- 类型: 柱状图
- 颜色: 多彩配色
- 样式: 圆角柱状

### 常见问题

**Q: 为什么显示"数据不足"？**  
A: 需要至少3天的饮食记录数据。

**Q: 如何切换统计周期？**  
A: 点击"最近7天"、"最近14天"或"最近30天"按钮。

**Q: 图表不显示怎么办？**  
A: 检查Chart.js是否正确加载，查看浏览器控制台错误。

### 调试技巧

```javascript
// 检查当前统计周期
console.log(currentStatisticsPeriod);

// 检查图表实例
console.log(completionChart);
console.log(nutritionChart);

// 手动触发加载
loadStatistics();
```

### 相关文档

- [完整实现总结](TASK_17_STATISTICS_FRONTEND_SUMMARY.md)
- [需求文档](.kiro/specs/daily-diet-plan/requirements.md)
- [设计文档](.kiro/specs/daily-diet-plan/design.md)
