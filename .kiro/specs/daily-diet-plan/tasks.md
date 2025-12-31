# 每日饮食计划与提醒 - 实现任务列表

## 任务概览

本任务列表将每日饮食计划与提醒功能分解为可执行的编码任务。任务按照依赖关系排序，确保每个任务都可以基于前面的任务进行。

---

## 第一阶段：数据库和后端基础

- [x] 1. 创建数据库表结构




  - 创建 `diet_plans` 表用于存储饮食计划
  - 创建 `reminders` 表用于存储提醒设置
  - 创建 `intake_records` 表用于存储摄入记录
  - 添加必要的索引和外键约束
  - _需求: 1.5, 2.2, 3.2_

- [x] 2. 实现 DietPlanService 服务





  - 创建 `backend/services/diet_plan_service.py`
  - 实现 `generate_daily_plan()` 方法，使用智谱AI生成计划
  - 实现 `get_plan_by_date()` 方法获取指定日期计划
  - 实现 `get_current_plan()` 方法获取今日计划
  - 实现 `regenerate_plan()` 方法重新生成计划
  - _需求: 1.1, 1.2, 1.3, 1.4, 1.5_

- [x] 3. 实现 ReminderService 服务





  - 创建 `backend/services/reminder_service.py`
  - 实现 `get_reminders()` 方法获取提醒设置
  - 实现 `update_reminder()` 方法更新提醒
  - 实现 `get_reminder_content()` 方法获取提醒内容
  - 实现默认提醒初始化逻辑
  - _需求: 2.1, 2.2, 2.3, 2.5_

- [x] 4. 实现 IntakeRecordService 服务





  - 创建 `backend/services/intake_record_service.py`
  - 实现 `mark_as_consumed()` 方法标记已食用
  - 实现 `unmark_consumed()` 方法取消标记
  - 实现 `add_manual_intake()` 方法手动添加记录
  - 实现 `get_daily_records()` 方法获取每日记录
  - 集成安全检查功能验证水果安全性
  - _需求: 3.1, 3.2, 3.3, 3.4, 3.5_

- [x] 5. 实现 StatisticsService 服务





  - 创建 `backend/services/statistics_service.py`
  - 实现 `get_weekly_completion_rate()` 方法计算完成率
  - 实现 `get_top_fruits()` 方法获取常吃水果
  - 实现 `get_nutrition_summary()` 方法汇总营养
  - 实现 `get_history()` 方法获取历史记录
  - _需求: 4.1, 4.2, 4.3, 4.4, 5.1, 5.2, 5.3_

---

## 第二阶段：后端API端点

- [x] 6. 实现饮食计划API端点





  - 在 `backend/app.py` 中添加 `GET /api/diet-plan/today`
  - 添加 `POST /api/diet-plan/generate`
  - 添加 `GET /api/diet-plan/history`
  - 实现错误处理和参数验证
  - _需求: 1.1, 1.5, 4.1, 4.2, 4.3, 7.5_

- [x] 7. 实现提醒API端点





  - 在 `backend/app.py` 中添加 `GET /api/reminders`
  - 添加 `PUT /api/reminders/:meal_time`
  - 添加 `GET /api/reminders/content/:meal_time`
  - 实现参数验证和错误处理
  - _需求: 2.1, 2.2, 2.3, 2.5_

- [x] 8. 实现摄入记录API端点





  - 在 `backend/app.py` 中添加 `POST /api/intake/mark`
  - 添加 `DELETE /api/intake/:record_id`
  - 添加 `POST /api/intake/manual`
  - 添加 `GET /api/intake/daily`
  - 实现安全验证和错误处理
  - _需求: 3.1, 3.2, 3.3, 3.4, 3.5_

- [x] 9. 实现统计API端点





  - 在 `backend/app.py` 中添加 `GET /api/statistics/weekly`
  - 添加 `GET /api/statistics/report`
  - 实现数据格式化和错误处理
  - _需求: 5.1, 5.2, 5.3, 5.4_

---

## 第三阶段：前端页面和UI

