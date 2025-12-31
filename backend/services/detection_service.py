from backend.services.baidu_detection_service import BaiduDetectionService
import cv2
import numpy as np
from PIL import Image
from ultralytics import YOLO
import io
import os

class DetectionService:
    def __init__(self):
        # 强制使用百度AI识别
        self.baidu_service = BaiduDetectionService()
        self.use_baidu = True
        self.model = None  # 不使用YOLO
        print("✅ 强制使用百度AI识别服务")
        
        # 水果类别映射（合并所有可能的类别）
        self.fruit_classes = {
            # COCO数据集
            'apple': '苹果',
            'banana': '香蕉',
            'orange': '橙子',
            # 训练模型可能识别的
            'grape': '葡萄',
            'grapes': '葡萄',
            'watermelon': '西瓜',
            'strawberry': '草莓',
            'pear': '梨',
            'peach': '桃子',
            'mango': '芒果',
            'pineapple': '菠萝',
            'kiwi': '猕猴桃',
            'lemon': '柠檬',
            'cherry': '樱桃',
            'blueberry': '蓝莓',
            'raspberry': '树莓',
            'blackberry': '黑莓',
            'melon': '甜瓜',
            'papaya': '木瓜',
            'pomegranate': '石榴',
            'fig': '无花果',
            'apricot': '杏',
            'plum': '李子',
            'avocado': '牛油果',
            'coconut': '椰子',
            'dragon fruit': '火龙果',
            'durian': '榴莲',
            'guava': '番石榴',
            'lychee': '荔枝',
            'passion fruit': '百香果',
            'persimmon': '柿子',
            'tangerine': '橘子',
            'mandarin': '柑橘',
            'grapefruit': '柚子',
            'lime': '青柠',
            'cantaloupe': '哈密瓜',
            'honeydew': '蜜瓜'
        }
    
    def detect(self, image_file):
        """检测图像中的水果"""
        try:
            # 强制使用百度AI识别
            print("🔍 使用百度AI进行识别...")
            result = self.baidu_service.detect(image_file)
            
            if result['success']:
                print(f"✅ 百度AI识别成功: {result['detections']}")
                return result
            else:
                print(f"❌ 百度AI识别失败: {result.get('error', '未知错误')}")
                return result
                
        except Exception as e:
            print(f"❌ 检测服务错误: {e}")
            return {
                'success': False,
                'error': str(e),
                'detections': []
            }
    
    def _parse_results(self, results):
        """解析YOLO检测结果"""
        detections = []
        
        for result in results:
            boxes = result.boxes
            for box in boxes:
                class_id = int(box.cls[0])
                confidence = float(box.conf[0])
                class_name = result.names[class_id]
                
                # 只保留水果和食物类别
                if class_name.lower() in self.fruit_classes:
                    detections.append({
                        'fruit': self.fruit_classes[class_name.lower()],
                        'confidence': confidence,
                        'english_name': class_name.lower()
                    })
        
        # 如果没有检测到水果，使用模拟模式
        if not detections:
            print("未检测到已知水果类别，使用模拟模式")
            detections = self._mock_detection()
        
        return detections
    
    def _mock_detection(self):
        """模拟检测结果（用于演示）"""
        import random
        # 随机返回一个水果
        fruits = list(self.extended_fruits.items())
        fruit_en, fruit_cn = random.choice(fruits)
        
        return [{
            'fruit': fruit_cn,
            'confidence': round(random.uniform(0.85, 0.98), 2),
            'english_name': fruit_en
        }]
