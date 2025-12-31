"""
初始化每日饮食计划与提醒功能的数据库表
运行此脚本来创建 diet_plans, reminders, intake_records 表
"""
import pymysql
import os
from dotenv import load_dotenv

load_dotenv()

def init_diet_tables():
    """初始化饮食计划相关数据库表"""
    print("=" * 60)
    print("开始初始化每日饮食计划与提醒数据库表...")
    print("=" * 60)
    
    # 数据库配置
    config = {
        'host': os.getenv('MYSQL_HOST', 'localhost'),
        'port': int(os.getenv('MYSQL_PORT', 3306)),
        'user': os.getenv('MYSQL_USER', 'root'),
        'password': os.getenv('MYSQL_PASSWORD', ''),
        'database': os.getenv('MYSQL_DATABASE', 'fruit_system'),
        'charset': 'utf8mb4'
    }
    
    try:
        # 连接MySQL数据库
        print(f"\n1. 连接MySQL数据库...")
        print(f"   主机: {config['host']}:{config['port']}")
        print(f"   数据库: {config['database']}")
        print(f"   用户: {config['user']}")
        
        connection = pymysql.connect(**config)
        cursor = connection.cursor()
        
        print("   ✅ 连接成功")
        
        # 读取SQL文件
        print("\n2. 读取SQL脚本...")
        with open('diet_tables_schema.sql', 'r', encoding='utf-8') as f:
            sql_script = f.read()
        
        # 分割SQL语句
        sql_commands = []
        current_command = []
        
        for line in sql_script.split('\n'):
            # 跳过注释和空行
            line = line.strip()
            if not line or line.startswith('--'):
                continue
            
            current_command.append(line)
            
            # 如果遇到分号，表示一条SQL语句结束
            if line.endswith(';'):
                sql_commands.append(' '.join(current_command))
                current_command = []
        
        print(f"   ✅ 共读取 {len(sql_commands)} 条SQL语句")
        
        # 执行SQL语句
        print("\n3. 执行SQL语句...")
        success_count = 0
        error_count = 0
        
        for i, command in enumerate(sql_commands, 1):
            try:
                # 跳过空命令
                if not command.strip():
                    continue
                
                cursor.execute(command)
                connection.commit()
                success_count += 1
                
                # 显示进度
                if i % 5 == 0:
                    print(f"   进度: {i}/{len(sql_commands)}")
                
            except Exception as e:
                error_count += 1
                # 只显示重要错误
                if 'already exists' not in str(e).lower():
                    print(f"   ⚠️  语句 {i} 执行失败: {e}")
        
        print(f"\n   ✅ 成功执行: {success_count} 条")
        if error_count > 0:
            print(f"   ⚠️  失败: {error_count} 条（可能是表已存在）")
        
        # 验证数据
        print("\n4. 验证表创建...")
        
        # 检查 diet_plans 表
        cursor.execute("SHOW TABLES LIKE 'diet_plans'")
        if cursor.fetchone():
            cursor.execute("SELECT COUNT(*) FROM diet_plans")
            count = cursor.fetchone()[0]
            print(f"   ✅ diet_plans 表已创建 (当前记录数: {count})")
        else:
            print(f"   ❌ diet_plans 表创建失败")
        
        # 检查 reminders 表
        cursor.execute("SHOW TABLES LIKE 'reminders'")
        if cursor.fetchone():
            cursor.execute("SELECT COUNT(*) FROM reminders")
            count = cursor.fetchone()[0]
            print(f"   ✅ reminders 表已创建 (当前记录数: {count})")
            
            # 显示提醒设置
            cursor.execute("""
                SELECT 
                    p.name,
                    r.meal_time,
                    r.reminder_time,
                    r.enabled
                FROM reminders r
                JOIN patients p ON r.patient_id = p.id
                ORDER BY p.id, 
                    FIELD(r.meal_time, 'breakfast', 'lunch', 'dinner')
            """)
            reminders = cursor.fetchall()
            if reminders:
                print("\n   默认提醒设置:")
                current_patient = None
                for reminder in reminders:
                    if current_patient != reminder[0]:
                        current_patient = reminder[0]
                        print(f"\n      {current_patient}:")
                    meal_time_cn = {
                        'breakfast': '早餐',
                        'lunch': '午餐',
                        'dinner': '晚餐'
                    }.get(reminder[1], reminder[1])
                    enabled_text = '启用' if reminder[3] else '禁用'
                    print(f"         {meal_time_cn}: {reminder[2]} ({enabled_text})")
        else:
            print(f"   ❌ reminders 表创建失败")
        
        # 检查 intake_records 表
        cursor.execute("SHOW TABLES LIKE 'intake_records'")
        if cursor.fetchone():
            cursor.execute("SELECT COUNT(*) FROM intake_records")
            count = cursor.fetchone()[0]
            print(f"\n   ✅ intake_records 表已创建 (当前记录数: {count})")
        else:
            print(f"   ❌ intake_records 表创建失败")
        
        # 显示表结构
        print("\n5. 表结构信息...")
        
        for table in ['diet_plans', 'reminders', 'intake_records']:
            cursor.execute(f"SHOW COLUMNS FROM {table}")
            columns = cursor.fetchall()
            print(f"\n   {table} 表字段:")
            for col in columns:
                print(f"      - {col[0]} ({col[1]})")
        
        cursor.close()
        connection.close()
        
        print("\n" + "=" * 60)
        print("✅ 每日饮食计划与提醒数据库表初始化完成！")
        print("=" * 60)
        print("\n创建的表:")
        print("  1. diet_plans - 饮食计划表")
        print("  2. reminders - 提醒设置表")
        print("  3. intake_records - 摄入记录表")
        print("\n下一步:")
        print("  1. 实现后端服务 (DietPlanService, ReminderService, etc.)")
        print("  2. 实现API端点")
        print("  3. 实现前端页面")
        print("\n")
        
        return True
        
    except pymysql.Error as e:
        print(f"\n❌ 数据库错误: {e}")
        print("\n请检查:")
        print("1. MySQL服务是否已启动")
        print("2. .env 文件中的数据库配置是否正确")
        print("3. fruit_system 数据库是否已创建（运行 init_database.py）")
        print("4. 数据库用户是否有足够的权限")
        return False
        
    except FileNotFoundError:
        print("\n❌ 找不到 diet_tables_schema.sql 文件")
        print("请确保该文件在当前目录下")
        return False
        
    except Exception as e:
        print(f"\n❌ 未知错误: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    init_diet_tables()
