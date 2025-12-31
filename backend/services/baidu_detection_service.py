"""
百度AI水果识别服务
"""
import os
from aip import AipImageClassify
from dotenv import load_dotenv

load_dotenv()

class BaiduDetectionService:
    def __init__(self):
        # 初始化百度AI客户端
        app_id = os.getenv('BAIDU_APP_ID')
        api_key = os.getenv('BAIDU_API_KEY')
        secret_key = os.getenv('BAIDU_SECRET_KEY')
        
        self.client = AipImageClassify(app_id, api_key, secret_key)
        
        # 水果中英文映射
        self.fruit_mapping = {
            '苹果': 'apple',
            '香蕉': 'banana',
            '橙子': 'orange',
            '橘子': 'orange',
            '葡萄': 'grape',
            '西瓜': 'watermelon',
            '草莓': 'strawberry',
            '梨': 'pear',
            '桃子': 'peach',
            '芒果': 'mango',
            '菠萝': 'pineapple',
            '猕猴桃': 'kiwi',
            '柠檬': 'lemon',
            '樱桃': 'cherry',
            '荔枝': 'lychee',
            '龙眼': 'longan',
            '榴莲': 'durian',
            '火龙果': 'dragon fruit',
            '山竹': 'mangosteen',
            '柚子': 'pomelo'
        }
        
        print("✅ 百度AI检测服务已启动")
    
    def detect(self, image_file):
        """识别图片中的水果"""
        try:
            # 读取图片
            image_bytes = image_file.read()
            
            # 使用通用物体识别接口（最基础的接口，应该都有权限）
            print(f"📸 调用百度AI通用物体识别接口...")
            result = self.client.advancedGeneral(image_bytes)
            
            # 打印调试信息
            print(f"百度AI返回结果: {result}")
            
            # 解析结果
            detections = []
            if 'result' in result:
                print(f"识别到 {len(result['result'])} 个物体")
                
                for item in result['result']:
                    keyword = item['keyword']
                    score = item['score']
                    print(f"  - {keyword} (置信度: {score})")
                    
                    # 检查是否是水果（模糊匹配）
                    if keyword in self.fruit_mapping:
                        detections.append({
                            'fruit': keyword,
                            'confidence': score,
                            'english_name': self.fruit_mapping[keyword]
                        })
                        break
                    # 检查是否包含水果关键词
                    elif any(fruit in keyword for fruit in self.fruit_mapping.keys()):
                        for fruit_name in self.fruit_mapping.keys():
                            if fruit_name in keyword:
                                detections.append({
                                    'fruit': fruit_name,
                                    'confidence': score,
                                    'english_name': self.fruit_mapping[fruit_name]
                                })
                                break
                        if detections:
                            break
            
            # 如果没有识别到水果，返回第一个识别结果
            if not detections and 'result' in result and len(result['result']) > 0:
                first_result = result['result'][0]
                keyword = first_result['keyword']
                print(f"未识别到水果，返回通用结果: {keyword}")
                
                # 尝试映射到水果
                fruit_name = keyword
                english_name = self.fruit_mapping.get(keyword, keyword)
                
                detections.append({
                    'fruit': fruit_name,
                    'confidence': first_result['score'],
                    'english_name': english_name
                })
            
            print(f"最终检测结果: {detections}")
            
            return {
                'success': True,
                'detections': detections
            }
            
        except Exception as e:
            print(f"百度AI检测错误: {e}")
            return {
                'success': False,
                'error': str(e),
                'detections': []
            }