- [x] 10. 创建饮食计划页面





  - 在 `frontend/index.html` 中添加饮食计划标签页
  - 创建早中晚三餐的展示区域
  - 添加"生成今日计划"按钮
  - 添加水果卡片展示组件
  - 实现已食用/未食用状态切换UI
  - _需求: 1.1, 1.2, 1.3, 3.1, 7.5_

- [x] 11. 创建提醒设置页面



  - 在饮食计划页面添加提醒设置区域
  - 创建三个时间选择器（早中晚）
  - 添加开关按钮控制提醒启用/禁用
  - 实现设置保存功能
  - _需求: 2.1, 2.2, 2.3_



- [x] 12. 创建历史记录页面



  - 在 `frontend/index.html` 中添加历史记录区域
  - 创建日期选择器
  - 实现历史计划和摄入记录展示
  - 使用不同颜色区分完成/未完成状态
  - 显示每日完成率
  - _需求: 4.1, 4.2, 4.3, 4.4_

- [x] 13. 创建统计报告页面




  - 在 `frontend/index.html` 中添加统计报告区域
  - 使用 Chart.js 创建完成率图表
  - 创建常吃水果排行榜
  - 创建营养摄入汇总表
  - 实现数据不足提示
  - _需求: 5.1, 5.2, 5.3, 5.4, 5.5_


- [x] 14. 添加CSS样式
  - 在 `frontend/css/style.css` 中添加饮食计划相关样式
  - 设计水果卡片样式
  - 设计提醒设置样式
  - 设计历史记录和统计图表样式
  - 确保响应式设计
  - _需求: 所有UI相关需求_

---

## 第四阶段：前端JavaScript功能

- [x] 15. 实现饮食计划前端逻辑





  - 在 `frontend/js/main.js` 中实现 `loadTodayPlan()` 函数加载今日计划
  - 实现 `generatePlan()` 函数生成新计划
  - 实现 `markAsConsumed()` 函数标记已食用
  - 实现 `addManualIntake()` 函数手动添加
  - 实现计划展示和状态更新
  - 添加"生成今日计划"和"重新生成"按钮事件监听
  - _需求: 1.1, 1.5, 3.1, 3.3, 3.4, 7.5_

- [x] 16. 实现浏览器通知功能





  - 在 `frontend/js/main.js` 中实现 `sendNotification()` 发送通知
  - 实现 `checkReminders()` 定时检查提醒
  - 实现通知点击事件处理
  - 添加提示音播放功能（可选）
  - 在页面加载时启动定时检查
  - _需求: 6.1, 6.2, 6.3, 6.4, 6.5, 2.4, 2.5_

- [x] 17. 实现统计报告前端逻辑





  - 在 `frontend/js/main.js` 中实现 `loadStatistics()` 函数加载统计
  - 实现 `initStatisticsFeature()` 初始化统计功能
  - 使用 Chart.js 绘制完成率图表
  - 使用 Chart.js 绘制营养摄入图表
  - 实现常吃水果排行榜展示
  - 实现营养摄入汇总表展示
  - 实现数据不足提示
  - 添加统计周期选择按钮事件监听
  - _需求: 5.1, 5.2, 5.3, 5.4, 5.5_

---

## 第五阶段：自动化和优化

- [x] 18. 实现计划自动生成
  - 在 `frontend/js/main.js` 中添加自动检查逻辑
  - 在 `onPatientChange()` 函数中检查今日计划
  - 如果没有计划则自动生成
  - 实现失败重试机制
  - _需求: 7.1, 7.4, 7.5_

- [x] 19. 实现本地缓存





  - 在 `frontend/js/main.js` 中添加缓存逻辑
  - 使用 LocalStorage 缓存今日计划
  - 缓存提醒设置
  - 实现缓存更新和失效机制
  - _需求: 性能优化_

---

## 第六阶段：测试和文档

- [x] 20. 前端功能测试





  - 测试计划生成和展示
  - 测试提醒设置和通知
  - 测试摄入记录功能
  - 测试历史记录查看
  - 测试统计报告生成
  - 测试浏览器兼容性
  - _需求: 所有前端需求_

