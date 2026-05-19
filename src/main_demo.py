"""
智能CDSS系统 - DEMO快速启动版本
提供完整的Web界面演示，无需完整后端依赖
"""

from flask import Flask, render_template, jsonify
import os

app = Flask(__name__, 
            static_folder='static',
            template_folder='templates')

# 配置
app.config['DEMO_MODE'] = True
app.config['VERSION'] = '1.0.0 DEMO'

@app.route('/')
def index():
    """主页 - Web界面"""
    return render_template('index.html')

@app.route('/api/health')
def health_check():
    """健康检查 - API模拟"""
    return jsonify({
        'status': 'healthy',
        'version': app.config['VERSION'],
        'name': 'Intelligent CDSS DEMO',
        'message': 'DEMO模式 - 数据均为模拟数据'
    })

@app.route('/api/analysis/differential', methods=['POST'])
def differential_diagnosis():
    """鉴别诊断API - DEMO模拟"""
    return jsonify({
        "status": "success",
        "data": {
            "diagnoses": [
                {"rank": 1, "name": "充血性心力衰竭", "probability": 0.85, "evidence": "活动后气促、夜间不能平卧、下肢水肿", "icd": "I50.0"},
                {"rank": 2, "name": "冠心病", "probability": 0.72, "evidence": "胸闷、高血压、糖尿病史", "icd": "I25.1"},
                {"rank": 3, "name": "慢性阻塞性肺疾病急性加重", "probability": 0.65, "evidence": "气促、可能的肺部疾病史", "icd": "J44.1"}
            ],
            "analysis": "基于患者主诉、现病史和生命体征进行综合分析"
        }
    })

@app.route('/api/analysis/severity', methods=['POST'])
def severity_score():
    """重症评分API - DEMO模拟"""
    return jsonify({
        'status': 'success',
        'data': {
            'sofa': {'score': 3, 'components': {'呼吸': 0, '凝血': 0, '肝脏': 0, '心血管': 0, '中枢神经': 0, '肾脏': 1}},
            'mews': {'score': 4, 'risk': '中危'},
            'apacheII': {'score': 12, 'mortality': '15%'}
        }
    })

@app.route('/api/analysis/mdt', methods=['POST'])
def mdt_consultation():
    """模拟MDT API - DEMO模拟"""
    return jsonify({
        'status': 'success',
        'data': {
            'participants': ['心内科', '呼吸科', '重症医学科', '药剂科'],
            'recommendations': [
                {'department': '心内科', 'opinion': '建议完善心彩、BNP检查，考虑心力衰竭诊断，建议利尿、扩血管治疗', 'priority': '高'},
                {'department': '呼吸科', 'opinion': '完善胸部CT，排除肺部感染，建议吸氧、监测血氧', 'priority': '中'},
                {'department': '重症医学科', 'opinion': '密切监测生命体征，必要时转入ICU，准备无创通气', 'priority': '高'}
            ]
        }
    })

@app.route('/api/analysis/treatment', methods=['POST'])
def treatment_recommendation():
    """治疗方案API - DEMO模拟"""
    return jsonify({
        'status': 'success',
        'data': {
            'immediate': ['吸氧（2-4 L/min）', '利尿剂：呋塞米 20mg IV', '扩血管：硝酸甘油静脉滴注', '心电监护'],
            'medication': [
                {'name': '呋塞米片', 'dosage': '20mg qd', 'duration': '7天', 'reason': '利尿消肿'},
                {'name': '依那普利片', 'dosage': '10mg qd', 'duration': '长期', 'reason': '改善预后'},
                {'name': '美托洛尔片', 'dosage': '25mg bid', 'duration': '长期', 'reason': '控制心率'}
            ],
            'lifestyle': ['低盐饮食（<3g/天）', '限制液体摄入（<1.5L/天）', '适度活动，避免劳累', '定期随访'],
            'followUp': '1周后门诊随访，复查心彩、电解质'
        }
    })

@app.route('/api/record/generate', methods=['POST'])
def generate_record():
    """病历生成API - DEMO模拟"""
    return jsonify({
        'status': 'success',
        'message': '病历文书已生成（DEMO模式）',
        'data': {
            'record_id': 'REC_DEMO_001',
            'status': 'generated',
            'download_url': '/api/record/download/REC_DEMO_001'
        }
    })

@app.route('/api/dashboard/stats', methods=['GET'])
def dashboard_stats():
    """管理驾驶舱API - DEMO模拟"""
    return jsonify({
        'status': 'success',
        'data': {
            'outpatient_today': 328,
            'inpatients': 156,
            'critical_alerts': 12,
            'icu_occupancy': 0.85,
            'disease_distribution': {'心血管疾病': 35, '呼吸系统疾病': 25, '神经系统疾病': 15, '消化系统疾病': 12, '其他': 13},
            'resource_utilization': {'普通病房': 78, 'ICU': 85, '手术室': 65, '急诊科': 92, '影像科': 70}
        }
    })

if __name__ == '__main__':
    print('=' * 60)
    print('智能CDSS系统 - DEMO模式启动')
    print('=' * 60)
    print('')
    print('访问地址: http://localhost:5000')
    print('')
    print('提示:')
    print('  - 这是DEMO演示版本')
    print('  - 所有数据均为模拟数据')
    print('  - 无需配置数据库或API密钥')
    print('')
    print('按 Ctrl+C 停止服务器')
    print('=' * 60)
    print('')
    
    app.run(host='0.0.0.0', port=5000, debug=True)
