"""
系统API集成模块

提供RESTful API接口，供前端或其他系统调用。
"""

import logging
from typing import Dict, Any
from flask import Blueprint, request, jsonify, g

from common.config import load_config
from common.logger import get_logger
from common.security import SecurityManager, verify_token

logger = get_logger(__name__)

# 创建API蓝图
api_bp = Blueprint('api', __name__, url_prefix='/api')

# 初始化安全管理器
security = SecurityManager()


@api_bp.before_request
def before_request():
    """请求前处理（认证、日志等）"""
    # 排除登录接口
    if request.endpoint == 'api.login':
        return
    
    # 验证Token
    auth_header = request.headers.get('Authorization')
    if not auth_header:
        return jsonify({'error': 'Missing Authorization header'}), 401
    
    try:
        # 提取Token
        token = auth_header.split(' ')[1] if ' ' in auth_header else auth_header
        
        # 验证Token
        payload = verify_token(token)
        
        # 将用户信息存储在g对象中
        g.user_id = payload.get('user_id')
        g.user_roles = payload.get('roles', [])
        
    except Exception as e:
        logger.warning(f"Token验证失败: {e}")
        return jsonify({'error': 'Invalid or expired token'}), 401


@api_bp.route('/auth/login', methods=['POST'])
def login():
    """
    用户登录
    
    Request Body:
        - username: 用户名
        - password: 密码
    
    Returns:
        - token: JWT Token
        - user_id: 用户ID
        - roles: 角色列表
    """
    try:
        data = request.get_json()
        
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'error': 'Missing username or password'}), 400
        
        # TODO: 从数据库验证用户名和密码
        # 示例验证（实际应从数据库查询）
        if username == 'admin' and password == 'admin123':
            user_id = 'admin'
            roles = ['admin']
        elif username == 'doctor' and password == 'doctor123':
            user_id = 'doctor001'
            roles = ['doctor']
        else:
            return jsonify({'error': 'Invalid username or password'}), 401
        
        # 生成Token
        token = security.generate_token(user_id, roles)
        
        logger.info(f"用户登录成功: {username}")
        
        return jsonify({
            'token': token,
            'user_id': user_id,
            'roles': roles,
            'expires_in': 24 * 3600,  # 24小时
        }), 200
        
    except Exception as e:
        logger.error(f"登录失败: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@api_bp.route('/auth/logout', methods=['POST'])
def logout():
    """
    用户登出
    
    Returns:
        - message: 登出成功消息
    """
    # TODO: 将Token加入黑名单（如果需要）
    logger.info(f"用户登出: {g.user_id}")
    
    return jsonify({'message': 'Logged out successfully'}), 200


@api_bp.route('/patient/<patient_id>', methods=['GET'])
def get_patient(patient_id: str):
    """
    获取患者信息
    
    Args:
        patient_id: 患者ID
    
    Returns:
        患者信息字典
    """
    try:
        # 检查权限
        if not security.check_permission(g.user_roles, ['doctor', 'nurse', 'admin']):
            return jsonify({'error': 'Permission denied'}), 403
        
        # TODO: 从数据库或各系统获取患者信息
        # 示例返回
        patient_info = {
            'patient_id': patient_id,
            'name': '示例患者',
            'gender': 'Male',
            'age': 45,
            'department': '内科',
        }
        
        logger.info(f"获取患者信息: {patient_id}")
        
        return jsonify(patient_info), 200
        
    except Exception as e:
        logger.error(f"获取患者信息失败: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@api_bp.route('/clinical/differential-diagnosis', methods=['POST'])
def differential_diagnosis():
    """
    智能鉴别诊断
    
    Request Body:
        - patient_id: 患者ID
        - symptoms: 症状列表
        - vital_signs: 体征字典
        - lab_results: 检验结果列表
    
    Returns:
        鉴别诊断结果
    """
    try:
        # 检查权限
        if not security.check_permission(g.user_roles, ['doctor', 'admin']):
            return jsonify({'error': 'Permission denied'}), 403
        
        data = request.get_json()
        
        # 调用鉴别诊断模块
        from intelligent_apps.clinical_diagnosis import DifferentialDiagnosis
        
        dd = DifferentialDiagnosis()
        result = dd.analyze(data)
        
        logger.info(f"智能鉴别诊断完成 - 患者: {data.get('patient_id')}")
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"智能鉴别诊断失败: {e}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/record/generate', methods=['POST'])
def generate_record():
    """
    生成病历文书
    
    Request Body:
        - patient_id: 患者ID
        - record_type: 文书类型
        - visit_id: 就诊ID（可选）
    
    Returns:
        生成的病历文书
    """
    try:
        # 检查权限
        if not security.check_permission(g.user_roles, ['doctor', 'admin']):
            return jsonify({'error': 'Permission denied'}), 403
        
        data = request.get_json()
        
        patient_id = data.get('patient_id')
        record_type = data.get('record_type')
        visit_id = data.get('visit_id')
        
        if not patient_id or not record_type:
            return jsonify({'error': 'Missing patient_id or record_type'}), 400
        
        # 调用病历生成模块
        from intelligent_apps.medical_record import RecordGenerator
        
        generator = RecordGenerator()
        result = generator.generate(patient_id, record_type, visit_id)
        
        logger.info(f"病历文书生成完成 - 患者: {patient_id}, 类型: {record_type}")
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"病历文书生成失败: {e}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/management/dashboard', methods=['GET'])
def get_dashboard():
    """
    获取管理驾驶舱数据
    
    Query Parameters:
        - start_date: 开始日期
        - end_date: 结束日期
        - department: 科室（可选）
    
    Returns:
        驾驶舱数据
    """
    try:
        # 检查权限
        if not security.check_permission(g.user_roles, ['doctor', 'admin']):
            return jsonify({'error': 'Permission denied'}), 403
        
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        department = request.args.get('department')
        
        # 调用管理驾驶舱模块
        from intelligent_apps.management import Dashboard
        
        dashboard = Dashboard()
        result = dashboard.get_overview(start_date, end_date)
        
        if department:
            dept_stats = dashboard.get_department_stats(department)
            result['department_stats'] = dept_stats
        
        logger.info(f"获取管理驾驶舱数据成功")
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"获取管理驾驶舱数据失败: {e}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/health', methods=['GET'])
def health_check():
    """
    健康检查（无需认证）
    
    Returns:
        系统状态
    """
    return jsonify({
        'status': 'healthy',
        'version': '1.0.0',
        'service': 'Intelligent CDSS API',
    }), 200


@api_bp.errorhandler(404)
def not_found(error):
    """404错误处理"""
    return jsonify({'error': 'Endpoint not found'}), 404


@api_bp.errorhandler(500)
def internal_error(error):
    """500错误处理"""
    logger.error(f"服务器内部错误: {error}")
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    # 测试API（使用Flask测试客户端）
    from flask import Flask
    
    app = Flask(__name__)
    app.register_blueprint(api_bp)
    
    with app.test_client() as client:
        # 测试健康检查
        print("测试健康检查:")
        response = client.get('/api/health')
        print(f"  状态码: {response.status_code}")
        print(f"  响应: {response.get_json()}")
        
        # 测试登录
        print("\n测试登录:")
        response = client.post('/api/auth/login', json={
            'username': 'admin',
            'password': 'admin123'
        })
        print(f"  状态码: {response.status_code}")
        if response.status_code == 200:
            token = response.get_json()['token']
            print(f"  Token获取成功")
            
            # 测试获取患者信息
            print("\n测试获取患者信息:")
            headers = {'Authorization': f'Bearer {token}'}
            response = client.get('/api/patient/P123456', headers=headers)
            print(f"  状态码: {response.status_code}")
            print(f"  响应: {response.get_json()}")
```