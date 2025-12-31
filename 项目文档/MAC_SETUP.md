# 🍎 Mac 快速部署指南

## 📦 迁移步骤

### 1. 复制项目到Mac
直接把整个 `fruit` 文件夹复制到Mac上（包括 `.env` 文件）

### 2. 检查Python版本
```bash
python3 --version
```
需要 Python 3.8+，Mac通常自带Python3

### 3. 安装依赖
```bash
# 进入项目目录
cd fruit

# 安装依赖（使用清华镜像源，速度更快）
pip3 install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 4. 启动服务
```bash
python3 run.py
```

### 5. 访问系统
打开浏览器：http://localhost:5000

## 🎥 摄像头权限

Mac首次使用摄像头时需要授权：

1. 系统会弹出权限请求
2. 点击"允许"
3. 如果没弹出，去：
   - 系统偏好设置 → 安全性与隐私 → 隐私 → 相机
   - 勾选你使用的浏览器（Chrome/Safari/Firefox）

## 💡 Mac特别提示

### 使用 python3 而不是 python
Mac上通常需要用 `python3` 和 `pip3`：
```bash
python3 run.py          # 而不是 python run.py
pip3 install ...        # 而不是 pip install ...
```

### 如果遇到权限问题
```bash
# 添加 --user 参数
pip3 install -r requirements.txt --user -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 如果没有pip3
```bash
# 安装pip
curl https://bootstrap.pypa.io/get-pip.py -o get-pip.py
python3 get-pip.py
```

## ✅ 完整命令流程

```bash
# 1. 进入项目目录
cd ~/Desktop/fruit  # 假设你放在桌面

# 2. 安装依赖
pip3 install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 3. 启动服务
python3 run.py

# 4. 看到以下输出表示成功：
# ✅ 百度AI检测服务已启动
# ✅ 强制使用百度AI识别服务
#  * Running on http://0.0.0.0:5000
```

## 🔥 常见问题

### Q: 提示 "command not found: python3"
**A**: Mac应该自带Python3，如果没有：
```bash
# 使用Homebrew安装
brew install python3
```

### Q: OpenCV安装失败
**A**: Mac可能需要额外的依赖：
```bash
# 先安装这些
brew install cmake
brew install opencv

# 然后再安装Python包
pip3 install opencv-python
```

### Q: 摄像头无法启动
**A**: 
1. 检查系统偏好设置中的相机权限
2. 使用Safari或Chrome浏览器（兼容性更好）
3. 确保使用 http://localhost:5000 而不是 http://127.0.0.1:5000

### Q: 端口5000被占用
**A**: Mac的AirPlay可能占用5000端口
```bash
# 方法1: 关闭AirPlay接收器
# 系统偏好设置 → 共享 → 取消勾选"隔空播放接收器"

# 方法2: 修改端口
# 编辑 .env 文件
FLASK_PORT=5001

# 然后访问 http://localhost:5001
```

## 🎯 测试清单

- [ ] 服务启动成功
- [ ] 浏览器可以访问 http://localhost:5000
- [ ] 可以选择病人
- [ ] AI推荐功能正常
- [ ] 摄像头可以启动（记得允许权限）
- [ ] 上传图片识别正常
- [ ] 安全检查功能正常

## 🚀 就这么简单！

Mac上运行Python项目通常比Windows更顺畅，基本不会有什么问题。

---
祝你使用愉快！🎉
