# 部署指南

## 环境要求
- Python 3.8+
- pip
- 摄像头（用于实时识别功能）

## 安装步骤

### 1. 克隆项目
```bash
git clone <repository-url>
cd fruit-health-system
```

### 2. 创建虚拟环境
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

### 3. 安装依赖
```bash
pip install -r requirements.txt
```

### 4. 配置环境变量
```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的智谱AI API密钥：
```
ZHIPU_API_KEY=your_zhipu_api_key_here
API_BASE_URL=https://open.bigmodel.cn/api/paas/v4/
MODEL_NAME=glm-4
```

**获取智谱AI密钥：**
1. 访问 https://open.bigmodel.cn/
2. 注册/登录账号
3. 进入控制台获取API Key

**如果使用OpenAI：**
```
OPENAI_API_KEY=your_openai_api_key_here
API_BASE_URL=https://api.openai.com/v1/
MODEL_NAME=gpt-3.5-turbo
```

### 5. 运行应用
```bash
python backend/app.py
```

### 6. 访问系统
打开浏览器访问: http://localhost:5000

## 生产环境部署

### 使用Gunicorn
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 backend.app:app
```

### 使用Docker
```bash
docker build -t fruit-health-system .
docker run -p 5000:5000 --env-file .env fruit-health-system
```

## 注意事项
1. 确保摄像头权限已开启
2. OpenAI API需要有效的密钥和余额
3. YOLO模型首次运行会自动下载
4. 建议使用HTTPS部署到生产环境
