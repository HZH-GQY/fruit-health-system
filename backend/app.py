from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import os
import sys
from dotenv import load_dotenv

# 添加backend目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.recommendation_service import RecommendationService
from services.detection_service import DetectionService
from services.alert_service import AlertService
from services.chat_service import ChatService
from services.diet_plan_service import DietPlanService
from services.reminder_service import ReminderService
from services.intake_record_service import IntakeRecordService
from services.statistics_service import StatisticsService
from database.patient_db import PatientDatabase

load_dotenv()

app = Flask(__name__, 
            template_folder='../frontend',
            static_folder='../frontend',
            static_url_path='')
CORS(app)

# 初始化服务
db = PatientDatabase()
recommendation_service = RecommendationService()
detection_service = DetectionService()
alert_service = AlertService()
chat_service = ChatService()
diet_plan_service = DietPlanService()
reminder_service = ReminderService()
intake_record_service = IntakeRecordService()
statistics_service = StatisticsService()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/patients', methods=['GET'])
def get_patients():
    """获取所有病人列表"""
    patients = db.get_all_patients()
    return jsonify(patients)

@app.route('/api/patient/<int:patient_id>', methods=['GET'])
def get_patient(patient_id):
    """获取病人详细信息"""
    patient = db.get_patient(patient_id)
    if patient:
        return jsonify(patient)
    return jsonify({'error': '病人不存在'}), 404

@app.route('/api/recommend', methods=['POST'])
def recommend_fruits():
    """AI推荐适合的水果"""
    data = request.json
    patient_id = data.get('patient_id')
    
    patient = db.get_patient(patient_id)
    if not patient:
        return jsonify({'error': '病人不存在'}), 404
    
    recommendations = recommendation_service.get_recommendations(patient)
    return jsonify(recommendations)

@app.route('/api/detect', methods=['POST'])
def detect_fruit():
    """检测图像中的水果"""
    if 'image' not in request.files:
        return jsonify({'error': '未上传图像'}), 400
    
    image = request.files['image']
    result = detection_service.detect(image)
    return jsonify(result)

@app.route('/api/check-safety', methods=['POST'])
def check_safety():
    """检查水果对病人是否安全"""
    data = request.json
    patient_id = data.get('patient_id')
    fruit_name = data.get('fruit_name')
    
    patient = db.get_patient(patient_id)
    if not patient:
        return jsonify({'error': '病人不存在'}), 404
    
    safety_result = alert_service.check_fruit_safety(patient, fruit_name)
    return jsonify(safety_result)

