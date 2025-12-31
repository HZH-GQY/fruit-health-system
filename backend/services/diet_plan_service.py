# -*- coding: utf-8 -*-
"""
饮食计划服务 - 生成和管理每日水果饮食计划
"""
import os
from datetime import datetime, date
from zhipuai import ZhipuAI
from backend.database.db_mysql import MySQLDatabase
from backend.database.patient_db import PatientDatabase
import json


class DietPlanService:
    def __init__(self):
        """初始化饮食计划服务"""
        # 初始化智谱AI客户端
        api_key = os.getenv('ZHIPU_API_KEY')
        if not api_key:
            raise ValueError("ZHIPU_API_KEY not found in environment variables")
        
        self.client = ZhipuAI(api_key=api_key)
        self.model = "glm-4-flash"
        
        # 初始化数据库
        self.db = MySQLDatabase()
        self.patient_db = PatientDatabase()
        
        # AI调用缓存（内存缓存，避免短时间内重复调用）
        self._ai_cache = {}
        self._cache_ttl = 300  # 缓存5分钟
        
        # AI调用速率限制
        self._last_ai_call = {}
        self._min_call_interval = 2  # 最小调用间隔2秒
        
        # AI系统提示词
        self.system_prompt = """你是一位专业的营养师AI助手，专门为慢性病患者制定个性化的水果饮食计划。

你的职责：
1. 根据患者的健康状况（疾病、过敏史、饮食限制）生成科学合理的每日水果饮食计划
2. 计划需要包含早餐、午餐、晚餐三个时段
3. 每个时段推荐2-3种适合的水果
4. 标注每种水果的建议食用量和营养价值
5. 提供食用注意事项

要求：
- 必须考虑患者的疾病类型，避免推荐不适合的水果
- 必须考虑患者的过敏史，绝对不能推荐过敏的水果
- 必须考虑患者的饮食限制
- 推荐的水果要多样化，营养均衡
- 食用量要适中，符合健康标准
- 提供的建议要科学、实用、易于执行

返回格式必须是严格的JSON格式，不要添加任何其他文字：
{
    "breakfast": [
        {
            "fruit_name": "水果名称",
            "amount": "建议食用量（如：1个、100克、半个等）",
            "recommended_time": "建议食用时间（如：08:00）",
            "nutrition_info": "营养价值说明",
            "notes": "食用注意事项"
        }
    ],
    "lunch": [...],
    "dinner": [...]
}"""
    
    def generate_daily_plan(self, patient_id, plan_date=None):
        """
        生成每日饮食计划
        
        Args:
            patient_id: 患者ID
            plan_date: 计划日期（格式：YYYY-MM-DD），默认为今天
        
        Returns:
            dict: 生成的饮食计划
        """
        try:
            # 获取患者信息
            patient = self.patient_db.get_patient(patient_id)
            if not patient:
                return {
                    'success': False,
                    'error': f'患者ID {patient_id} 不存在'
                }
            
            # 确定计划日期
            if plan_date is None:
                plan_date = date.today().strftime('%Y-%m-%d')
            
            # 检查是否已存在该日期的计划
            existing_plan = self.get_plan_by_date(patient_id, plan_date)
            if existing_plan['success'] and existing_plan.get('plan'):
                return {
                    'success': False,
                    'error': f'日期 {plan_date} 的计划已存在，请使用 regenerate_plan 重新生成'
                }
            
            # 构建患者健康档案
            health_profile = self._build_health_profile(patient)
            
            # 检查AI调用缓存
            cache_key = f"plan_{patient_id}_{plan_date}"
            cached_plan = self._get_from_cache(cache_key)
            if cached_plan:
                print(f"使用缓存的AI生成结果: {cache_key}")
                plan_data = cached_plan
            else:
                # 速率限制检查
                self._check_rate_limit(patient_id)
                
                # 调用AI生成计划
                prompt = f"""请为以下患者生成今日（{plan_date}）的水果饮食计划：

患者信息：
{health_profile}

请严格按照JSON格式返回结果，不要添加任何其他文字。"""
                
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": self.system_prompt},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                    max_tokens=2000
                )
                
                # 解析AI响应
                ai_response = response.choices[0].message.content.strip()
                
                # 尝试提取JSON（处理可能的markdown代码块）
                if '```json' in ai_response:
                    ai_response = ai_response.split('```json')[1].split('```')[0].strip()
                elif '```' in ai_response:
                    ai_response = ai_response.split('```')[1].split('```')[0].strip()
                
                plan_data = json.loads(ai_response)
                
                # 缓存AI生成结果
                self._save_to_cache(cache_key, plan_data)
            
            # 解析AI响应
            ai_response = response.choices[0].message.content.strip()
            
            # 尝试提取JSON（处理可能的markdown代码块）
            if '```json' in ai_response:
                ai_response = ai_response.split('```json')[1].split('```')[0].strip()
            elif '```' in ai_response:
                ai_response = ai_response.split('```')[1].split('```')[0].strip()
            
            plan_data = json.loads(ai_response)
            
            # 保存计划到数据库
            self._save_plan_to_db(patient_id, plan_date, plan_data)
            
            return {
                'success': True,
                'plan': plan_data,
                'patient_name': patient['name'],
                'plan_date': plan_date
            }
            
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {e}")
            print(f"AI响应: {ai_response}")
            return {
                'success': False,
                'error': 'AI返回的数据格式错误，请重试'
            }
        except Exception as e:
            print(f"生成饮食计划错误: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_plan_by_date(self, patient_id, plan_date):
        """
        获取指定日期的饮食计划
        
        Args:
            patient_id: 患者ID
            plan_date: 计划日期（格式：YYYY-MM-DD）
        
        Returns:
            dict: 饮食计划数据
        """
        try:
            query = """
                SELECT 
                    id,
                    meal_time,
                    fruit_name,
                    amount,
                    recommended_time,
                    nutrition_info,
                    notes
                FROM diet_plans
                WHERE patient_id = %s AND plan_date = %s
                ORDER BY 
                    FIELD(meal_time, 'breakfast', 'lunch', 'dinner'),
                    id
            """
            
            results = self.db.execute_query(
                query,
                (patient_id, plan_date),
                fetch_all=True
            )
            
            if not results:
                return {
                    'success': True,
                    'plan': None,
                    'message': f'未找到日期 {plan_date} 的饮食计划'
                }
            
            # 获取当日的摄入记录，查看哪些计划项已被标记为已食用
            intake_query = """
                SELECT plan_item_id
                FROM intake_records
                WHERE patient_id = %s 
                AND DATE(consumed_at) = %s
                AND plan_item_id IS NOT NULL
            """
            
            intake_results = self.db.execute_query(
                intake_query,
                (patient_id, plan_date),
                fetch_all=True
            )
            
            # 创建已食用的计划项ID集合
            consumed_ids = set()
            if intake_results:
                consumed_ids = {row['plan_item_id'] for row in intake_results}
            
            # 组织数据结构
            plan = {
                'breakfast': [],
                'lunch': [],
                'dinner': []
            }
            
            for row in results:
                meal_time = row['meal_time']
                plan_item_id = row['id']
                plan[meal_time].append({
                    'id': plan_item_id,
                    'fruit_name': row['fruit_name'],
                    'amount': row['amount'],
                    'recommended_time': str(row['recommended_time']),
                    'nutrition_info': row['nutrition_info'],
                    'notes': row['notes'],
                    'consumed': plan_item_id in consumed_ids  # 添加已食用状态
                })
            
            return {
                'success': True,
                'plan': plan,
                'plan_date': plan_date
            }
            
        except Exception as e:
            print(f"获取饮食计划错误: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_current_plan(self, patient_id):
        """
        获取今日饮食计划
        
        Args:
            patient_id: 患者ID
        
        Returns:
            dict: 今日饮食计划
        """
        today = date.today().strftime('%Y-%m-%d')
        return self.get_plan_by_date(patient_id, today)
    
    def regenerate_plan(self, patient_id, plan_date=None):
        """
        重新生成饮食计划（删除旧计划并生成新计划）
        
        Args:
            patient_id: 患者ID
            plan_date: 计划日期（格式：YYYY-MM-DD），默认为今天
        
        Returns:
            dict: 新生成的饮食计划
        """
        try:
            # 确定计划日期
            if plan_date is None:
                plan_date = date.today().strftime('%Y-%m-%d')
            
            # 删除旧计划
            delete_query = """
                DELETE FROM diet_plans
                WHERE patient_id = %s AND plan_date = %s
            """
            self.db.execute_query(delete_query, (patient_id, plan_date))
            
            # 生成新计划
            return self.generate_daily_plan(patient_id, plan_date)
            
        except Exception as e:
            print(f"重新生成饮食计划错误: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _build_health_profile(self, patient):
        """构建患者健康档案描述"""
        profile = f"姓名: {patient['name']}\n"
        profile += f"年龄: {patient['age']}岁\n"
        profile += f"性别: {patient['gender']}\n"
        
        if patient.get('conditions'):
            profile += f"疾病: {', '.join(patient['conditions'])}\n"
        else:
            profile += "疾病: 无\n"
        
        if patient.get('allergies'):
            profile += f"过敏史: {', '.join(patient['allergies'])}\n"
        else:
            profile += "过敏史: 无\n"
        
        if patient.get('restrictions'):
            profile += f"饮食限制: {', '.join(patient['restrictions'])}\n"
        else:
            profile += "饮食限制: 无\n"
        
        return profile
    
    def _save_plan_to_db(self, patient_id, plan_date, plan_data):
        """保存计划到数据库"""
        insert_query = """
            INSERT INTO diet_plans 
            (patient_id, plan_date, meal_time, fruit_name, amount, 
             recommended_time, nutrition_info, notes)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        for meal_time in ['breakfast', 'lunch', 'dinner']:
            if meal_time in plan_data:
                for item in plan_data[meal_time]:
                    self.db.execute_query(
                        insert_query,
                        (
                            patient_id,
                            plan_date,
                            meal_time,
                            item['fruit_name'],
                            item['amount'],
                            item['recommended_time'],
                            item.get('nutrition_info', ''),
                            item.get('notes', '')
                        )
                    )
    
    def _get_from_cache(self, key):
        """从缓存获取数据"""
        if key in self._ai_cache:
            cached_data, timestamp = self._ai_cache[key]
            # 检查是否过期
            if (datetime.now().timestamp() - timestamp) < self._cache_ttl:
                return cached_data
            else:
                # 过期，删除缓存
                del self._ai_cache[key]
        return None
    
    def _save_to_cache(self, key, data):
        """保存数据到缓存"""
        self._ai_cache[key] = (data, datetime.now().timestamp())
        # 清理过期缓存（简单策略：缓存超过100个时清理）
        if len(self._ai_cache) > 100:
            self._cleanup_cache()
    
    def _cleanup_cache(self):
        """清理过期缓存"""
        current_time = datetime.now().timestamp()
        keys_to_delete = []
        for key, (data, timestamp) in self._ai_cache.items():
            if (current_time - timestamp) >= self._cache_ttl:
                keys_to_delete.append(key)
        for key in keys_to_delete:
            del self._ai_cache[key]
        print(f"清理了 {len(keys_to_delete)} 个过期缓存项")
    
    def _check_rate_limit(self, patient_id):
        """检查AI调用速率限制"""
        import time
        current_time = time.time()
        
        if patient_id in self._last_ai_call:
            last_call_time = self._last_ai_call[patient_id]
            time_since_last_call = current_time - last_call_time
            
            if time_since_last_call < self._min_call_interval:
                # 需要等待
                wait_time = self._min_call_interval - time_since_last_call
                print(f"速率限制：等待 {wait_time:.2f} 秒...")
                time.sleep(wait_time)
        
        # 更新最后调用时间
        self._last_ai_call[patient_id] = time.time()

