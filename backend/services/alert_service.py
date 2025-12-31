class AlertService:
    def __init__(self):
        # 水果与疾病的禁忌关系
        self.restrictions = {
            '糖尿病': ['西瓜', '香蕉', '葡萄', '荔枝', '龙眼'],
            '高血压': ['榴莲'],
            '肾病': ['杨桃', '香蕉', '橙子'],
            '胃病': ['山楂', '柠檬', '猕猴桃'],
            '痛风': ['榴莲']
        }
    
    def check_fruit_safety(self, patient, fruit_name):
        """检查水果对病人是否安全"""
        
        # 检查疾病禁忌
        unsafe_reasons = []
        for condition in patient['conditions']:
            if condition in self.restrictions:
                if fruit_name in self.restrictions[condition]:
                    unsafe_reasons.append(f"{condition}患者不宜食用{fruit_name}")
        
        # 检查过敏史
        if patient.get('allergies') and fruit_name in patient['allergies']:
            unsafe_reasons.append(f"病人对{fruit_name}过敏")
        
        # 检查饮食限制
        if patient.get('restrictions') and fruit_name in patient['restrictions']:
            unsafe_reasons.append(f"病人的饮食限制包含{fruit_name}")
        
        is_safe = len(unsafe_reasons) == 0
        
        return {
            'safe': is_safe,
            'fruit': fruit_name,
            'patient_name': patient['name'],
            'reasons': unsafe_reasons if not is_safe else [],
            'alert_level': 'danger' if not is_safe else 'safe',
            'message': f"⚠️ 警告！{patient['name']}不能食用{fruit_name}！" if not is_safe else f"✓ {fruit_name}可以安全食用"
        }