- [x] 21. 创建用户文档





  - 创建 `DIET_PLAN_GUIDE.md` 用户指南
  - 说明如何使用饮食计划功能
  - 说明如何设置提醒
  - 说明如何查看历史和统计
  - 添加常见问题解答
  - _需求: 文档需求_

---

## 第七阶段：最终检查

- [x] 22. 最终集成测试




  - 测试完整的用户流程
  - 测试多病人场景
  - 测试长时间运行稳定性
  - 测试通知在不同浏览器的表现
  - 修复发现的问题
  - _需求: 所有需求_

- [x] 23. 性能优化





  - 优化数据库查询
  - 优化AI调用频率
  - 优化前端渲染性能
  - 添加加载状态提示
  - _需求: 性能相关_

- [x] 24. 部署准备
  - 更新 `requirements.txt` 添加新依赖
  - 更新 `README.md` 说明新功能
  - 创建数据库迁移脚本
  - 准备部署文档
  - _需求: 部署相关_

---

## 注意事项

1. **依赖关系**: 必须按顺序完成任务，后面的任务依赖前面的任务
2. **测试优先**: 每完成一个服务或API，立即进行测试
3. **增量开发**: 每个任务完成后确保系统仍可正常运行
4. **代码复用**: 尽量复用现有的服务和组件
5. **错误处理**: 所有API和服务都要有完善的错误处理
6. **用户体验**: 前端要有加载状态、错误提示、成功反馈

## 预估工作量

- 第一阶段（数据库和后端基础）: ✅ 已完成
- 第二阶段（后端API端点）: ✅ 已完成
- 第三阶段（前端页面和UI）: ✅ 已完成
- 第四阶段（前端JavaScript功能）: 2-3小时
- 第五阶段（自动化和优化）: 1-2小时
- 第六阶段（测试和文档）: 1-2小时
- 第七阶段（最终检查）: 1-2小时

**总计**: 约 5-9 小时（剩余工作量）

## 当前状态总结

### ✅ 已完成的工作

1. **数据库层** - 所有表结构已创建并验证
   - `diet_plans` 表
   - `reminders` 表
   - `intake_records` 表

2. **后端服务层** - 所有服务已实现并测试
   - `DietPlanService` - 饮食计划生成和管理
   - `ReminderService` - 提醒设置管理
   - `IntakeRecordService` - 摄入记录管理
   - `StatisticsService` - 统计报告生成

3. **后端API层** - 所有API端点已实现并测试
   - 饮食计划API（生成、获取、历史）
   - 提醒API（获取、更新、内容）
   - 摄入记录API（标记、删除、手动添加、查询）
   - 统计API（周统计、报告）

4. **前端UI层** - 所有页面结构和样式已完成
   - 饮食计划页面布局
   - 提醒设置界面
   - 历史记录界面
   - 统计报告界面
   - 所有CSS样式

5. **部分前端功能** - 已实现的JavaScript功能
   - 提醒设置的加载和保存（`loadReminders()`, `saveReminders()`）
   - 通知权限请求（`requestNotificationPermission()`）
   - 测试通知功能（`testNotification()`）
   - 历史记录的加载和展示（`loadHistory()`, `initHistoryFeature()`）

### 🔨 待完成的工作

1. **饮食计划前端逻辑**（任务15）
   - 加载今日计划
   - 生成新计划
   - 标记已食用
   - 手动添加摄入记录
   - 计划展示和状态更新

2. **浏览器通知功能**（任务16）
   - 定时检查提醒
   - 发送通知
   - 通知点击处理

3. **统计报告前端逻辑**（任务17）
   - 加载统计数据
   - 绘制图表
   - 展示排行榜和汇总

4. **自动化功能**（任务18-19）
   - 自动生成今日计划
   - 本地缓存优化

5. **测试和文档**（任务20-24）
   - 前端功能测试
   - 用户文档
   - 集成测试
   - 性能优化
   - 部署准备
