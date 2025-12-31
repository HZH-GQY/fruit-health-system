# Task 11 快速参考

## 🚀 快速开始

### 1. 启动系统
```bash
python run.py
```

### 2. 访问页面
```
http://localhost:5000
```

### 3. 使用提醒设置
1. 选择病人
2. 切换到"饮食计划"标签
3. 查看提醒设置区域
4. 修改时间或开关
5. 点击保存

## 📝 主要功能

| 功能 | 描述 | 操作 |
|------|------|------|
| 查看提醒 | 显示三个提醒项 | 自动加载 |
| 修改时间 | 更改提醒时间 | 点击时间选择器 |
| 启用/禁用 | 控制提醒状态 | 点击开关按钮 |
| 保存设置 | 保存所有更改 | 点击保存按钮 |
| 测试通知 | 验证通知功能 | 点击测试按钮 |

## 🎨 UI元素

### 提醒项
- 🌅 早餐提醒（默认 08:00）
- ☀️ 午餐提醒（默认 12:00）
- 🌙 晚餐提醒（默认 18:00）

### 按钮
- 💾 保存提醒设置
- 🔔 测试通知

### 状态
- ⚪━━ 启用（紫色）
- ━━⚪ 禁用（灰色）

## 🔧 API端点

```javascript
// 获取提醒设置
GET /api/reminders?patient_id=1

// 更新提醒设置
PUT /api/reminders/breakfast
{
  "patient_id": 1,
  "time": "08:00",
  "enabled": true
}

// 获取提醒内容
GET /api/reminders/content/breakfast?patient_id=1
```

## 💻 代码示例

### 加载提醒
```javascript
await loadReminders();
```

### 保存提醒
```javascript
await saveReminders();
```

### 测试通知
```javascript
await testNotification();
```

### 请求权限
```javascript
await requestNotificationPermission();
```

## 🧪 测试命令

### API测试
```bash
python test_reminder_settings_ui.py
```

### UI测试
```
打开 test_reminder_ui.html
```

## 📁 文件位置

| 文件 | 路径 |
|------|------|
| HTML | frontend/index.html |
| CSS | frontend/css/style.css |
| JavaScript | frontend/js/main.js |
| API测试 | test_reminder_settings_ui.py |
| UI测试 | test_reminder_ui.html |

## 🎯 验收标准

- [x] 显示三个提醒项
- [x] 可以修改时间
- [x] 可以启用/禁用
- [x] 可以保存设置
- [x] 可以测试通知
- [x] 响应式设计
- [x] 错误处理

## 🐛 常见问题

### Q: 通知不显示？
A: 检查浏览器通知权限是否授权

### Q: 保存失败？
A: 确保已选择病人且后端服务运行正常

### Q: 样式不正确？
A: 清除浏览器缓存（Ctrl+Shift+R）

### Q: 时间不保存？
A: 检查API响应和数据库连接

## 📞 支持

如有问题，请查看：
- TASK_11_REMINDER_SETTINGS_UI.md（详细文档）
- TASK_11_VERIFICATION_CHECKLIST.md（验证清单）
- TASK_11_VISUAL_GUIDE.md（视觉指南）

## ✅ 完成状态

**任务状态：** ✅ 已完成  
**测试状态：** ✅ 全部通过  
**文档状态：** ✅ 完整齐全  

---

**最后更新：** 2024年12月18日
