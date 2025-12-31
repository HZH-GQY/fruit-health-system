# -*- coding: utf-8 -*-
"""
摄入记录服务 - 记录和管理病人的实际水果摄入情况
"""
from datetime import datetime, date
from backend.database.db_mysql import MySQLDatabase
from backend.database.patient_db import PatientDatabase
import os
from zhipuai import ZhipuAI
import json


class IntakeRecordService:
    def __init__(self):
        """初始化摄入记录服务"""
        self.db = MySQLDatabase()
        self.patient_db = PatientDatabase()
        
        # 初始化智谱AI客户端用于安全检查
        api_key = os.getenv('ZHIPU_API_KEY')
        if api_key:
            self.client = ZhipuAI(api_key=api_key)
            self.model = "glm-4-flash"
        else:
            self.client = None
            print("警告: ZHIPU_API_KEY 未设置，安全检查功能将不可用")
    
    def mark_as_consumed(self, patient_id, plan_item_id):
        """
        标记计划中的水果为已食用
        
        Args:
            patient_id: 患者ID
            plan_item_id: 饮食计划项ID
        
        Returns:
            dict: 摄入记录
        """
        try:
            # 验证患者是否存在
            patient = self.patient_db.get_patient(patient_id)
            if not patient:
                return {
                    'success': False,
                    'error': f'患者ID {patient_id} 不存在'
                }
            
            # 验证计划项是否存在且属于该患者
            plan_query = """
                SELECT 
                    id,
                    patient_id,
                    fruit_name,
                    amount,
                    plan_date,
                    meal_time
                FROM diet_plans
                WHERE id = %s
            """
            
            plan_item = self.db.execute_query(
                plan_query,
                (plan_item_id,),
                fetch_one=True
            )
            
            if not plan_item:
                return {
                    'success': False,
                    'error': f'计划项ID {plan_item_id} 不存在'
                }
            
            if plan_item['patient_id'] != patient_id:
                return {
                    'success': False,
                    'error': '该计划项不属于指定患者'
                }
            
            # 检查是否已经标记为已食用
            check_query = """
                SELECT id FROM intake_records
                WHERE patient_id = %s AND plan_item_id = %s
            """
            
            existing = self.db.execute_query(
                check_query,
                (patient_id, plan_item_id),
                fetch_one=True
            )
            
            if existing:
                return {
                    'success': False,
                    'error': '该水果已标记为已食用'
                }
            
            # 创建摄入记录
            insert_query = """
                INSERT INTO intake_records 
                (patient_id, plan_item_id, fruit_name, amount, is_manual)
                VALUES (%s, %s, %s, %s, %s)
            """
            
            self.db.execute_query(
                insert_query,
                (
                    patient_id,
                    plan_item_id,
                    plan_item['fruit_name'],
                    plan_item['amount'],
                    False  # 不是手动添加
                )
            )
            
            # 获取刚创建的记录
            record = self.db.execute_query(
                """
                SELECT 
                    id,
                    patient_id,
                    plan_item_id,
                    fruit_name,
                    amount,
                    consumed_at,
                    is_manual
                FROM intake_records
                WHERE patient_id = %s AND plan_item_id = %s
                ORDER BY id DESC
                LIMIT 1
                """,
                (patient_id, plan_item_id),
                fetch_one=True
            )
            
            return {
                'success': True,
                'record': {
                    'id': record['id'],
                    'patient_id': record['patient_id'],
                    'plan_item_id': record['plan_item_id'],
                    'fruit_name': record['fruit_name'],
                    'amount': record['amount'],
                    'consumed_at': str(record['consumed_at']),
                    'is_manual': bool(record['is_manual']),
                    'plan_date': str(plan_item['plan_date']),
                    'meal_time': plan_item['meal_time']
                },
                'patient_name': patient['name']
            }
            
        except Exception as e:
            print(f"标记已食用错误: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def unmark_consumed(self, patient_id, record_id):
        """
        取消已食用标记（删除摄入记录）
        
        Args:
            patient_id: 患者ID
            record_id: 摄入记录ID
        
        Returns:
            dict: 操作结果
        """
        try:
            # 验证患者是否存在
            patient = self.patient_db.get_patient(patient_id)
            if not patient:
                return {
                    'success': False,
                    'error': f'患者ID {patient_id} 不存在'
                }
            
            # 验证记录是否存在且属于该患者
            check_query = """
                SELECT id, patient_id, fruit_name
                FROM intake_records
                WHERE id = %s
            """
            
            record = self.db.execute_query(
                check_query,
                (record_id,),
                fetch_one=True
            )
            
            if not record:
                return {
                    'success': False,
                    'error': f'摄入记录ID {record_id} 不存在'
                }
            
            if record['patient_id'] != patient_id:
                return {
                    'success': False,
                    'error': '该摄入记录不属于指定患者'
                }
            
            # 删除记录
            delete_query = """
                DELETE FROM intake_records
                WHERE id = %s
            """
            
            self.db.execute_query(delete_query, (record_id,))
            
            return {
                'success': True,
                'message': f'已取消 {record["fruit_name"]} 的已食用标记',
                'patient_name': patient['name']
            }
            
        except Exception as e:
            print(f"取消已食用标记错误: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def add_manual_intake(self, patient_id, fruit_name, amount=None):
        """
        手动添加摄入记录（计划外的水果）
        
        Args:
            patient_id: 患者ID
            fruit_name: 水果名称
            amount: 食用量（可选）
        
        Returns:
            dict: 摄入记录
        """
        try:
            # 验证患者是否存在
            patient = self.patient_db.get_patient(patient_id)
            if not patient:
                return {
                    'success': False,
                    'error': f'患者ID {patient_id} 不存在'
                }
            
            # 验证水果名称
            if not fruit_name or not fruit_name.strip():
                return {
                    'success': False,
                    'error': '水果名称不能为空'
                }
            
            fruit_name = fruit_name.strip()
            
            # 安全检查：验证该水果对患者是否安全
            safety_check = self._check_fruit_safety(patient, fruit_name)
            
            if not safety_check['is_safe']:
                return {
                    'success': False,
                    'error': f'安全警告: {safety_check["warning"]}',
                    'is_safety_warning': True,
                    'warning_details': safety_check
                }
            
            # 创建手动摄入记录
            insert_query = """
                INSERT INTO intake_records 
                (patient_id, plan_item_id, fruit_name, amount, is_manual)
                VALUES (%s, %s, %s, %s, %s)
            """
            
            self.db.execute_query(
                insert_query,
                (
                    patient_id,
                    None,  # 手动添加没有关联的计划项
                    fruit_name,
                    amount if amount else '未记录',
                    True  # 是手动添加
                )
            )
            
            # 获取刚创建的记录
            record = self.db.execute_query(
                """
                SELECT 
                    id,
                    patient_id,
                    plan_item_id,
                    fruit_name,
                    amount,
                    consumed_at,
                    is_manual
                FROM intake_records
                WHERE patient_id = %s AND is_manual = TRUE
                ORDER BY id DESC
                LIMIT 1
                """,
                (patient_id,),
                fetch_one=True
            )
            
            return {
                'success': True,
                'record': {
                    'id': record['id'],
                    'patient_id': record['patient_id'],
                    'plan_item_id': record['plan_item_id'],
                    'fruit_name': record['fruit_name'],
                    'amount': record['amount'],
                    'consumed_at': str(record['consumed_at']),
                    'is_manual': bool(record['is_manual'])
                },
                'patient_name': patient['name'],
                'safety_check': safety_check
            }
            
        except Exception as e:
            print(f"手动添加摄入记录错误: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_daily_records(self, patient_id, record_date=None):
        """
        获取指定日期的摄入记录
        
        Args:
            patient_id: 患者ID
            record_date: 记录日期（格式：YYYY-MM-DD），默认为今天
        
        Returns:
            dict: 摄入记录列表
        """
        try:
            # 验证患者是否存在
            patient = self.patient_db.get_patient(patient_id)
            if not patient:
                return {
                    'success': False,
                    'error': f'患者ID {patient_id} 不存在'
                }
            
            # 确定查询日期
            if record_date is None:
                record_date = date.today().strftime('%Y-%m-%d')
            
            # 查询该日期的摄入记录
            query = """
                SELECT 
                    ir.id,
                    ir.patient_id,
                    ir.plan_item_id,
                    ir.fruit_name,
                    ir.amount,
                    ir.consumed_at,
                    ir.is_manual,
                    dp.meal_time,
                    dp.plan_date
                FROM intake_records ir
                LEFT JOIN diet_plans dp ON ir.plan_item_id = dp.id
                WHERE ir.patient_id = %s 
                    AND DATE(ir.consumed_at) = %s
                ORDER BY ir.consumed_at
            """
            
            results = self.db.execute_query(
                query,
                (patient_id, record_date),
                fetch_all=True
            )
            
            # 格式化记录
            records = []
            for row in results:
                records.append({
                    'id': row['id'],
                    'patient_id': row['patient_id'],
                    'plan_item_id': row['plan_item_id'],
                    'fruit_name': row['fruit_name'],
                    'amount': row['amount'],
                    'consumed_at': str(row['consumed_at']),
                    'is_manual': bool(row['is_manual']),
                    'meal_time': row['meal_time'] if row['meal_time'] else None,
                    'plan_date': str(row['plan_date']) if row['plan_date'] else None
                })
            
            return {
                'success': True,
                'records': records,
                'record_date': record_date,
                'patient_name': patient['name'],
                'total_count': len(records)
            }
            
        except Exception as e:
            print(f"获取每日摄入记录错误: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _check_fruit_safety(self, patient, fruit_name):
        """
        检查水果对患者是否安全
        
        Args:
            patient: 患者信息
            fruit_name: 水果名称
        
        Returns:
            dict: 安全检查结果
        """
        # 如果AI客户端未初始化，跳过安全检查
        if not self.client:
            return {
                'is_safe': True,
                'warning': None,
                'recommendation': '安全检查功能未启用'
            }
        
        try:
            # 构建患者健康档案
            health_profile = self._build_health_profile(patient)
            
            # 构建安全检查提示词
            prompt = f"""请评估以下水果对患者是否安全：

水果名称：{fruit_name}

患者信息：
{health_profile}

请严格按照以下JSON格式返回结果（不要添加任何其他文字）：
{{
    "is_safe": true/false,
    "warning": "如果不安全，说明原因；如果安全，填null",
    "recommendation": "给出建议"
}}

评估标准：
1. 检查该水果是否在患者的过敏史中
2. 检查该水果是否与患者的疾病相冲突
3. 检查该水果是否违反患者的饮食限制
4. 如果有任何风险，is_safe应为false
"""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一位专业的营养师AI助手，负责评估水果对慢性病患者的安全性。"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,  # 使用较低的温度以获得更一致的结果
                max_tokens=500
            )
            
            # 解析AI响应
            ai_response = response.choices[0].message.content.strip()
            
            # 尝试提取JSON
            if '```json' in ai_response:
                ai_response = ai_response.split('```json')[1].split('```')[0].strip()
            elif '```' in ai_response:
                ai_response = ai_response.split('```')[1].split('```')[0].strip()
            
            safety_result = json.loads(ai_response)
            
            return safety_result
            
        except json.JSONDecodeError as e:
            print(f"安全检查JSON解析错误: {e}")
            print(f"AI响应: {ai_response}")
            # 如果解析失败，默认为安全（保守策略）
            return {
                'is_safe': True,
                'warning': None,
                'recommendation': '安全检查解析失败，请谨慎食用'
            }
        except Exception as e:
            print(f"安全检查错误: {e}")
            # 如果检查失败，默认为安全（保守策略）
            return {
                'is_safe': True,
                'warning': None,
                'recommendation': '安全检查失败，请谨慎食用'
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
