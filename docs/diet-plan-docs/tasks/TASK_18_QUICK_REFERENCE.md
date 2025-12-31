# Task 18: 计划自动生成 - 快速参考

## 🎯 核心功能

自动检查并生成今日饮食计划，确保病人始终有可用的计划。

## 📋 主要函数

### 1. checkAndLoadTodayPlan(retryCount)

**用途**: 检查今日计划，如果不存在则自动生成

**参数**:
- `retryCount` (number, 可选): 当前重试次数，默认为 0

**返回**: Promise<void>

**调用位置**: `onPatientChange()` 函数中

**示例**:
```javascript
await checkAndLoadTodayPlan();
```

### 2. useLastSuccessfulPlan()

**用途**: 使用历史计划作为模板生成今日计划

**参数**: 无

**返回**: Promise<void>

**调用位置**: `checkAndLoadTodayPlan()` 重试失败后

**示例**:
```javascript
await useLastSuccessfulPlan();
```

## 🔄 工作流程

```
病人切换
    ↓
checkAndLoadTodayPlan()
    ↓
检查今日计划
    ↓
    ├─ 有计划 → displayTodayPlan()
    └─ 无计划 → 自动生成
            ↓
            ├─ 成功 → loadTodayPlan()
            └─ 失败 → 重试（最多2次）
                    ↓
                    └─ 失败 → useLastSuccessfulPlan()
```

## 🎨 用户界面状态

| 状态 | 显示内容 |
|------|---------|
| 检查中 | "检查今日计划..." |
| 生成中 | "正在自动生成今日计划..." |
| 无计划 | 空状态提示 + "生成今日计划"按钮 |
| 有计划 | 显示完整的饮食计划 |

## 🔧 配置参数

```javascript
const MAX_RETRIES = 2;           // 最大重试次数
const RETRY_DELAY = 1000;        // 重试间隔（毫秒）
const HISTORY_DAYS = 7;          // 查找历史模板的天数
```

## 📡 API 调用

### 检查今日计划
```javascript
GET /api/diet-plan/today?patient_id={id}
```

### 生成计划
```javascript
POST /api/diet-plan/generate
Body: {
    patient_id: number,
    date: string,
    template_date?: string  // 可选，使用历史模板
}
```

### 获取历史计划
```javascript
GET /api/diet-plan/history?patient_id={id}&days={days}
```

## 🧪 测试

### 测试文件
`test_auto_plan_generation.html`

### 测试用例
1. 病人切换时自动检查计划
2. 无计划时自动生成
3. 生成失败时重试机制
4. 使用历史计划模板
5. 有计划时直接显示
6. 完整用户流程测试

### 运行测试
```bash
# 1. 启动后端
python run.py

# 2. 打开测试页面
test_auto_plan_generation.html
```

## 🐛 调试

### 控制台日志
```javascript
console.log('未找到今日计划，开始自动生成...');
console.log('今日计划自动生成成功');
console.log('生成失败，正在重试 (1/2)...');
console.log('使用历史计划模板:', lastPlan.date);
```

### 常见问题

**Q: 自动生成不工作？**
A: 检查：
1. 后端服务是否运行
2. 智谱 AI API 密钥是否有效
3. 浏览器控制台是否有错误

**Q: 重试机制不生效？**
A: 检查：
1. `MAX_RETRIES` 配置是否正确
2. 网络连接是否稳定
3. 控制台日志查看重试次数

**Q: 历史模板不可用？**
A: 检查：
1. 是否有历史计划记录
2. 历史计划是否包含有效数据
3. API 返回的数据格式是否正确

## 📊 性能指标

| 指标 | 值 |
|------|-----|
| 首次检查时间 | < 1秒 |
| 自动生成时间 | 3-5秒 |
| 重试间隔 | 1秒 |
| 最大重试次数 | 2次 |
| 历史查询范围 | 7天 |

## 🔐 错误处理

### 错误类型

1. **网络错误**: 显示"加载失败"提示
2. **API 错误**: 显示具体错误信息
3. **生成失败**: 自动重试或使用模板
4. **模板不可用**: 提示手动生成

### 错误恢复

```javascript
try {
    // 尝试操作
} catch (error) {
    if (retryCount < MAX_RETRIES) {
        // 重试
        await checkAndLoadTodayPlan(retryCount + 1);
    } else {
        // 使用备选方案
        await useLastSuccessfulPlan();
    }
}
```

## 📝 代码示例

### 基本使用
```javascript
// 在病人切换时调用
async function onPatientChange(e) {
    // ... 其他代码
    await checkAndLoadTodayPlan();
}
```

### 手动触发
```javascript
// 手动检查和生成
document.getElementById('checkPlanBtn').onclick = async () => {
    await checkAndLoadTodayPlan();
};
```

### 自定义重试次数
```javascript
// 使用自定义重试次数
await checkAndLoadTodayPlan(0); // 从0开始
```

## 🎯 需求映射

| 需求 | 实现 |
|------|------|
| 7.1 新的一天开始时自动生成 | ✅ checkAndLoadTodayPlan() |
| 7.4 失败时使用历史模板 | ✅ useLastSuccessfulPlan() |
| 7.5 登录时检查并显示 | ✅ onPatientChange() 调用 |

## 🚀 快速开始

1. **确保后端运行**:
```bash
python run.py
```

2. **选择病人**:
```javascript
// 系统自动检查和生成计划
```

3. **查看结果**:
- 有计划：直接显示
- 无计划：自动生成后显示

## 📚 相关文档

- 完整总结: `TASK_18_AUTO_PLAN_GENERATION_SUMMARY.md`
- 需求文档: `.kiro/specs/daily-diet-plan/requirements.md`
- 任务列表: `.kiro/specs/daily-diet-plan/tasks.md`
