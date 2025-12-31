# -*- coding: utf-8 -*-
"""
提醒服务 - 管理每日饮食提醒设置
"""
from datetime import datetime, time
from backend.database.db_mysql import MySQLDatabase
from backend.database.patient_db import PatientDatabase


class ReminderService:
    def __init__(self):
        """初始化提醒服务"""
        self.db = MySQLDatabase()
        self.patient_db = PatientDatabase()
        
        # 默认提醒时间
        self.default_times = {
            'breakfast': '08:00:00',
            'lunch': '12:00:00',
            'dinner': '18:00:00'
        }
        
        # 餐次中文名称
        self.meal_time_cn = {
            'breakfast': '早餐',
            'lunch': '午餐',
            'dinner': '晚餐'
        }
    
    def get_reminders(self, patient_id):
        """
        获取患者的提醒设置
        
        Args:
            patient_id: 患者ID
        
        Returns:
            dict: 提醒设置列表
        """
        try:
            # 验证患者是否存在
            patient = self.patient_db.get_patient(patient_id)
            if not patient:
                return {
                    'success': False,
                    'error': f'患者ID {patient_id} 不存在'
                }
            
            # 查询提醒设置
            query = """
                SELECT 
                    id,
                    meal_time,
                    reminder_time,
                    enabled,
                    created_at,
                    updated_at
                FROM reminders
                WHERE patient_id = %s
                ORDER BY FIELD(meal_time, 'breakfast', 'lunch', 'dinner')
            """
            
            results = self.db.execute_query(
                query,
                (patient_id,),
                fetch_all=True
            )
            
            # 如果没有提醒设置，初始化默认设置
            if not results:
                self._initialize_default_reminders(patient_id)
                # 重新查询
                results = self.db.execute_query(
                    query,
                    (patient_id,),
                    fetch_all=True
                )
            
            # 格式化返回数据
            reminders = []
            for row in results:
                reminders.append({
                    'id': row['id'],
                    'meal_time': row['meal_time'],
                    'meal_time_cn': self.meal_time_cn.get(row['meal_time'], row['meal_time']),
                    'reminder_time': str(row['reminder_time']),
                    'enabled': bool(row['enabled']),
                    'created_at': str(row['created_at']) if row['created_at'] else None,
                    'updated_at': str(row['updated_at']) if row['updated_at'] else None
                })
            
            return {
                'success': True,
                'reminders': reminders,
                'patient_name': patient['name']
            }
            
        except Exception as e:
            print(f"获取提醒设置错误: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def update_reminder(self, patient_id, meal_time, reminder_time=None, enabled=None):
        """
        更新提醒设置
        
        Args:
            patient_id: 患者ID
            meal_time: 餐次 (breakfast/lunch/dinner)
            reminder_time: 提醒时间 (格式: HH:MM 或 HH:MM:SS)，可选
            enabled: 是否启用，可选
        
        Returns:
            dict: 更新后的提醒设置
        """
        try:
            # 验证患者是否存在
            patient = self.patient_db.get_patient(patient_id)
            if not patient:
                return {
                    'success': False,
                    'error': f'患者ID {patient_id} 不存在'
                }
            
            # 验证餐次
            if meal_time not in ['breakfast', 'lunch', 'dinner']:
                return {
                    'success': False,
                    'error': f'无效的餐次: {meal_time}，必须是 breakfast/lunch/dinner'
                }
            
            # 验证时间格式
            if reminder_time is not None:
                try:
                    # 支持 HH:MM 或 HH:MM:SS 格式
                    if len(reminder_time.split(':')) == 2:
                        reminder_time = reminder_time + ':00'
                    
                    # 验证时间格式
                    datetime.strptime(reminder_time, '%H:%M:%S')
                except ValueError:
                    return {
                        'success': False,
                        'error': f'无效的时间格式: {reminder_time}，应为 HH:MM 或 HH:MM:SS'
                    }
            
            # 检查提醒是否存在
            check_query = """
                SELECT id FROM reminders
                WHERE patient_id = %s AND meal_time = %s
            """
            existing = self.db.execute_query(
                check_query,
                (patient_id, meal_time),
                fetch_one=True
            )
            
            if not existing:
                # 如果不存在，创建新的提醒设置
                insert_query = """
                    INSERT INTO reminders (patient_id, meal_time, reminder_time, enabled)
                    VALUES (%s, %s, %s, %s)
                """
                
                # 使用提供的时间或默认时间
                time_to_use = reminder_time if reminder_time is not None else self.default_times[meal_time]
                enabled_to_use = enabled if enabled is not None else True
                
                self.db.execute_query(
                    insert_query,
                    (patient_id, meal_time, time_to_use, enabled_to_use)
                )
            else:
                # 如果存在，更新提醒设置
                update_parts = []
                params = []
                
                if reminder_time is not None:
                    update_parts.append("reminder_time = %s")
                    params.append(reminder_time)
                
                if enabled is not None:
                    update_parts.append("enabled = %s")
                    params.append(enabled)
                
                if not update_parts:
                    return {
                        'success': False,
                        'error': '没有提供要更新的字段'
                    }
                
                # 添加更新时间
                update_parts.append("updated_at = CURRENT_TIMESTAMP")
                
                # 添加WHERE条件参数
                params.extend([patient_id, meal_time])
                
                update_query = f"""
                    UPDATE reminders
                    SET {', '.join(update_parts)}
                    WHERE patient_id = %s AND meal_time = %s
                """
                
                self.db.execute_query(update_query, tuple(params))
            
            # 查询更新后的提醒设置
            query = """
                SELECT 
                    id,
                    meal_time,
                    reminder_time,
                    enabled,
                    created_at,
                    updated_at
                FROM reminders
                WHERE patient_id = %s AND meal_time = %s
            """
            
            result = self.db.execute_query(
                query,
                (patient_id, meal_time),
                fetch_one=True
            )
            
            return {
                'success': True,
                'reminder': {
                    'id': result['id'],
                    'meal_time': result['meal_time'],
                    'meal_time_cn': self.meal_time_cn.get(result['meal_time'], result['meal_time']),
                    'reminder_time': str(result['reminder_time']),
                    'enabled': bool(result['enabled']),
                    'created_at': str(result['created_at']) if result['created_at'] else None,
                    'updated_at': str(result['updated_at']) if result['updated_at'] else None
                },
                'patient_name': patient['name']
            }
            
        except Exception as e:
            print(f"更新提醒设置错误: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_reminder_content(self, patient_id, meal_time):
        """
        获取指定餐次的提醒内容（包含该餐次应该食用的水果）
        
        Args:
            patient_id: 患者ID
            meal_time: 餐次 (breakfast/lunch/dinner)
        
        Returns:
            dict: 提醒内容
        """
        try:
            # 验证患者是否存在
            patient = self.patient_db.get_patient(patient_id)
            if not patient:
                return {
                    'success': False,
                    'error': f'患者ID {patient_id} 不存在'
                }
            
            # 验证餐次
            if meal_time not in ['breakfast', 'lunch', 'dinner']:
                return {
                    'success': False,
                    'error': f'无效的餐次: {meal_time}'
                }
            
            # 获取今日该餐次的饮食计划
            from datetime import date
            today = date.today().strftime('%Y-%m-%d')
            
            query = """
                SELECT 
                    fruit_name,
                    amount,
                    recommended_time,
                    nutrition_info,
                    notes
                FROM diet_plans
                WHERE patient_id = %s 
                    AND plan_date = %s 
                    AND meal_time = %s
                ORDER BY id
            """
            
            results = self.db.execute_query(
                query,
                (patient_id, today, meal_time),
                fetch_all=True
            )
            
            # 构建提醒内容
            meal_time_cn = self.meal_time_cn.get(meal_time, meal_time)
            
            if not results:
                message = f"您好，{patient['name']}！现在是{meal_time_cn}时间，但今天还没有生成饮食计划。请先生成今日计划。"
                fruits = []
            else:
                fruits = []
                for row in results:
                    fruits.append({
                        'fruit_name': row['fruit_name'],
                        'amount': row['amount'],
                        'recommended_time': str(row['recommended_time']),
                        'nutrition_info': row['nutrition_info'],
                        'notes': row['notes']
                    })
                
                # 构建提醒消息
                fruit_list = '、'.join([f"{f['fruit_name']}({f['amount']})" for f in fruits])
                message = f"您好，{patient['name']}！现在是{meal_time_cn}时间，建议食用：{fruit_list}。"
            
            return {
                'success': True,
                'content': {
                    'meal_time': meal_time,
                    'meal_time_cn': meal_time_cn,
                    'patient_name': patient['name'],
                    'message': message,
                    'fruits': fruits,
                    'has_plan': len(fruits) > 0
                }
            }
            
        except Exception as e:
            print(f"获取提醒内容错误: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _initialize_default_reminders(self, patient_id):
        """
        为患者初始化默认提醒设置
        
        Args:
            patient_id: 患者ID
        """
        try:
            insert_query = """
                INSERT INTO reminders (patient_id, meal_time, reminder_time, enabled)
                VALUES (%s, %s, %s, %s)
            """
            
            for meal_time, default_time in self.default_times.items():
                self.db.execute_query(
                    insert_query,
                    (patient_id, meal_time, default_time, True)
                )
            
            print(f"已为患者 {patient_id} 初始化默认提醒设置")
            
        except Exception as e:
            print(f"初始化默认提醒设置错误: {e}")
            raise
