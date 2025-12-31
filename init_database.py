"""
初始化MySQL数据库
运行此脚本来创建数据库表和插入示例数据
"""
import pymysql
import os
from dotenv import load_dotenv

load_dotenv()

def init_database():
    """初始化数据库"""
    print("=" * 60)
    print("开始初始化MySQL数据库...")
    print("=" * 60)
    
    # 数据库配置
    config = {
        'host': os.getenv('MYSQL_HOST', 'localhost'),
        'port': int(os.getenv('MYSQL_PORT', 3306)),
        'user': os.getenv('MYSQL_USER', 'root'),
        'password': os.getenv('MYSQL_PASSWORD', ''),
        'charset': 'utf8mb4'
    }
    
    try:
        # 连接MySQL（不指定数据库）
        print(f"\n1. 连接MySQL服务器...")
        print(f"   主机: {config['host']}:{config['port']}")
        print(f"   用户: {config['user']}")
        
        connection = pymysql.connect(**config)
        cursor = connection.cursor()
        
        print("   ✅ 连接成功")
        
        # 读取SQL文件
        print("\n2. 读取SQL脚本...")
        with open('database_schema.sql', 'r', encoding='utf-8') as f:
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
                if i % 10 == 0:
                    print(f"   进度: {i}/{len(sql_commands)}")
                
            except Exception as e:
                error_count += 1
                # 只显示重要错误
                if 'already exists' not in str(e).lower():
                    print(f"   ⚠️  语句 {i} 执行失败: {e}")
        
        print(f"\n   ✅ 成功执行: {success_count} 条")
        if error_count > 0:
            print(f"   ⚠️  失败: {error_count} 条")
        
        # 验证数据
        print("\n4. 验证数据...")
        cursor.execute("USE fruit_system")
        
        # 检查表
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print(f"   ✅ 创建了 {len(tables)} 个表:")
        for table in tables:
            print(f"      - {table[0]}")
        
        # 检查病人数据
        cursor.execute("SELECT COUNT(*) FROM patients")
        patient_count = cursor.fetchone()[0]
        print(f"\n   ✅ 插入了 {patient_count} 个病人")
        
        # 显示病人列表
        cursor.execute("""
            SELECT 
                p.id,
                p.name,
                p.age,
                GROUP_CONCAT(DISTINCT c.condition_name) as conditions
            FROM patients p
            LEFT JOIN patient_conditions pc ON p.id = pc.patient_id
            LEFT JOIN conditions c ON pc.condition_id = c.id
            GROUP BY p.id
        """)
        
        patients = cursor.fetchall()
        print("\n   病人列表:")
        for patient in patients:
            conditions = patient[3] if patient[3] else '无'
            print(f"      {patient[0]}. {patient[1]} ({patient[2]}岁) - {conditions}")
        
        cursor.close()
        connection.close()
        
        print("\n" + "=" * 60)
        print("✅ 数据库初始化完成！")
        print("=" * 60)
        print("\n下一步:")
        print("1. 确认 .env 文件中的数据库配置正确")
        print("2. 运行 python run.py 启动服务")
        print("3. 访问 http://localhost:5000")
        print("\n")
        
        return True
        
    except pymysql.Error as e:
        print(f"\n❌ 数据库错误: {e}")
        print("\n请检查:")
        print("1. MySQL服务是否已启动")
        print("2. .env 文件中的数据库配置是否正确")
        print("3. 数据库用户是否有足够的权限")
        return False
        
    except FileNotFoundError:
        print("\n❌ 找不到 database_schema.sql 文件")
        print("请确保该文件在当前目录下")
        return False
        
    except Exception as e:
        print(f"\n❌ 未知错误: {e}")
        return False

if __name__ == '__main__':
    init_database()
