# 模型目录

这个目录用于存放训练好的模型文件。

## 目录结构

```
models/
├── fruit_detector/          # 训练的水果检测模型
│   └── weights/
│       ├── best.pt         # 最佳模型
│       └── last.pt         # 最后一轮模型
├── yolov8n.pt              # YOLOv8预训练模型（自动下载）
└── README.md               # 本文件
```

## 模型文件

### 预训练模型
- `yolov8n.pt` - YOLOv8 nano版本，首次运行时自动下载
- 用于迁移学习的基础模型

### 自定义模型
- 训练完成后保存在 `fruit_detector/weights/`
- `best.pt` - 验证集上表现最好的模型
- `last.pt` - 最后一轮训练的模型

## 使用自定义模型

训练完成后，修改 `backend/services/detection_service.py`:

```python
# 将这行
self.model = YOLO('yolov8n.pt')

# 改为
self.model = YOLO('models/fruit_detector/weights/best.pt')
```

## 注意事项

- 模型文件较大，已添加到 `.gitignore`
- 不要提交模型文件到Git仓库
- 部署时需要单独上传模型文件
