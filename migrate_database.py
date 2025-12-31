#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
数据库迁移脚本 - 用于升级现有数据库到最新版本
"""
import os
import sys
from datetime import datetime
from backend.database.db_mysql import MySQLDatabase

def print_step(message):
    """打印步骤信息"""
    print(f"\n{'='*60}")
    print(f"  {message}")
    print(f"{'='*60}")

def check_table_exists(db, table_name):
    """检查表是否存在"""
    query = """
        SELECT COUNT(*) as count
        FROM information_schema.tables 
        WHERE table_schema = DATABASE()
        AND table_name = %s
    """
    result = db.execute_query(query, (table_name,), fetch_one=True)
    return result['count'] > 0 if result else False

def check_index_exists(db, table_name, index_name):
    """检查索引是否存在"""
    query = """
        SELECT COUNT(*) as count
        FROM information_schema.statistics
        WHERE table_schema = DATABASE()
        AND table_name = %s
        AND index_name = %s
    """
    result = db.execute_query(query, (table_name, index_name), fetch_one=True)
    return result['count'] > 0 if result else False

def migrate_diet_tables(db):
    """迁移饮食计划相关表"""
    print_step("步骤 1: 检查并创建饮食计划表")
    
    # 创建 diet_plans 表
    if not check_table_exists(db, 'diet_plans'):
        print("创建 diet_plans 表...")
        db.execute_query("""
            CREATE TABLE diet_plans (
                id INT AUTO_INCREMENT PRIMARY KEY,
                patient_id INT NOT NULL,
                plan_date DATE NOT NULL,
                meal_time ENUM('breakfast', 'lunch', 'dinner') NOT NULL,
                fruit_name VARCHAR(100) NOT NULL,
                quantity VARCHAR(50),
                calories DECIMAL(10,2),
                sugar_content DECIMAL(10,2),
                fiber_content DECIMAL(10,2),
                vitamin_c DECIMAL(10,2),
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE KEY unique_plan (patient_id, plan_date, meal_time, fruit_name)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        print("✅ diet_plans 表创建成功")
    else:
        print("✅ diet_plans 表已存在")
    
    # 创建 reminders 表
    if not check_table_exists(db, 'reminders'):
        print("创建 reminders 表...")
        db.execute_query("""
            CREATE TABLE reminders (
                id INT AUTO_INCREMENT PRIMARY KEY,
                patient_id INT NOT NULL,
                meal_time ENUM('breakfast', 'lunch', 'dinner') NOT NULL,
                reminder_time TIME NOT NULL,
                is_enabled BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                UNIQUE KEY unique_reminder (patient_id, meal_time)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        print("✅ reminders 表创建成功")
    else:
        print("✅ reminders 表已存在")
    
    # 创建 intake_records 表
    if not check_table_exists(db, 'intake_records'):
        print("创建 intake_records 表...")
        db.execute_query("""
            CREATE TABLE intake_records (
                id INT AUTO_INCREMENT PRIMARY KEY,
                patient_id INT NOT NULL,
                fruit_name VARCHAR(100) NOT NULL,
                quantity VARCHAR(50),
                intake_time DATETIME NOT NULL,
                meal_time ENUM('breakfast', 'lunch', 'dinner', 'snack'),
                calories DECIMAL(10,2),
                is_safe BOOLEAN DEFAULT TRUE,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        print("✅ intake_records 表创建成功")
    else:
        print("✅ intake_records 表已存在")

def migrate_indexes(db):
    """迁移性能优化索引"""
    print_step("步骤 2: 创建性能优化索引")
    
    indexes = [
        ('diet_plans', 'idx_patient_date', 'patient_id, plan_date'),
        ('diet_plans', 'idx_date', 'plan_date'),
        ('intake_records', 'idx_patient_consumed', 'patient_id, consumed_at'),
        ('intake_records', 'idx_consumed_at', 'consumed_at'),
        ('reminders', 'idx_patient_enabled', 'patient_id, enabled'),
        ('reminders', 'idx_reminder_time', 'reminder_time'),
    ]
    
    for table_name, index_name, columns in indexes:
        if check_table_exists(db, table_name):
            if not check_index_exists(db, table_name, index_name):
                print(f"创建索引 {index_name} on {table_name}...")
                db.execute_query(f"CREATE INDEX {index_name} ON {table_name} ({columns})")
                print(f"✅ 索引 {index_name} 创建成功")
            else:
                print(f"✅ 索引 {index_name} 已存在")
        else:
            print(f"⚠️  表 {table_name} 不存在，跳过索引创建")

def optimize_tables(db):
    """优化表"""
    print_step("步骤 3: 优化数据库表")
    
    tables = ['diet_plans', 'reminders', 'intake_records']
    for table in tables:
        if check_table_exists(db, table):
            print(f"优化表 {table}...")
            db.execute_query(f"OPTIMIZE TABLE {table}")
            print(f"✅ 表 {table} 优化完成")

def verify_migration(db):
    """验证迁移结果"""
    print_step("步骤 4: 验证迁移结果")
    
    # 检查表
    tables = ['diet_plans', 'reminders', 'intake_records']
    all_tables_exist = True
    for table in tables:
        exists = check_table_exists(db, table)
        status = "✅" if exists else "❌"
        print(f"{status} 表 {table}: {'存在' if exists else '不存在'}")
        if not exists:
            all_tables_exist = False
    
    # 检查索引
    indexes = [
        ('diet_plans', 'idx_patient_date'),
        ('diet_plans', 'idx_date'),
        ('intake_records', 'idx_patient_consumed'),
        ('intake_records', 'idx_consumed_at'),
        ('reminders', 'idx_patient_enabled'),
        ('reminders', 'idx_reminder_time'),
    ]
    
    all_indexes_exist = True
    for table_name, index_name in indexes:
        if check_table_exists(db, table_name):
            exists = check_index_exists(db, table_name, index_name)
            status = "✅" if exists else "❌"
            print(f"{status} 索引 {index_name} on {table_name}: {'存在' if exists else '不存在'}")
            if not exists:
                all_indexes_exist = False
    
    return all_tables_exist and all_indexes_exist

def main():
    """主函数"""
    print("\n" + "="*60)
    print("  数据库迁移脚本")
    print("  版本: 1.0.0")
    print("  日期:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("="*60)
    
    try:
        # 连接数据库
        print("\n连接数据库...")
        db = MySQLDatabase()
        print("✅ 数据库连接成功")
        
        # 执行迁移
        migrate_diet_tables(db)
        migrate_indexes(db)
        optimize_tables(db)
        
        # 验证迁移
        success = verify_migration(db)
        
        # 输出结果
        print_step("迁移完成")
        if success:
            print("✅ 所有迁移步骤成功完成！")
            print("\n数据库已升级到最新版本。")
            print("新功能包括：")
            print("  - 每日饮食计划管理")
            print("  - 智能提醒系统")
            print("  - 摄入记录追踪")
            print("  - 统计报告分析")
            print("  - 性能优化索引")
        else:
            print("⚠️  部分迁移步骤失败，请检查错误信息")
            return 1
        
        return 0
        
    except Exception as e:
        print(f"\n❌ 迁移失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
