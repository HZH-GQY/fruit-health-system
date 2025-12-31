# -*- coding: utf-8 -*-
"""
数据库性能优化工具
"""
from backend.database.db_mysql import MySQLDatabase


class DatabaseOptimizer:
    """数据库优化工具类"""
    
    def __init__(self):
        self.db = MySQLDatabase()
    
    def add_performance_indexes(self):
        """添加性能优化索引"""
        indexes = [
            # diet_plans表索引
            ("idx_diet_plans_patient_date", "CREATE INDEX idx_diet_plans_patient_date ON diet_plans(patient_id, plan_date)"),
            ("idx_diet_plans_date", "CREATE INDEX idx_diet_plans_date ON diet_plans(plan_date)"),
            
            # intake_records表索引
            ("idx_intake_records_patient", "CREATE INDEX idx_intake_records_patient ON intake_records(patient_id)"),
            ("idx_intake_records_consumed_at", "CREATE INDEX idx_intake_records_consumed_at ON intake_records(consumed_at)"),
            ("idx_intake_records_plan_item", "CREATE INDEX idx_intake_records_plan_item ON intake_records(plan_item_id)"),
            
            # reminders表索引
            ("idx_reminders_patient", "CREATE INDEX idx_reminders_patient ON reminders(patient_id)"),
            ("idx_reminders_enabled", "CREATE INDEX idx_reminders_enabled ON reminders(enabled)"),
        ]
        
        results = []
        for index_name, index_sql in indexes:
            try:
                # 检查索引是否已存在
                check_sql = """
                    SELECT COUNT(*) as count
                    FROM information_schema.statistics
                    WHERE table_schema = DATABASE()
                        AND table_name = %s
                        AND index_name = %s
                """
                
                # 从SQL中提取表名
                table_name = index_sql.split(' ON ')[1].split('(')[0].strip()
                
                result = self.db.execute_query(check_sql, (table_name, index_name), fetch_one=True)
                
                if result and result['count'] > 0:
                    results.append({
                        'success': True,
                        'sql': index_sql,
                        'skipped': True
                    })
                    print(f"○ 索引已存在，跳过: {index_name}")
                else:
                    # 索引不存在，创建它
                    self.db.execute_query(index_sql)
                    results.append({
                        'success': True,
                        'sql': index_sql,
                        'skipped': False
                    })
                    print(f"✓ 索引创建成功: {index_name}")
                    
            except Exception as e:
                results.append({
                    'success': False,
                    'sql': index_sql,
                    'error': str(e)
                })
                print(f"✗ 索引创建失败: {index_name} - {str(e)}")
        
        return results
    
    def analyze_tables(self):
        """分析表以优化查询性能"""
        tables = ['diet_plans', 'intake_records', 'reminders']
        
        results = []
        for table in tables:
            try:
                self.db.execute_query(f"ANALYZE TABLE {table}")
                results.append({
                    'success': True,
                    'table': table
                })
                print(f"✓ 表分析成功: {table}")
            except Exception as e:
                results.append({
                    'success': False,
                    'table': table,
                    'error': str(e)
                })
                print(f"✗ 表分析失败: {table} - {str(e)}")
        
        return results
    
    def cleanup_old_data(self, days=90):
        """清理旧数据（超过指定天数）"""
        try:
            # 清理旧的饮食计划（保留90天）
            delete_plans_sql = """
                DELETE FROM diet_plans 
                WHERE plan_date < DATE_SUB(CURDATE(), INTERVAL %s DAY)
            """
            self.db.execute_query(delete_plans_sql, (days,))
            
            # 清理旧的摄入记录（保留90天）
            delete_intake_sql = """
                DELETE FROM intake_records 
                WHERE DATE(consumed_at) < DATE_SUB(CURDATE(), INTERVAL %s DAY)
            """
            self.db.execute_query(delete_intake_sql, (days,))
            
            print(f"✓ 已清理超过{days}天的旧数据")
            return {'success': True, 'days': days}
            
        except Exception as e:
            print(f"✗ 清理旧数据失败: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def get_table_stats(self):
        """获取表统计信息"""
        try:
            stats_sql = """
                SELECT 
                    TABLE_NAME as table_name,
                    TABLE_ROWS as table_rows,
                    ROUND(DATA_LENGTH / 1024 / 1024, 2) as data_size_mb,
                    ROUND(INDEX_LENGTH / 1024 / 1024, 2) as index_size_mb
                FROM information_schema.TABLES
                WHERE TABLE_SCHEMA = DATABASE()
                    AND TABLE_NAME IN ('diet_plans', 'intake_records', 'reminders')
                ORDER BY TABLE_NAME
            """
            
            results = self.db.execute_query(stats_sql, fetch_all=True)
            
            print("\n=== 表统计信息 ===")
            for row in results:
                print(f"表: {row['table_name']}")
                print(f"  行数: {row['table_rows']}")
                print(f"  数据大小: {row['data_size_mb']} MB")
                print(f"  索引大小: {row['index_size_mb']} MB")
                print()
            
            return {'success': True, 'stats': results}
            
        except Exception as e:
            print(f"✗ 获取表统计信息失败: {str(e)}")
            return {'success': False, 'error': str(e)}


def optimize_database():
    """执行数据库优化"""
    print("开始数据库优化...")
    print("=" * 50)
    
    optimizer = DatabaseOptimizer()
    
    # 1. 添加索引
    print("\n1. 添加性能索引...")
    optimizer.add_performance_indexes()
    
    # 2. 分析表
    print("\n2. 分析表...")
    optimizer.analyze_tables()
    
    # 3. 获取统计信息
    print("\n3. 获取表统计信息...")
    optimizer.get_table_stats()
    
    # 4. 清理旧数据（可选，默认不执行）
    # print("\n4. 清理旧数据...")
    # optimizer.cleanup_old_data(days=90)
    
    print("\n" + "=" * 50)
    print("数据库优化完成！")


if __name__ == '__main__':
    optimize_database()
