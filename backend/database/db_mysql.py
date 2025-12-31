"""
MySQL数据库连接和操作
"""
import pymysql
from pymysql.cursors import DictCursor
import os
from dotenv import load_dotenv

load_dotenv()

class MySQLDatabase:
    def __init__(self):
        """初始化MySQL数据库连接"""
        self.config = {
            'host': os.getenv('MYSQL_HOST', 'localhost'),
            'port': int(os.getenv('MYSQL_PORT', 3306)),
            'user': os.getenv('MYSQL_USER', 'root'),
            'password': os.getenv('MYSQL_PASSWORD', ''),
            'database': os.getenv('MYSQL_DATABASE', 'fruit_system'),
            'charset': 'utf8mb4',
            'cursorclass': DictCursor
        }
        
    def get_connection(self):
        """获取数据库连接"""
        try:
            connection = pymysql.connect(**self.config)
            return connection
        except Exception as e:
            print(f"❌ 数据库连接失败: {e}")
            raise
    
    def execute_query(self, query, params=None, fetch_one=False, fetch_all=False):
        """执行SQL查询"""
        connection = None
        try:
            connection = self.get_connection()
            with connection.cursor() as cursor:
                cursor.execute(query, params or ())
                
                if fetch_one:
                    result = cursor.fetchone()
                elif fetch_all:
                    result = cursor.fetchall()
                else:
                    connection.commit()
                    result = cursor.lastrowid
                
                return result
        except Exception as e:
            if connection:
                connection.rollback()
            print(f"❌ SQL执行失败: {e}")
            print(f"SQL: {query}")
            print(f"参数: {params}")
            raise
        finally:
            if connection:
                connection.close()
    
    def test_connection(self):
        """测试数据库连接"""
        try:
            connection = self.get_connection()
            print("✅ MySQL数据库连接成功")
            connection.close()
            return True
        except Exception as e:
            print(f"❌ MySQL数据库连接失败: {e}")
            return False

