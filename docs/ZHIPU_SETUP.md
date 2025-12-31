# 智谱AI配置指南

## 什么是智谱AI？
智谱AI是清华大学研发的大语言模型平台，提供GLM系列模型API服务。本项目使用GLM-4模型作为AI Agent进行水果推荐。

## 获取API密钥步骤

### 1. 注册账号
访问：https://open.bigmodel.cn/
点击"注册"创建账号

### 2. 实名认证
登录后进行实名认证（需要）

### 3. 获取API Key
- 进入控制台
- 点击"API Keys"
- 创建新的API Key
- 复制保存密钥（只显示一次）

### 4. 配置到项目
编辑 `.env` 文件：
```env
ZHIPU_API_KEY=你的密钥.xxxxxxxxxxxxx
API_BASE_URL=https://open.bigmodel.cn/api/paas/v4/
MODEL_NAME=glm-4
```

## 可用模型

| 模型 | 说明 | 适用场景 |
|------|------|----------|
| glm-4 | 最新旗舰模型 | 复杂推理、专业建议 |
| glm-4-flash | 快速响应版本 | 快速问答 |
| glm-3-turbo | 经济实惠版本 | 日常对话 |

## 费用说明
- 新用户赠送免费额度
- GLM-4: 约 ¥0.1/千tokens
- 本项目单次推荐约消耗 500-1000 tokens

## 兼容性说明
本项目使用OpenAI SDK格式，通过配置base_url实现智谱AI兼容：
```python
client = OpenAI(
    api_key=zhipu_api_key,
    base_url="https://open.bigmodel.cn/api/paas/v4/"
)
```

这样可以无缝切换OpenAI和智谱AI。

## 常见问题

### Q: API调用失败？
A: 检查：
1. API Key是否正确
2. 是否有余额
3. 网络连接是否正常

### Q: 如何充值？
A: 登录控制台 → 费用中心 → 充值

### Q: 可以用其他模型吗？
A: 可以，修改 `.env` 中的 `MODEL_NAME` 即可

## 技术支持
- 官方文档：https://open.bigmodel.cn/dev/api
- 开发者社区：https://open.bigmodel.cn/forum
