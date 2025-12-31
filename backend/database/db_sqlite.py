"""
SQLite数据库管理
"""
import sqlite3
import json
import os
from datetime import datetime

class PatientDatabase:
    def __init__(self, db_file='data/patients.db'):
        self.db_file = db_file
        self._ensure_db_exists()
        self._init_database()
    
    def _ensure_db_exists(self):
        """确保数据库目录存在"""
        os.makedirs(os.path.dirname(self.db_file), exist_ok=True)
    
    def _get_connection(self):
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_file)
        conn.row_factory = sqlite3.Row  # 使结果可以像字典一样访问
        return conn
    
    def _init_database(self):
        """初始化数据库表"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # 创建病人表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER NOT NULL,
                gender TEXT,
                phone TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建疾病表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conditions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                condition_name TEXT NOT NULL,
                FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE
            )
        ''')
        
        # 创建过敏史表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS allergies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                allergy_name TEXT NOT NULL,
                FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE
            )
        ''')
        
        # 创建饮食限制表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS restrictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                restriction_name TEXT NOT NULL,
                FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE
            )
        ''')
        
        conn.commit()
        
        # 检查是否需要插入示例数据
        cursor.execute('SELECT COUNT(*) FROM patients')
        if cursor.fetchone()[0] == 0:
            self._insert_sample_data(conn)
        
        conn.close()
    
    def _insert_sample_data(self, conn):
        """插入示例数据"""
        cursor = conn.cursor()
        
        # 示例病人1：张三
        cursor.execute('''
            INSERT INTO patients (name, age, gender, phone)
            VALUES (?, ?, ?, ?)
        ''', ('张三', 65, '男', '13800138001'))
        patient1_id = cursor.lastrowid
        
        cursor.execute('INSERT INTO conditions (patient_id, condition_name) VALUES (?, ?)', 
                      (patient1_id, '糖尿病'))
        cursor.execute('INSERT INTO conditions (patient_id, condition_name) VALUES (?, ?)', 
                      (patient1_id, '高血压'))
        cursor.execute('INSERT INTO allergies (patient_id, allergy_name) VALUES (?, ?)', 