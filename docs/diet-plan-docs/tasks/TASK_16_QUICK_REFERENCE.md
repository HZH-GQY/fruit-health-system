# Task 16 快速参考指南

## 🎯 核心功能

### 1. 发送通知
```javascript
// 基础用法
sendNotification('标题', '内容');

// 完整用法
sendNotification('🍎 水果提醒', '该吃水果啦！', {
    icon: '/images/fruit-icon.png',
    badge: '/images/badge.png',
    tag: 'reminder-breakfast',
    requireInteraction: true,
    silent: false
});
```

### 2. 页面内通知（降级）
```javascript
showPageNotification('标题', '内容');
```

### 3. 播放提示音
```javascript
playNotificationSound();
```

### 4. 定时检查
```javascript
// 启动（页面加载时自动启动）
startReminderCheck();

// 停止
stopReminderCheck();

// 手动检查
checkReminders();
```

### 5. 清理过期记录
```javascript
cleanupOldReminderRecords();
```

## 📋 API 端点

### 获取提醒设置
```
GET /api/reminders?patient_id={id}
```

### 获取提醒内容
```
GET /api/reminders/content/{meal_time}?patient_id={id}
```

## 🔔 通知流程

```
页面加载
  ↓
启动定时检查 (每分钟)
  ↓
检查当前时间
  ↓
获取提醒设置
  ↓
比对时间
  ↓
检查是否已发送
  ↓
获取提醒内容
  ↓
发送通知
  ↓
标记已发送
```

## 🎨 通知样式

### 浏览器通知
- 标题：餐次 + "水果提醒"
- 内容：水果名称和数量
- 图标：水果图标
- 需要交互：是
- 提示音：是

### 页面内通知
- 位置：右上角
- 动画：滑入
- 自动关闭：5秒
- 手动关闭：支持

## 🧪 测试方法

### 1. 打开测试页面
```
test_notification_feature.html
```

### 2. 测试步骤
1. 请求通知权限
2. 测试各种通知类型
3. 测试页面内通知
4. 测试提示音
5. 测试定时检查

### 3. 在主应用中测试
1. 选择病人
2. 设置提醒时间为当前时间+1分钟
3. 保存设置
4. 等待通知

## 🔧 调试技巧

### 查看提醒记录
```javascript
// 控制台执行
for (let i = 0; i < localStorage.length; i++) {
    const key = localStorage.key(i);
    if (key.startsWith('reminder_sent_')) {
        console.log(key, localStorage.getItem(key));
    }
}
```

### 清除提醒记录
```javascript
// 控制台执行
for (let i = localStorage.length - 1; i >= 0; i--) {
    const key = localStorage.key(i);
    if (key.startsWith('reminder_sent_')) {
        localStorage.removeItem(key);
    }
}
```

### 手动触发检查
```javascript
// 控制台执行
checkReminders();
```

## ⚠️ 常见问题

### Q: 通知没有发送？
A: 检查：
1. 通知权限是否授权
2. 提醒是否启用
3. 时间是否匹配
4. 是否已发送过

### Q: 提示音没有播放？
A: 检查：
1. 浏览器是否支持 Web Audio API
2. 是否设置了 silent: true
3. 浏览器音量设置

### Q: 页面内通知不显示？
A: 检查：
1. CSS 是否加载
2. 控制台是否有错误
3. z-index 是否被覆盖

### Q: 定时检查不工作？
A: 检查：
1. 是否选择了病人
2. 定时器是否启动
3. 控制台日志

## 📱 浏览器兼容性

| 浏览器 | 通知 API | Web Audio | 页面内通知 |
|--------|----------|-----------|------------|
| Chrome | ✅ | ✅ | ✅ |
| Firefox | ✅ | ✅ | ✅ |
| Safari | ✅ | ✅ | ✅ |
| Edge | ✅ | ✅ | ✅ |
| Mobile | ⚠️ | ✅ | ✅ |

⚠️ 移动端浏览器的通知行为可能不同

## 🚀 性能指标

- 定时检查间隔：60秒
- 提示音时长：200ms
- 页面内通知显示：5秒
- 清理周期：24小时

## 📊 存储使用

### localStorage 键格式
```
reminder_sent_{patient_id}_{meal_time}_{date}
```

### 示例
```
reminder_sent_1_breakfast_2024-01-15
reminder_sent_1_lunch_2024-01-15
reminder_sent_1_dinner_2024-01-15
```

## 🎯 下一步

Task 16 已完成！可以继续：
- Task 17: 实现统计报告前端逻辑
- Task 18: 实现计划自动生成
- Task 19: 实现本地缓存

## 📚 相关文档

- `TASK_16_NOTIFICATION_IMPLEMENTATION.md` - 详细实现文档
- `test_notification_feature.html` - 测试页面
- `.kiro/specs/daily-diet-plan/design.md` - 设计文档
- `.kiro/specs/daily-diet-plan/requirements.md` - 需求文档
