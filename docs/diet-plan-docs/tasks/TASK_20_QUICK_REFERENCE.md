# Task 20 Quick Reference - 前端功能测试

## 🎯 快速开始 Quick Start

```bash
# 1. 启动后端服务
python run.py

# 2. 在浏览器中打开
test_frontend_comprehensive.html

# 3. 点击运行所有测试
```

---

## 📊 测试统计 Test Stats

| 分类 | 测试数 | 说明 |
|------|--------|------|
| 饮食计划 | 5 | 加载、生成、标记、添加、展示 |
| 提醒设置 | 5 | 加载、保存、权限、通知、检查 |
| 历史记录 | 4 | 加载、选择器、展示、完成率 |
| 统计报告 | 5 | 加载、图表、排行、营养、提示 |
| 自动化 | 3 | 自动生成、缓存、失效 |
| 浏览器兼容 | 4 | Storage、Notification、Fetch、响应式 |
| **总计** | **27** | **全面覆盖所有功能** |

---

## 🧪 测试命令 Test Commands

### 运行所有测试
```javascript
runAllTests()  // 自动运行所有27个测试
```

### 重置测试
```javascript
resetTests()  // 清除所有测试结果
```

### 导出结果
```javascript
exportResults()  // 导出JSON格式报告
```

---

## 📋 测试清单 Test Checklist

### 饮食计划 Diet Plan
- [ ] 1.1 加载今日计划
- [ ] 1.2 生成新计划
- [ ] 1.3 标记已食用
- [ ] 1.4 手动添加摄入
- [ ] 1.5 计划展示和状态更新

### 提醒设置 Reminders
- [ ] 2.1 加载提醒设置
- [ ] 2.2 保存提醒设置
- [ ] 2.3 请求通知权限
- [ ] 2.4 发送测试通知
- [ ] 2.5 定时检查提醒

### 历史记录 History
- [ ] 3.1 加载历史记录
- [ ] 3.2 日期选择器
- [ ] 3.3 历史计划展示
- [ ] 3.4 完成率显示

### 统计报告 Statistics
- [ ] 4.1 加载统计数据
- [ ] 4.2 完成率图表
- [ ] 4.3 常吃水果排行榜
- [ ] 4.4 营养摄入汇总
- [ ] 4.5 数据不足提示

### 自动化 Automation
- [ ] 5.1 自动生成今日计划
- [ ] 5.2 本地缓存功能
- [ ] 5.3 缓存失效机制

### 浏览器兼容 Browser
- [ ] 6.1 LocalStorage 支持
- [ ] 6.2 Notification API 支持
- [ ] 6.3 Fetch API 支持
- [ ] 6.4 响应式设计

---

## 🔧 API端点 API Endpoints

```javascript
// 饮食计划
GET  /api/diet-plan/today?patient_id={id}
POST /api/diet-plan/generate
GET  /api/diet-plan/history?patient_id={id}&date={date}

// 提醒设置
GET /api/reminders?patient_id={id}
PUT /api/reminders/:meal_time

// 摄入记录
POST   /api/intake/mark
POST   /api/intake/manual
DELETE /api/intake/:record_id
GET    /api/intake/daily?patient_id={id}&date={date}

// 统计报告
GET /api/statistics/weekly?patient_id={id}
GET /api/statistics/report?patient_id={id}
```

---

## ✅ 通过标准 Pass Criteria

- **最低通过率**: 90% (24/27 tests)
- **核心功能**: 必须全部通过
- **可选功能**: 通知权限可以失败

---

## ⚠️ 常见问题 Common Issues

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| API测试全失败 | 后端未运行 | `python run.py` |
| 通知测试失败 | 权限被拒绝 | 浏览器设置中允许通知 |
| 缓存测试失败 | Storage禁用 | 启用LocalStorage |
| 图表测试失败 | Chart.js未加载 | 引入Chart.js库 |

---

## 📁 相关文件 Related Files

- `test_frontend_comprehensive.html` - 测试文件
- `TASK_20_FRONTEND_TESTING_GUIDE.md` - 详细指南
- `frontend/js/main.js` - 主要功能代码
- `frontend/index.html` - 主应用页面

---

## 🎯 下一步 Next Steps

1. ✅ 运行所有测试
2. ✅ 修复失败的测试
3. ✅ 导出测试报告
4. ✅ 更新任务状态
5. ➡️ 进入 Task 21

---

**版本**: 1.0  
**更新**: 2024-12-20  
**状态**: ✅ 完成
