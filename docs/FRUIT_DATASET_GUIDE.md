# 水果数据集训练指南

## 方案1：使用现成的水果数据集（推荐）

### 1.1 Fruit-360 数据集

**下载地址：**
- Kaggle: https://www.kaggle.com/datasets/moltean/fruits
- GitHub: https://github.com/Horea94/Fruit-Images-Dataset

**特点：**
- 131种水果
- 90,483张图片
- 高质量标注

**使用步骤：**

```bash
# 1. 下载数据集
# 访问 Kaggle 下载或使用 kaggle CLI
kaggle datasets download -d moltean/fruits

# 2. 解压到项目目录
unzip fruits.zip -d datasets/fruits

# 3. 转换为YOLO格式（需要运行转换脚本）
python convert_fruit360_to_yolo.py
```

### 1.2 Roboflow 水果数据集

**推荐数据集：**
- [Fruit Detection Dataset](https://universe.roboflow.com/fruit-detection)
- 已经是YOLO格式，可直接使用

**使用步骤：**

1. 访问 https://universe.roboflow.com/
2. 搜索 "fruit detection"
3. 选择合适的数据集
4. 点击 "Download" → 选择 "YOLOv8" 格式
5. 下载后解压到 `datasets/` 目录

## 方案2：自己制作数据集

### 2.1 收集图片

**图片来源：**
- 自己拍摄水果照片（推荐）
- 网络爬虫（注意版权）
- 公开数据集

**要求：**
- 每种水果至少100张图片
- 不同角度、光照、背景
- 图片清晰，分辨率适中

### 2.2 标注工具

**推荐工具：**

1. **LabelImg** (最简单)
```bash
pip install labelImg
labelImg
```

2. **Roboflow** (在线，功能强大)
- 访问 https://roboflow.com/
- 上传图片
- 在线标注
- 导出YOLO格式

3. **CVAT** (专业)
- 访问 https://www.cvat.ai/
- 支持团队协作

### 2.3 数据集结构

```
datasets/
└── fruits/
    ├── images/
    │   ├── train/
    │   │   ├── apple_001.jpg
    │   │   ├── banana_001.jpg
    │   │   └── ...
    │   └── val/
    │       ├── apple_100.jpg
    │       └── ...
    └── labels/
        ├── train/
        │   ├── apple_001.txt
        │   ├── banana_001.txt
        │   └── ...
        └── val/
            ├── apple_100.txt
            └── ...
```

### 2.4 创建配置文件

创建 `fruit_dataset.yaml`:

```yaml
# 数据集路径
path: datasets/fruits
train: images/train
val: images/val

# 类别数量
nc: 12

# 类别名称
names:
  0: apple
  1: banana
  2: orange
  3: grape
  4: watermelon
  5: strawberry
  6: pear
  7: peach
  8: mango
  9: pineapple
  10: kiwi
  11: lemon
```

## 方案3：使用预训练的水果模型（最快）

### 3.1 下载现成模型

我已经为你准备了一个简化的方案，使用图像分类而不是目标检测：

```python
# 使用 timm 库的预训练分类模型
pip install timm

# 使用 EfficientNet 进行水果分类
```

### 3.2 使用百度AI识别API（推荐用于生产）

**优点：**
- 无需训练
- 识别准确
- 支持大量水果种类

**步骤：**

1. 注册百度AI开放平台
   - 访问 https://ai.baidu.com/
   - 创建应用获取 API Key

2. 安装SDK
```bash
pip install baidu-aip
```

3. 集成到项目（我会帮你写代码）

## 快速开始（推荐方案）

### 使用 Roboflow 预训练模型

```bash
# 1. 安装 roboflow
pip install roboflow

# 2. 下载预训练模型
python download_fruit_model.py
```

## 训练自己的模型

```bash
# 1. 准备数据集（选择上述任一方案）

# 2. 运行训练脚本
python train_fruit_model.py

# 3. 训练完成后，模型保存在
# models/fruit_detector/weights/best.pt

# 4. 更新检测服务使用新模型
# 修改 backend/services/detection_service.py
# self.model = YOLO('models/fruit_detector/weights/best.pt')
```

## 性能对比

| 方案 | 准确率 | 速度 | 难度 | 成本 |
|------|--------|------|------|------|
| COCO预训练 | ⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐ | 免费 |
| Fruit-360训练 | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | 免费 |
| 自制数据集 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | 免费 |
| 百度AI API | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐ | 付费 |
| Roboflow模型 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐ | 免费 |

## 推荐方案

**对于你的项目，我推荐：**

1. **短期（演示）**: 使用模拟模式 + 手动输入
2. **中期（测试）**: 使用 Roboflow 预训练模型
3. **长期（生产）**: 集成百度AI或自己训练模型

下一步我可以帮你实现任何一个方案，你想用哪个？
