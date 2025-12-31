# -*- coding: utf-8 -*-
"""
统计服务 - 生成饮食统计报告和历史记录
"""
from datetime import datetime, date, timedelta
from backend.database.db_mysql import MySQLDatabase
from backend.database.patient_db import PatientDatabase


class StatisticsService:
    def __init__(self):
        """初始化统计服务"""
        self.db = MySQLDatabase()
        self.patient_db = PatientDatabase()
    
    def get_weekly_completion_rate(self, patient_id):
        """
        计算本周的饮食计划完成率
        
        Args:
            patient_id: 患者ID
        
        Returns:
            dict: 本周完成率数据
        """
        try:
            # 验证患者是否存在
            patient = self.patient_db.get_patient(patient_id)
            if not patient:
                return {
                    'success': False,
                    'error': f'患者ID {patient_id} 不存在'
                }
            
            # 计算本周的日期范围（周一到今天）
            today = date.today()
            # 获取本周一的日期
            days_since_monday = today.weekday()  # 0=周一, 6=周日
            week_start = today - timedelta(days=days_since_monday)
            
            # 查询本周的计划总数
            plan_query = """
                SELECT COUNT(*) as total_planned
                FROM diet_plans
                WHERE patient_id = %s 
                    AND plan_date BETWEEN %s AND %s
            """
            
            plan_result = self.db.execute_query(
                plan_query,
                (patient_id, week_start, today),
                fetch_one=True
            )
            
            total_planned = plan_result['total_planned'] if plan_result else 0
            
            # 查询本周已完成的数量（有摄入记录的计划项）
            completed_query = """
                SELECT COUNT(DISTINCT ir.plan_item_id) as total_completed
                FROM intake_records ir
                INNER JOIN diet_plans dp ON ir.plan_item_id = dp.id
                WHERE ir.patient_id = %s 
                    AND dp.plan_date BETWEEN %s AND %s
                    AND ir.plan_item_id IS NOT NULL
            """
            
            completed_result = self.db.execute_query(
                completed_query,
                (patient_id, week_start, today),
                fetch_one=True
            )
            
            total_completed = completed_result['total_completed'] if completed_result else 0
            
            # 计算完成率
            if total_planned > 0:
                completion_rate = round((total_completed / total_planned) * 100, 2)
            else:
                completion_rate = 0.0
            
            # 查询每日完成情况
            daily_query = """
                SELECT 
                    dp.plan_date,
                    COUNT(DISTINCT dp.id) as planned,
                    COUNT(DISTINCT ir.plan_item_id) as completed
                FROM diet_plans dp
                LEFT JOIN intake_records ir ON dp.id = ir.plan_item_id
                WHERE dp.patient_id = %s 
                    AND dp.plan_date BETWEEN %s AND %s
                GROUP BY dp.plan_date
                ORDER BY dp.plan_date
            """
            
            daily_results = self.db.execute_query(
                daily_query,
                (patient_id, week_start, today),
                fetch_all=True
            )
            
            # 格式化每日数据
            daily_stats = []
            for row in daily_results:
                planned = row['planned']
                completed = row['completed']
                daily_rate = round((completed / planned) * 100, 2) if planned > 0 else 0.0
                
                daily_stats.append({
                    'date': str(row['plan_date']),
                    'planned': planned,
                    'completed': completed,
                    'completion_rate': daily_rate
                })
            
            return {
                'success': True,
                'week_start': str(week_start),
                'week_end': str(today),
                'total_planned': total_planned,
                'total_completed': total_completed,
                'completion_rate': completion_rate,
                'daily_stats': daily_stats,
                'patient_name': patient['name']
            }
            
        except Exception as e:
            print(f"计算本周完成率错误: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_top_fruits(self, patient_id, days=7):
        """
        获取最常食用的水果排行
        
        Args:
            patient_id: 患者ID
            days: 统计天数，默认7天
        
        Returns:
            dict: 常吃水果排行
        """
        try:
            # 验证患者是否存在
            patient = self.patient_db.get_patient(patient_id)
            if not patient:
                return {
                    'success': False,
                    'error': f'患者ID {patient_id} 不存在'
                }
            
            # 计算日期范围
            end_date = date.today()
            start_date = end_date - timedelta(days=days-1)
            
            # 查询水果食用次数
            query = """
                SELECT 
                    fruit_name,
                    COUNT(*) as count,
                    GROUP_CONCAT(DISTINCT DATE(consumed_at) ORDER BY consumed_at DESC SEPARATOR ',') as dates
                FROM intake_records
                WHERE patient_id = %s 
                    AND DATE(consumed_at) BETWEEN %s AND %s
                GROUP BY fruit_name
                ORDER BY count DESC, fruit_name
                LIMIT 10
            """
            
            results = self.db.execute_query(
                query,
                (patient_id, start_date, end_date),
                fetch_all=True
            )
            
            # 格式化结果
            top_fruits = []
            for row in results:
                top_fruits.append({
                    'fruit_name': row['fruit_name'],
                    'count': row['count'],
                    'dates': row['dates'].split(',') if row['dates'] else []
                })
            
            return {
                'success': True,
                'start_date': str(start_date),
                'end_date': str(end_date),
                'days': days,
                'top_fruits': top_fruits,
                'patient_name': patient['name']
            }
            
        except Exception as e:
            print(f"获取常吃水果排行错误: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_nutrition_summary(self, patient_id, days=7):
        """
        汇总营养摄入情况
        
        Args:
            patient_id: 患者ID
            days: 统计天数，默认7天
        
        Returns:
            dict: 营养摄入汇总
        """
        try:
            # 验证患者是否存在
            patient = self.patient_db.get_patient(patient_id)
            if not patient:
                return {
                    'success': False,
                    'error': f'患者ID {patient_id} 不存在'
                }
            
            # 计算日期范围
            end_date = date.today()
            start_date = end_date - timedelta(days=days-1)
            
            # 查询摄入记录总数
            total_query = """
                SELECT COUNT(*) as total_intake
                FROM intake_records
                WHERE patient_id = %s 
                    AND DATE(consumed_at) BETWEEN %s AND %s
            """
            
            total_result = self.db.execute_query(
                total_query,
                (patient_id, start_date, end_date),
                fetch_one=True
            )
            
            total_intake = total_result['total_intake'] if total_result else 0
            
            # 查询不同水果种类数
            variety_query = """
                SELECT COUNT(DISTINCT fruit_name) as fruit_variety
                FROM intake_records
                WHERE patient_id = %s 
                    AND DATE(consumed_at) BETWEEN %s AND %s
            """
            
            variety_result = self.db.execute_query(
                variety_query,
                (patient_id, start_date, end_date),
                fetch_one=True
            )
            
            fruit_variety = variety_result['fruit_variety'] if variety_result else 0
            
            # 查询每日平均摄入量
            daily_avg_query = """
                SELECT 
                    DATE(consumed_at) as date,
                    COUNT(*) as daily_count
                FROM intake_records
                WHERE patient_id = %s 
                    AND DATE(consumed_at) BETWEEN %s AND %s
                GROUP BY DATE(consumed_at)
            """
            
            daily_results = self.db.execute_query(
                daily_avg_query,
                (patient_id, start_date, end_date),
                fetch_all=True
            )
            
            # 计算平均值
            if daily_results:
                total_days_with_intake = len(daily_results)
                avg_daily_intake = round(total_intake / total_days_with_intake, 2)
            else:
                avg_daily_intake = 0.0
            
            # 查询按餐次分类的摄入情况
            meal_query = """
                SELECT 
                    dp.meal_time,
                    COUNT(*) as count
                FROM intake_records ir
                INNER JOIN diet_plans dp ON ir.plan_item_id = dp.id
                WHERE ir.patient_id = %s 
                    AND DATE(ir.consumed_at) BETWEEN %s AND %s
                    AND ir.plan_item_id IS NOT NULL
                GROUP BY dp.meal_time
            """
            
            meal_results = self.db.execute_query(
                meal_query,
                (patient_id, start_date, end_date),
                fetch_all=True
            )
            
            # 格式化餐次统计
            meal_time_cn = {
                'breakfast': '早餐',
                'lunch': '午餐',
                'dinner': '晚餐'
            }
            
            by_meal_time = {}
            for row in meal_results:
                meal_time = row['meal_time']
                by_meal_time[meal_time] = {
                    'meal_time_cn': meal_time_cn.get(meal_time, meal_time),
                    'count': row['count']
                }
            
            # 查询手动添加的记录数
            manual_query = """
                SELECT COUNT(*) as manual_count
                FROM intake_records
                WHERE patient_id = %s 
                    AND DATE(consumed_at) BETWEEN %s AND %s
                    AND is_manual = TRUE
            """
            
            manual_result = self.db.execute_query(
                manual_query,
                (patient_id, start_date, end_date),
                fetch_one=True
            )
            
            manual_count = manual_result['manual_count'] if manual_result else 0
            
            return {
                'success': True,
                'start_date': str(start_date),
                'end_date': str(end_date),
                'days': days,
                'summary': {
                    'total_intake': total_intake,
                    'fruit_variety': fruit_variety,
                    'avg_daily_intake': avg_daily_intake,
                    'by_meal_time': by_meal_time,
                    'manual_intake_count': manual_count
                },
                'patient_name': patient['name']
            }
            
        except Exception as e:
            print(f"汇总营养摄入错误: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_history(self, patient_id, days=7):
        """
        获取历史饮食记录
        
        Args:
            patient_id: 患者ID
            days: 查询天数，默认7天
        
        Returns:
            dict: 历史记录
        """
        try:
            # 验证患者是否存在
            patient = self.patient_db.get_patient(patient_id)
            if not patient:
                return {
                    'success': False,
                    'error': f'患者ID {patient_id} 不存在'
                }
            
            # 计算日期范围
            end_date = date.today()
            start_date = end_date - timedelta(days=days-1)
            
            # 查询历史计划和摄入记录
            query = """
                SELECT 
                    dp.plan_date,
                    dp.meal_time,
                    dp.fruit_name,
                    dp.amount,
                    dp.recommended_time,
                    dp.nutrition_info,
                    dp.notes,
                    dp.id as plan_item_id,
                    ir.id as intake_record_id,
                    ir.consumed_at
                FROM diet_plans dp
                LEFT JOIN intake_records ir ON dp.id = ir.plan_item_id
                WHERE dp.patient_id = %s 
                    AND dp.plan_date BETWEEN %s AND %s
                ORDER BY dp.plan_date DESC, 
                         FIELD(dp.meal_time, 'breakfast', 'lunch', 'dinner'),
                         dp.id
            """
            
            results = self.db.execute_query(
                query,
                (patient_id, start_date, end_date),
                fetch_all=True
            )
            
            # 按日期组织数据
            history_by_date = {}
            
            for row in results:
                plan_date = str(row['plan_date'])
                
                if plan_date not in history_by_date:
                    history_by_date[plan_date] = {
                        'date': plan_date,
                        'breakfast': [],
                        'lunch': [],
                        'dinner': [],
                        'total_planned': 0,
                        'total_completed': 0,
                        'completion_rate': 0.0
                    }
                
                meal_time = row['meal_time']
                is_completed = row['intake_record_id'] is not None
                
                history_by_date[plan_date][meal_time].append({
                    'plan_item_id': row['plan_item_id'],
                    'fruit_name': row['fruit_name'],
                    'amount': row['amount'],
                    'recommended_time': str(row['recommended_time']),
                    'nutrition_info': row['nutrition_info'],
                    'notes': row['notes'],
                    'is_completed': is_completed,
                    'intake_record_id': row['intake_record_id'],
                    'consumed_at': str(row['consumed_at']) if row['consumed_at'] else None
                })
                
                history_by_date[plan_date]['total_planned'] += 1
                if is_completed:
                    history_by_date[plan_date]['total_completed'] += 1
            
            # 计算每日完成率
            for date_key in history_by_date:
                day_data = history_by_date[date_key]
                if day_data['total_planned'] > 0:
                    day_data['completion_rate'] = round(
                        (day_data['total_completed'] / day_data['total_planned']) * 100,
                        2
                    )
            
            # 转换为列表并按日期排序
            history_list = sorted(
                history_by_date.values(),
                key=lambda x: x['date'],
                reverse=True
            )
            
            # 计算总体统计
            total_planned = sum(day['total_planned'] for day in history_list)
            total_completed = sum(day['total_completed'] for day in history_list)
            total_days = len(history_list)  # 有计划的天数
            overall_completion_rate = round(
                (total_completed / total_planned) * 100,
                2
            ) if total_planned > 0 else 0.0
            
            return {
                'success': True,
                'start_date': str(start_date),
                'end_date': str(end_date),
                'days': days,
                'history': history_list,
                'statistics': {
                    'total_days': total_days,
                    'total_planned': total_planned,
                    'total_completed': total_completed,
                    'overall_completion_rate': overall_completion_rate
                },
                'patient_name': patient['name']
            }
            
        except Exception as e:
            print(f"获取历史记录错误: {e}")
            return {
                'success': False,
                'error': str(e)
            }
