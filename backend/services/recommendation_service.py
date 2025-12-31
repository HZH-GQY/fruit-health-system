import os
from openai import OpenAI

class RecommendationService:
    def __init__(self):
        # 支持智谱AI (GLM)
        api_key = os.getenv('ZHIPU_API_KEY') or os.getenv('OPENAI_API_KEY')
        base_url = os.getenv('API_BASE_URL', 'https://open.bigmodel.cn/api/paas/v4/')
        
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url
        )
        self.model = os.getenv('MODEL_NAME', 'glm-4')
    
    def get_recommendations(self, patient):
        """使用AI Agent推荐适合的水果"""
        
        # 构建病人健康状况描述
        health_info = self._build_health_profile(patient)
        
        # 调用OpenAI API
        prompt = f"""
        你是一位专业的营养师AI助手。请根据以下病人的健康状况，推荐适合他们食用的水果。
        
        病人信息：
        {health_info}
        
        请严格按照以下JSON格式返回结果（不要添加任何其他文字说明）：
        {{
            "recommended_fruits": [
                {{
                    "name": "水果名称",
                    "reason": "推荐理由",
                    "daily_intake": "建议每日摄入量"
                }}
            ],
            "avoid_fruits": [
                {{
                    "name": "水果名称",
                    "reason": "避免原因"
                }}
            ]
        }}
        
        要求：
        1. 推荐至少5种适合的水果
        2. 列出至少3种需要避免的水果
        3. 推荐理由要结合病人的具体健康状况
        4. 只返回JSON，不要有其他解释文字
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一位专业的营养师，擅长根据病人健康状况推荐合适的水果。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            
            return {
                'success': True,
                'recommendations': response.choices[0].message.content,
                'patient_name': patient['name']
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _build_health_profile(self, patient):
        """构建病人健康档案描述"""
        profile = f"姓名: {patient['name']}\n"
        profile += f"年龄: {patient['age']}\n"
        profile += f"疾病: {', '.join(patient['conditions'])}\n"
        
        if patient.get('allergies'):
            profile += f"过敏史: {', '.join(patient['allergies'])}\n"
        
        if patient.get('restrictions'):
            profile += f"饮食限制: {', '.join(patient['restrictions'])}\n"
        
        return profile