@app.route('/api/patient', methods=['POST'])
def add_patient():
    """添加新病人"""
    try:
        data = request.json
        
        # 验证必填字段
        if not data.get('name'):
            return jsonify({'error': '病人姓名不能为空'}), 400
        if not data.get('age'):
            return jsonify({'error': '病人年龄不能为空'}), 400
        
        # 添加病人
        patient = db.add_patient(data)
        
        return jsonify({
            'success': True,
            'message': '病人添加成功',
            'patient': patient
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/patient/<int:patient_id>', methods=['DELETE'])
def delete_patient(patient_id):
    """删除病人"""
    try:
        patient = db.get_patient(patient_id)
        if not patient:
            return jsonify({'error': '病人不存在'}), 404
        
        db.delete_patient(patient_id)
        
        return jsonify({
            'success': True,
            'message': f'病人 {patient["name"]} 已删除'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/patient/<int:patient_id>', methods=['PUT'])
def update_patient(patient_id):
    """更新病人信息"""
    try:
        patient = db.get_patient(patient_id)
        if not patient:
            return jsonify({'error': '病人不存在'}), 404
        
        data = request.json
        updated_patient = db.update_patient(patient_id, data)
        
        return jsonify({
            'success': True,
            'message': '病人信息更新成功',
            'patient': updated_patient
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    """AI chat endpoint"""
    try:
        data = request.json
        message = data.get('message')
        conversation_history = data.get('history', [])
        patient_id = data.get('patient_id')
        
        if not message:
            return jsonify({'error': 'Message is required'}), 400
        
        # Get patient context if provided
        patient_context = None
        if patient_id:
            patient_context = db.get_patient(patient_id)
        
        # Get AI response
        response = chat_service.chat(message, conversation_history, patient_context)
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat/suggestions', methods=['GET'])
def get_chat_suggestions():
    """Get quick question suggestions"""
    try:
        suggestions = chat_service.get_quick_suggestions()
        return jsonify({'suggestions': suggestions})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ==================== 饮食计划API端点 ====================

@app.route('/api/diet-plan/today', methods=['GET'])
def get_today_diet_plan():
    """获取今日饮食计划"""
    try:
        # 获取并验证patient_id参数
        patient_id = request.args.get('patient_id')
        if not patient_id:
            return jsonify({
                'success': False,
                'error': '缺少必需参数: patient_id'
            }), 400
        
        try:
            patient_id = int(patient_id)
        except ValueError:
            return jsonify({
                'success': False,
                'error': 'patient_id必须是整数'
            }), 400
        
        # 验证病人是否存在
        patient = db.get_patient(patient_id)
        if not patient:
            return jsonify({
                'success': False,
                'error': f'病人ID {patient_id} 不存在'
            }), 404
        
        # 获取今日计划
        result = diet_plan_service.get_current_plan(patient_id)
        
        # 如果没有计划，自动生成一个
        if result['success'] and not result.get('plan'):
            result = diet_plan_service.generate_daily_plan(patient_id)
        
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

@app.route('/api/diet-plan/generate', methods=['POST'])
def generate_diet_plan():
    """生成指定日期的饮食计划"""
    try:
        data = request.json
        if not data:
            return jsonify({
                'success': False,
                'error': '请求体不能为空'
            }), 400
        
        # 验证patient_id
        patient_id = data.get('patient_id')
        if not patient_id:
            return jsonify({
                'success': False,
                'error': '缺少必需参数: patient_id'
            }), 400
        
        try:
            patient_id = int(patient_id)
        except (ValueError, TypeError):
            return jsonify({
                'success': False,
                'error': 'patient_id必须是整数'
            }), 400
        
        # 验证病人是否存在
        patient = db.get_patient(patient_id)
        if not patient:
            return jsonify({
                'success': False,
                'error': f'病人ID {patient_id} 不存在'
            }), 404
        
        # 获取日期参数（可选）
        plan_date = data.get('date')
        
        # 验证日期格式（如果提供）
        if plan_date:
            try:
                from datetime import datetime
                datetime.strptime(plan_date, '%Y-%m-%d')
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': '日期格式错误，应为 YYYY-MM-DD'
                }), 400
        
        # 检查是否需要重新生成
        regenerate = data.get('regenerate', False)
        
        if regenerate:
            result = diet_plan_service.regenerate_plan(patient_id, plan_date)
        else:
            result = diet_plan_service.generate_daily_plan(patient_id, plan_date)
        
        if result['success']:
            return jsonify(result)
        else:
            # 如果是因为计划已存在，返回409状态码
            if '已存在' in result.get('error', ''):
                return jsonify(result), 409
            return jsonify(result), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

@app.route('/api/diet-plan/history', methods=['GET'])
def get_diet_plan_history():
    """获取历史饮食计划"""
    try:
        # 获取并验证patient_id参数
        patient_id = request.args.get('patient_id')
        if not patient_id:
            return jsonify({
                'success': False,
                'error': '缺少必需参数: patient_id'
            }), 400
        
        try:
            patient_id = int(patient_id)
        except ValueError:
            return jsonify({
                'success': False,
                'error': 'patient_id必须是整数'
            }), 400
        
        # 验证病人是否存在
        patient = db.get_patient(patient_id)
        if not patient:
            return jsonify({
                'success': False,
                'error': f'病人ID {patient_id} 不存在'
            }), 404
        
        # 获取天数参数（可选，默认7天）
        days = request.args.get('days', '7')
        try:
            days = int(days)
            if days < 1 or days > 90:
                return jsonify({
                    'success': False,
                    'error': 'days参数必须在1-90之间'
                }), 400
        except ValueError:
            return jsonify({
                'success': False,
                'error': 'days参数必须是整数'
            }), 400
        
        # 获取历史记录
        from datetime import datetime, timedelta
        history = []
        
        for i in range(days):
            target_date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
            plan_result = diet_plan_service.get_plan_by_date(patient_id, target_date)
            
            if plan_result['success'] and plan_result.get('plan'):
                history.append({
                    'date': target_date,
                    'plan': plan_result['plan']
                })
        
        return jsonify({
            'success': True,
            'history': history,
            'patient_name': patient['name'],
            'days': days
        })
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

# ==================== 提醒API端点 ====================

@app.route('/api/reminders', methods=['GET'])
def get_reminders():
    """获取提醒设置"""
    try:
        # 获取并验证patient_id参数
        patient_id = request.args.get('patient_id')
        if not patient_id:
            return jsonify({
                'success': False,
                'error': '缺少必需参数: patient_id'
            }), 400
        
        try:
            patient_id = int(patient_id)
        except ValueError:
            return jsonify({
                'success': False,
                'error': 'patient_id必须是整数'
            }), 400
        
        # 验证病人是否存在
        patient = db.get_patient(patient_id)
        if not patient:
            return jsonify({
                'success': False,
                'error': f'病人ID {patient_id} 不存在'
            }), 404
        
        # 获取提醒设置
        result = reminder_service.get_reminders(patient_id)
        
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

@app.route('/api/reminders/<meal_time>', methods=['PUT'])
def update_reminder(meal_time):
    """更新提醒设置"""
    try:
        data = request.json
        if not data:
            return jsonify({
                'success': False,
                'error': '请求体不能为空'
            }), 400
        
        # 验证patient_id
        patient_id = data.get('patient_id')
        if not patient_id:
            return jsonify({
                'success': False,
                'error': '缺少必需参数: patient_id'
            }), 400
        
        try:
            patient_id = int(patient_id)
        except (ValueError, TypeError):
            return jsonify({
                'success': False,
                'error': 'patient_id必须是整数'
            }), 400
        
        # 验证病人是否存在
        patient = db.get_patient(patient_id)
        if not patient:
            return jsonify({
                'success': False,
                'error': f'病人ID {patient_id} 不存在'
            }), 404
        
        # 验证meal_time
        if meal_time not in ['breakfast', 'lunch', 'dinner']:
            return jsonify({
                'success': False,
                'error': f'无效的餐次: {meal_time}，必须是 breakfast/lunch/dinner'
            }), 400
        
        # 获取可选参数
        reminder_time = data.get('time')
        enabled = data.get('enabled')
        
        # 验证至少提供一个更新字段
        if reminder_time is None and enabled is None:
            return jsonify({
                'success': False,
                'error': '必须提供 time 或 enabled 参数'
            }), 400
        
        # 验证enabled类型
        if enabled is not None and not isinstance(enabled, bool):
            return jsonify({
                'success': False,
                'error': 'enabled参数必须是布尔值'
            }), 400
        
        # 更新提醒设置
        result = reminder_service.update_reminder(
            patient_id=patient_id,
            meal_time=meal_time,
            reminder_time=reminder_time,
            enabled=enabled
        )
        
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

@app.route('/api/reminders/content/<meal_time>', methods=['GET'])
def get_reminder_content(meal_time):
    """获取提醒内容"""
    try:
        # 获取并验证patient_id参数
        patient_id = request.args.get('patient_id')
        if not patient_id:
            return jsonify({
                'success': False,
                'error': '缺少必需参数: patient_id'
            }), 400
        
        try:
            patient_id = int(patient_id)
        except ValueError:
            return jsonify({
                'success': False,
                'error': 'patient_id必须是整数'
            }), 400
        
        # 验证病人是否存在
        patient = db.get_patient(patient_id)
        if not patient:
            return jsonify({
                'success': False,
                'error': f'病人ID {patient_id} 不存在'
            }), 404
        
        # 验证meal_time
        if meal_time not in ['breakfast', 'lunch', 'dinner']:
            return jsonify({
                'success': False,
                'error': f'无效的餐次: {meal_time}，必须是 breakfast/lunch/dinner'
            }), 400
        
        # 获取提醒内容
        result = reminder_service.get_reminder_content(patient_id, meal_time)
        
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

# ==================== 摄入记录API端点 ====================

@app.route('/api/intake/mark', methods=['POST'])
def mark_intake():
    """标记计划中的水果为已食用"""
    try:
        data = request.json
        if not data:
            return jsonify({
                'success': False,
                'error': '请求体不能为空'
            }), 400
        
        # 验证patient_id
        patient_id = data.get('patient_id')
        if not patient_id:
            return jsonify({
                'success': False,
                'error': '缺少必需参数: patient_id'
            }), 400
        
        try:
            patient_id = int(patient_id)
        except (ValueError, TypeError):
            return jsonify({
                'success': False,
                'error': 'patient_id必须是整数'
            }), 400
        
        # 验证plan_item_id
        plan_item_id = data.get('plan_item_id')
        if not plan_item_id:
            return jsonify({
                'success': False,
                'error': '缺少必需参数: plan_item_id'
            }), 400
        
        try:
            plan_item_id = int(plan_item_id)
        except (ValueError, TypeError):
            return jsonify({
                'success': False,
                'error': 'plan_item_id必须是整数'
            }), 400
        
        # 验证病人是否存在
        patient = db.get_patient(patient_id)
        if not patient:
            return jsonify({
                'success': False,
                'error': f'病人ID {patient_id} 不存在'
            }), 404
        
        # 标记为已食用
        result = intake_record_service.mark_as_consumed(patient_id, plan_item_id)
        
        if result['success']:
            return jsonify(result), 201
        else:
            # 如果是已经标记过，返回409
            if '已标记' in result.get('error', ''):
                return jsonify(result), 409
            return jsonify(result), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

@app.route('/api/intake/<int:record_id>', methods=['DELETE'])
def delete_intake(record_id):
    """取消已食用标记（删除摄入记录）"""
    try:
        # 获取并验证patient_id参数
        patient_id = request.args.get('patient_id')
        if not patient_id:
            return jsonify({
                'success': False,
                'error': '缺少必需参数: patient_id'
            }), 400
        
        try:
            patient_id = int(patient_id)
        except ValueError:
            return jsonify({
                'success': False,
                'error': 'patient_id必须是整数'
            }), 400
        
        # 验证病人是否存在
        patient = db.get_patient(patient_id)
        if not patient:
            return jsonify({
                'success': False,
                'error': f'病人ID {patient_id} 不存在'
            }), 404
        
        # 取消已食用标记
        result = intake_record_service.unmark_consumed(patient_id, record_id)
        
        if result['success']:
            return jsonify(result)
        else:
            # 如果记录不存在，返回404
            if '不存在' in result.get('error', ''):
                return jsonify(result), 404
            return jsonify(result), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

@app.route('/api/intake/manual', methods=['POST'])
def add_manual_intake():
    """手动添加摄入记录（计划外的水果）"""
    try:
        data = request.json
        if not data:
            return jsonify({
                'success': False,
                'error': '请求体不能为空'
            }), 400
        
        # 验证patient_id
        patient_id = data.get('patient_id')
        if not patient_id:
            return jsonify({
                'success': False,
                'error': '缺少必需参数: patient_id'
            }), 400
        
        try:
            patient_id = int(patient_id)
        except (ValueError, TypeError):
            return jsonify({
                'success': False,
                'error': 'patient_id必须是整数'
            }), 400
        
        # 验证fruit_name
        fruit_name = data.get('fruit_name')
        if not fruit_name:
            return jsonify({
                'success': False,
                'error': '缺少必需参数: fruit_name'
            }), 400
        
        if not isinstance(fruit_name, str) or not fruit_name.strip():
            return jsonify({
                'success': False,
                'error': 'fruit_name必须是非空字符串'
            }), 400
        
        # 验证病人是否存在
        patient = db.get_patient(patient_id)
        if not patient:
            return jsonify({
                'success': False,
                'error': f'病人ID {patient_id} 不存在'
            }), 404
        
        # 获取可选的amount参数
        amount = data.get('amount')
        
        # 手动添加摄入记录
        result = intake_record_service.add_manual_intake(
            patient_id=patient_id,
            fruit_name=fruit_name,
            amount=amount
        )
        
        if result['success']:
            return jsonify(result), 201
        else:
            # 如果是安全警告，返回403
            if result.get('is_safety_warning'):
                return jsonify(result), 403
            return jsonify(result), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

@app.route('/api/intake/daily', methods=['GET'])
def get_daily_intake():
    """获取指定日期的摄入记录"""
    try:
        # 获取并验证patient_id参数
        patient_id = request.args.get('patient_id')
        if not patient_id:
            return jsonify({
                'success': False,
                'error': '缺少必需参数: patient_id'
            }), 400
        
        try:
            patient_id = int(patient_id)
        except ValueError:
            return jsonify({
                'success': False,
                'error': 'patient_id必须是整数'
            }), 400
        
        # 验证病人是否存在
        patient = db.get_patient(patient_id)
        if not patient:
            return jsonify({
                'success': False,
                'error': f'病人ID {patient_id} 不存在'
            }), 404
        
        # 获取可选的date参数
        record_date = request.args.get('date')
        
        # 验证日期格式（如果提供）
        if record_date:
            try:
                from datetime import datetime
                datetime.strptime(record_date, '%Y-%m-%d')
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': '日期格式错误，应为 YYYY-MM-DD'
                }), 400
        
        # 获取每日摄入记录
        result = intake_record_service.get_daily_records(patient_id, record_date)
        
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

# ==================== 统计API端点 ====================

@app.route('/api/statistics/weekly', methods=['GET'])
def get_weekly_statistics():
    """获取本周统计数据"""
    try:
        # 获取并验证patient_id参数
        patient_id = request.args.get('patient_id')
        if not patient_id:
            return jsonify({
                'success': False,
                'error': '缺少必需参数: patient_id'
            }), 400
        
        try:
            patient_id = int(patient_id)
        except ValueError:
            return jsonify({
                'success': False,
                'error': 'patient_id必须是整数'
            }), 400
        
        # 验证病人是否存在
        patient = db.get_patient(patient_id)
        if not patient:
            return jsonify({
                'success': False,
                'error': f'病人ID {patient_id} 不存在'
            }), 404
        
        # 获取本周完成率
        completion_result = statistics_service.get_weekly_completion_rate(patient_id)
        if not completion_result['success']:
            return jsonify(completion_result), 500
        
        # 获取常吃水果排行（默认7天）
        top_fruits_result = statistics_service.get_top_fruits(patient_id, days=7)
        if not top_fruits_result['success']:
            return jsonify(top_fruits_result), 500
        
        # 获取营养摄入汇总（默认7天）
        nutrition_result = statistics_service.get_nutrition_summary(patient_id, days=7)
        if not nutrition_result['success']:
            return jsonify(nutrition_result), 500
        
        # 组合所有统计数据
        return jsonify({
            'success': True,
            'patient_name': patient['name'],
            'completion_rate': completion_result['completion_rate'],
            'week_start': completion_result['week_start'],
            'week_end': completion_result['week_end'],
            'total_planned': completion_result['total_planned'],
            'total_completed': completion_result['total_completed'],
            'daily_stats': completion_result['daily_stats'],
            'top_fruits': top_fruits_result['top_fruits'],
            'nutrition': nutrition_result['summary']
        })
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

@app.route('/api/statistics/report', methods=['GET'])
def get_statistics_report():
    """获取统计报告"""
    try:
        # 获取并验证patient_id参数
        patient_id = request.args.get('patient_id')
        if not patient_id:
            return jsonify({
                'success': False,
                'error': '缺少必需参数: patient_id'
            }), 400
        
        try:
            patient_id = int(patient_id)
        except ValueError:
            return jsonify({
                'success': False,
                'error': 'patient_id必须是整数'
            }), 400
        
        # 验证病人是否存在
        patient = db.get_patient(patient_id)
        if not patient:
            return jsonify({
                'success': False,
                'error': f'病人ID {patient_id} 不存在'
            }), 404
        
        # 获取天数参数（可选，默认7天）
        days = request.args.get('days', '7')
        try:
            days = int(days)
            if days < 1 or days > 90:
                return jsonify({
                    'success': False,
                    'error': 'days参数必须在1-90之间'
                }), 400
        except ValueError:
            return jsonify({
                'success': False,
                'error': 'days参数必须是整数'
            }), 400
        
        # 获取历史记录
        history_result = statistics_service.get_history(patient_id, days)
        if not history_result['success']:
            return jsonify(history_result), 500
        
        # 获取常吃水果排行
        top_fruits_result = statistics_service.get_top_fruits(patient_id, days)
        if not top_fruits_result['success']:
            return jsonify(top_fruits_result), 500
        
        # 获取营养摄入汇总
        nutrition_result = statistics_service.get_nutrition_summary(patient_id, days)
        if not nutrition_result['success']:
            return jsonify(nutrition_result), 500
        
        # 组合完整报告
        return jsonify({
            'success': True,
            'patient_name': patient['name'],
            'start_date': history_result['start_date'],
            'end_date': history_result['end_date'],
            'days': days,
            'history': history_result['history'],
            'statistics': history_result['statistics'],
            'top_fruits': top_fruits_result['top_fruits'],
            'nutrition': nutrition_result['summary']
        })
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

if __name__ == '__main__':
    port = int(os.getenv('FLASK_PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'True') == 'True'
    app.run(host='0.0.0.0', port=port, debug=debug)
