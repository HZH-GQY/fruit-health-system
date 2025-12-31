# -*- coding: utf-8 -*-
"""
病人数据库操作 - MySQL版本
"""
from backend.database.db_mysql import MySQLDatabase
import json

class PatientDatabase:
    def __init__(self):
        self.db = MySQLDatabase()
    
    def get_all_patients(self):
        """获取所有病人"""
        query = """
            SELECT 
                p.id,
                p.name,
                p.age,
                p.gender,
                p.phone,
                p.created_at,
                GROUP_CONCAT(DISTINCT c.condition_name) as conditions,
                GROUP_CONCAT(DISTINCT a.allergy_name) as allergies,
                GROUP_CONCAT(DISTINCT r.restriction_name) as restrictions
            FROM patients p
            LEFT JOIN patient_conditions pc ON p.id = pc.patient_id
            LEFT JOIN conditions c ON pc.condition_id = c.id
            LEFT JOIN patient_allergies pa ON p.id = pa.patient_id
            LEFT JOIN allergies a ON pa.allergy_id = a.id
            LEFT JOIN patient_restrictions pr ON p.id = pr.patient_id
            LEFT JOIN restrictions r ON pr.restriction_id = r.id
            GROUP BY p.id
            ORDER BY p.id
        """
        
        patients = self.db.execute_query(query, fetch_all=True)
        
        # Format data
        result = []
        for patient in patients:
            result.append({
                'id': patient['id'],
                'name': patient['name'],
                'age': patient['age'],
                'gender': patient['gender'],
                'phone': patient['phone'],
                'conditions': patient['conditions'].split(',') if patient['conditions'] else [],
                'allergies': patient['allergies'].split(',') if patient['allergies'] else [],
                'restrictions': patient['restrictions'].split(',') if patient['restrictions'] else [],
                'created_at': str(patient['created_at']) if patient['created_at'] else None
            })
        
        return result
    
    def get_patient(self, patient_id):
        """Get patient by ID"""
        query = """
            SELECT 
                p.id,
                p.name,
                p.age,
                p.gender,
                p.phone,
                p.created_at,
                GROUP_CONCAT(DISTINCT c.condition_name) as conditions,
                GROUP_CONCAT(DISTINCT a.allergy_name) as allergies,
                GROUP_CONCAT(DISTINCT r.restriction_name) as restrictions
            FROM patients p
            LEFT JOIN patient_conditions pc ON p.id = pc.patient_id
            LEFT JOIN conditions c ON pc.condition_id = c.id
            LEFT JOIN patient_allergies pa ON p.id = pa.patient_id
            LEFT JOIN allergies a ON pa.allergy_id = a.id
            LEFT JOIN patient_restrictions pr ON p.id = pr.patient_id
            LEFT JOIN restrictions r ON pr.restriction_id = r.id
            WHERE p.id = %s
            GROUP BY p.id
        """
        
        patient = self.db.execute_query(query, (patient_id,), fetch_one=True)
        
        if not patient:
            return None
        
        return {
            'id': patient['id'],
            'name': patient['name'],
            'age': patient['age'],
            'gender': patient['gender'],
            'phone': patient['phone'],
            'conditions': patient['conditions'].split(',') if patient['conditions'] else [],
            'allergies': patient['allergies'].split(',') if patient['allergies'] else [],
            'restrictions': patient['restrictions'].split(',') if patient['restrictions'] else [],
            'created_at': str(patient['created_at']) if patient['created_at'] else None
        }
    
    def add_patient(self, patient_data):
        """Add new patient"""
        query = """
            INSERT INTO patients (name, age, gender, phone)
            VALUES (%s, %s, %s, %s)
        """
        
        patient_id = self.db.execute_query(
            query,
            (
                patient_data['name'],
                patient_data['age'],
                patient_data.get('gender', 'Unknown'),
                patient_data.get('phone', '')
            )
        )
        
        if 'conditions' in patient_data and patient_data['conditions']:
            for condition in patient_data['conditions']:
                self._add_patient_condition(patient_id, condition)
        
        if 'allergies' in patient_data and patient_data['allergies']:
            for allergy in patient_data['allergies']:
                self._add_patient_allergy(patient_id, allergy)
        
        if 'restrictions' in patient_data and patient_data['restrictions']:
            for restriction in patient_data['restrictions']:
                self._add_patient_restriction(patient_id, restriction)
        
        return self.get_patient(patient_id)
    
    def update_patient(self, patient_id, patient_data):
        """Update patient"""
        query = """
            UPDATE patients 
            SET name = %s, age = %s, gender = %s, phone = %s
            WHERE id = %s
        """
        
        self.db.execute_query(
            query,
            (
                patient_data['name'],
                patient_data['age'],
                patient_data.get('gender', 'Unknown'),
                patient_data.get('phone', ''),
                patient_id
            )
        )
        
        self._delete_patient_relations(patient_id)
        
        if 'conditions' in patient_data:
            for condition in patient_data['conditions']:
                self._add_patient_condition(patient_id, condition)
        
        if 'allergies' in patient_data:
            for allergy in patient_data['allergies']:
                self._add_patient_allergy(patient_id, allergy)
        
        if 'restrictions' in patient_data:
            for restriction in patient_data['restrictions']:
                self._add_patient_restriction(patient_id, restriction)
        
        return self.get_patient(patient_id)
    
    def delete_patient(self, patient_id):
        """Delete patient"""
        self._delete_patient_relations(patient_id)
        query = "DELETE FROM patients WHERE id = %s"
        self.db.execute_query(query, (patient_id,))
        return True
    
    def _add_patient_condition(self, patient_id, condition_name):
        """Add patient condition"""
        condition_id = self._get_or_create_condition(condition_name)
        query = """
            INSERT INTO patient_conditions (patient_id, condition_id)
            VALUES (%s, %s)
        """
        self.db.execute_query(query, (patient_id, condition_id))
    
    def _add_patient_allergy(self, patient_id, allergy_name):
        """Add patient allergy"""
        allergy_id = self._get_or_create_allergy(allergy_name)
        query = """
            INSERT INTO patient_allergies (patient_id, allergy_id)
            VALUES (%s, %s)
        """
        self.db.execute_query(query, (patient_id, allergy_id))
    
    def _add_patient_restriction(self, patient_id, restriction_name):
        """Add patient restriction"""
        restriction_id = self._get_or_create_restriction(restriction_name)
        query = """
            INSERT INTO patient_restrictions (patient_id, restriction_id)
            VALUES (%s, %s)
        """
        self.db.execute_query(query, (patient_id, restriction_id))
    
    def _get_or_create_condition(self, condition_name):
        """Get or create condition"""
        query = "SELECT id FROM conditions WHERE condition_name = %s"
        result = self.db.execute_query(query, (condition_name,), fetch_one=True)
        
        if result:
            return result['id']
        
        query = "INSERT INTO conditions (condition_name) VALUES (%s)"
        return self.db.execute_query(query, (condition_name,))
    
    def _get_or_create_allergy(self, allergy_name):
        """Get or create allergy"""
        query = "SELECT id FROM allergies WHERE allergy_name = %s"
        result = self.db.execute_query(query, (allergy_name,), fetch_one=True)
        
        if result:
            return result['id']
        
        query = "INSERT INTO allergies (allergy_name) VALUES (%s)"
        return self.db.execute_query(query, (allergy_name,))
    
    def _get_or_create_restriction(self, restriction_name):
        """Get or create restriction"""
        query = "SELECT id FROM restrictions WHERE restriction_name = %s"
        result = self.db.execute_query(query, (restriction_name,), fetch_one=True)
        
        if result:
            return result['id']
        
        query = "INSERT INTO restrictions (restriction_name) VALUES (%s)"
        return self.db.execute_query(query, (restriction_name,))
    
    def _delete_patient_relations(self, patient_id):
        """Delete all patient relations"""
        queries = [
            "DELETE FROM patient_conditions WHERE patient_id = %s",
            "DELETE FROM patient_allergies WHERE patient_id = %s",
            "DELETE FROM patient_restrictions WHERE patient_id = %s"
        ]
        
        for query in queries:
            self.db.execute_query(query, (patient_id,))