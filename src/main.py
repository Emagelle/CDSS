"""
智能临床决策支持系统 (Intelligent CDSS) - 主程序入口

本系统基于大模型的智能临床决策支持系统，参考徐州医科大学附属医院CDSS系统设计，
实现覆盖诊疗全流程的医疗质量PDCA闭环管理。

功能特性:
- 临床诊疗智能辅助（智能鉴别诊断、模拟MDT、危重症提示、治疗方案推荐等）
- 病历书写智能辅助（一键生成各类病历文书）
- 管理决策智能辅助（医疗管理驾驶舱、质量分析）
- 支持对接HIS、EMR、LIS、PACS等院内业务系统
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到Python路径
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import logging
from flask import Flask, jsonify, render_template, send_from_directory
from flask_cors import CORS
import os

# 导入配置和模块
from common.config import load_config
from common.logger import setup_logging
from common.security import SecurityManager

# 导入API蓝图
from integration.api import api_bp
from intelligent_apps.clinical_diagnosis.api import clinical_bp
from intelligent_apps.medical_record.api import record_bp
from intelligent_apps.management.api import management_bp

# 配置日志
setup_logging()
logger = logging.getLogger(__name__)


def create_app(config_name: str = None) -> Flask:
    """
    应用工厂函数
    
    Args:
        config_name: 配置名称 ('development', 'production', 'testing')
    
    Returns:
        Flask应用实例
    """
    app = Flask(__name__)
    
    # 加载配置
    config = load_config(config_name or os.getenv('ENV', 'development'))
    app.config.update(config)
    
    # 配置CORS
    CORS(app, origins=app.config.get('CORS_ORIGINS', ['*']))
    
    # 配置安全
    security_manager = SecurityManager(app)
    security_manager.init_app()
    
    # 注册蓝图
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(clinical_bp, url_prefix='/api/clinical')
    app.register_blueprint(record_bp, url_prefix='/api/record')
    app.register_blueprint(management_bp, url_prefix='/api/management')
    
    # 主页路由 - Web界面
    @app.route('/')
    def index():
        """主页 - Web界面"""
        return render_template('index.html')
    
    # 健康检查端点
    @app.route('/health')
    def health_check():
        """系统健康检查"""
        return jsonify({
            'status': 'healthy',
            'version': app.config.get('VERSION', '1.0.0'),
            'name': 'Intelligent CDSS'
        })
    
    # 静态文件路由（用于DEMO）
    @app.route('/demo/<path:filename>')
    def demo_files(filename):
        """提供DEMO数据文件"""
        return send_from_directory(app.config.get('DEMO_DATA_DIR', 'demo_data'), filename)
    
    # 错误处理
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Not Found', 'message': '请求的资源不存在'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        logger.error(f"服务器内部错误: {error}")
        return jsonify({'error': 'Internal Server Error', 'message': '服务器内部错误'}), 500
    
    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({'error': 'Forbidden', 'message': '没有权限访问此资源'}), 403
    
    # 初始化数据库连接
    with app.app_context():
        try:
            from data_layer.database import init_db
            init_db(app)
            logger.info("数据库连接初始化成功")
        except Exception as e:
            logger.error(f"数据库连接初始化失败: {e}")
    
    logger.info(f"应用启动成功 - 环境: {config_name or 'development'}")
    
    return app


if __name__ == '__main__':
    # 获取配置
    env = os.getenv('ENV', 'development')
    
    # 创建应用
    app = create_app(env)
    
    # 启动服务器
    host = app.config.get('HOST', '0.0.0.0')
    port = app.config.get('PORT', 5000)
    debug = app.config.get('DEBUG', False)
    
    logger.info(f"启动服务器 - {host}:{port} (debug={debug})")
    app.run(host=host, port=port, debug=debug)
