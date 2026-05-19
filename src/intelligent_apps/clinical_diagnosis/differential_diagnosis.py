"""
智能鉴别诊断模块

基于患者症状、体征、检查结果智能推荐鉴别诊断方案。
"""

import logging
import json
from typing import Dict, Any, List, Optional
from datetime import datetime

from common.config import load_config
from common.logger import get_logger
from knowledge_engine.reasoning_engine import ReasoningEngine
from data_layer.data_connector import DataConnector

logger = get_logger(__name__)


class DifferentialDiagnosis:
    """
    智能鉴别诊断
    
    基于患者信息，通过大模型推理和知识库支持，提供鉴别诊断建议。
    """
    
    def __init__(self):
        """初始化智能鉴别诊断模块"""
        self.config = load_config()
        self.dd_config = self.config.get('CLINICAL_DIAGNOSIS', {}).get('DIFFERENTIAL', {})
        
        # 初始化推理引擎
        self.reasoning_engine = ReasoningEngine()
        
        # 初始化数据连接器
        self.data_connector = DataConnector()
        
        # 配置参数
        self.max_diagnoses = self.dd_config.get('max_diagnoses', 10)
        self.confidence_threshold = self.dd_config.get('confidence_threshold', 0.6)
        self.include_rare_diseases = self.dd_config.get('include_rare_diseases', True)
        
        logger.info("智能鉴别诊断模块初始化完成")
    
    def analyze(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行鉴别诊断分析
        
        Args:
            patient_data: 患者信息字典，包含症状、体征、检查结果等
        
        Returns:
            鉴别诊断结果字典
        """
        logger.info(f"开始鉴别诊断 - 患者ID: {patient_data.get('patient_id', 'Unknown')}")
        
        # 构建推理查询
        query = self._build_diagnosis_query(patient_data)
        
        # 构建上下文
        context = self._build_context(patient_data)
        
        # 执行推理
        reasoning_result = self.reasoning_engine.reason(query, context)
        
        # 解析推理结果
        diagnoses = self._parse_diagnoses(reasoning_result['answer'])
        
        # 过滤低置信度诊断
        filtered_diagnoses = [
            d for d in diagnoses 
            if d.get('confidence', 0) >= self.confidence_threshold
        ][:self.max_diagnoses]
        
        # 获取推荐检查
        recommended_tests = self._get_recommended_tests(filtered_diagnoses, patient_data)
        
        # 获取治疗方案建议
        treatment_suggestions = self._get_treatment_suggestions(filtered_diagnoses, patient_data)
        
        # 构建返回结果
        result = {
            'patient_id': patient_data.get('patient_id'),
            'diagnoses': filtered_diagnoses,
            'recommended_tests': recommended_tests,
            'treatment_suggestions': treatment_suggestions,
            'reasoning': reasoning_result.get('reasoning_steps', []),
            'confidence': reasoning_result.get('confidence', 0.0),
            'timestamp': datetime.now().isoformat(),
        }
        
        logger.info(f"鉴别诊断完成 - 获得 {len(filtered_diagnoses)} 个可能诊断")
        
        return result
    
    def analyze_by_patient_id(self, patient_id: str, visit_id: Optional[str] = None) -> Dict[str, Any]:
        """
        根据患者ID执行鉴别诊断
        
        Args:
            patient_id: 患者ID
            visit_id: 就诊ID（可选）
        
        Returns:
            鉴别诊断结果字典
        """
        logger.info(f"根据患者ID获取数据进行鉴别诊断 - 患者ID: {patient_id}")
        
        # 从各系统获取患者数据
        patient_data = self.data_connector.fetch_patient_data(patient_id)
        
        # 补充就诊信息
        if visit_id:
            his_data = patient_data.get('his', {})
            # TODO: 获取详细的就诊数据
        
        # 执行分析
        return self.analyze(patient_data)
    
    def _build_diagnosis_query(self, patient_data: Dict[str, Any]) -> str:
        """
        构建诊断查询
        
        Args:
            patient_data: 患者信息
        
        Returns:
            查询字符串
        """
        query_parts = ["请根据以下患者信息进行鉴别诊断：\n"]
        
        # 基本信息
        if 'age' in patient_data or 'gender' in patient_data:
            query_parts.append("基本信息：")
            if 'age' in patient_data:
                query_parts.append(f"  年龄：{patient_data['age']}")
            if 'gender' in patient_data:
                query_parts.append(f"  性别：{patient_data['gender']}")
            query_parts.append("")
        
        # 主诉
        if 'chief_complaint' in patient_data:
            query_parts.append(f"主诉：{patient_data['chief_complaint']}\n")
        
        # 症状
        if 'symptoms' in patient_data:
            symptoms = patient_data['symptoms']
            if isinstance(symptoms, list):
                query_parts.append(f"症状：{', '.join(symptoms)}")
            else:
                query_parts.append(f"症状：{symptoms}")
            query_parts.append("")
        
        # 体征
        if 'vital_signs' in patient_data:
            query_parts.append("体征：")
            for key, value in patient_data['vital_signs'].items():
                query_parts.append(f"  {key}：{value}")
            query_parts.append("")
        
        # 检查结果
        if 'lab_results' in patient_data:
            query_parts.append("检查结果：")
            lab_results = patient_data['lab_results']
            if isinstance(lab_results, list):
                for result in lab_results:
                    if isinstance(result, dict):
                        query_parts.append(f"  {result.get('test_name', '未知检查')}：{result.get('result', '')}")
            query_parts.append("")
        
        query_parts.append("请提供：")
        query_parts.append("1. 可能的诊断（按可能性从高到低排序）")
        query_parts.append("2. 每个诊断的支持证据")
        query_parts.append("3. 建议的进一步检查")
        query_parts.append("4. 初步治疗建议")
        
        return '\n'.join(query_parts)
    
    def _build_context(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        构建推理上下文
        
        Args:
            patient_data: 患者信息
        
        Returns:
            上下文字典
        """
        context = {}
        
        # 添加患者基本信息
        if 'patient_id' in patient_data:
            context['patient_id'] = patient_data['patient_id']
        
        if 'age' in patient_data:
            context['age'] = patient_data['age']
        
        if 'gender' in patient_data:
            context['gender'] = patient_data['gender']
        
        # 添加病史
        if 'medical_history' in patient_data:
            context['medical_history'] = patient_data['medical_history']
        
        if 'allergies' in patient_data:
            context['allergies'] = patient_data['allergies']
        
        if 'medications' in patient_data:
            context['medications'] = patient_data['medications']
        
        return context
    
    def _parse_diagnoses(self, reasoning_answer: str) -> List[Dict[str, Any]]:
        """
        解析推理答案，提取诊断列表
        
        Args:
            reasoning_answer: 推理答案文本
        
        Returns:
            诊断列表
        """
        diagnoses = []
        
        # 简单解析逻辑（实际应使用更智能的解析方法）
        lines = reasoning_answer.split('\n')
        
        current_diagnosis = None
        for line in lines:
            line = line.strip()
            
            # 检测诊断条目（通常以数字、破折号开头）
            if line and (line[0].isdigit() or line[0] in ['-', '•', '*']):
                if current_diagnosis:
                    diagnoses.append(current_diagnosis)
                
                # 提取诊断名称
                diagnosis_name = line.lstrip('0123456789.-•* ')
                current_diagnosis = {
                    'name': diagnosis_name,
                    'confidence': 0.8,  # 默认值
                    'evidence': '',
                    'description': '',
                }
            elif current_diagnosis and line:
                # 累积诊断描述
                if 'evidence' not in current_diagnosis or not current_diagnosis['evidence']:
                    current_diagnosis['evidence'] = line
                else:
                    current_diagnosis['description'] += line + ' '
        
        # 添加最后一个诊断
        if current_diagnosis:
            diagnoses.append(current_diagnosis)
        
        # 如果解析失败，返回一个默认诊断
        if not diagnoses:
            diagnoses.append({
                'name': '待进一步诊断',
                'confidence': 0.5,
                'evidence': reasoning_answer[:200],
                'description': '',
            })
        
        return diagnoses
    
    def _get_recommended_tests(self, diagnoses: List[Dict], patient_data: Dict) -> List[str]:
        """
        获取推荐检查项目
        
        Args:
            diagnoses: 诊断列表
            patient_data: 患者信息
        
        Returns:
            推荐检查列表
        """
        # 基于诊断推荐检查（简化版）
        recommended_tests = []
        
        for diagnosis in diagnoses:
            diag_name = diagnosis.get('name', '').lower()
            
            # 根据诊断名称推荐检查
            if '肺炎' in diag_name or 'pneumonia' in diag_name:
                recommended_tests.extend(['血常规', '胸片', 'CT', '痰培养'])
            elif '心肌梗死' in diag_name or 'mi' in diag_name or '心梗' in diag_name:
                recommended_tests.extend(['心电图', '肌钙蛋白', '心肌酶谱', '冠脉造影'])
            elif '脑卒中' in diag_name or 'stroke' in diag_name:
                recommended_tests.extend(['头颅CT', 'MRI', '颈动脉超声'])
            # 可添加更多规则
        
        # 去重
        return list(set(recommended_tests))
    
    def _get_treatment_suggestions(self, diagnoses: List[Dict], patient_data: Dict) -> List[str]:
        """
        获取治疗建议
        
        Args:
            diagnoses: 诊断列表
            patient_data: 患者信息
        
        Returns:
            治疗建议列表
        """
        # 基于诊断提供治疗建议（简化版）
        suggestions = []
        
        for diagnosis in diagnoses:
            diag_name = diagnosis.get('name', '').lower()
            
            # 根据诊断名称提供建议
            if '肺炎' in diag_name:
                suggestions.append(f"针对{diagnosis['name']}：建议使用抗生素治疗，注意卧床休息，充分饮水")
            elif '心肌梗死' in diag_name:
                suggestions.append(f"针对{diagnosis['name']}：建议立即就医，考虑溶栓或介入治疗")
            # 可添加更多规则
        
        return suggestions


if __name__ == '__main__':
    # 测试智能鉴别诊断
    try:
        dd = DifferentialDiagnosis()
        
        print("测试智能鉴别诊断:")
        print("=" * 50)
        
        # 准备测试数据
        test_patient = {
            'patient_id': 'TEST001',
            'age': 45,
            'gender': 'Male',
            'chief_complaint': '胸痛、气短、出汗',
            'symptoms': ['胸痛', '气短', '出汗', '恶心'],
            'vital_signs': {
                'blood_pressure': '150/95',
                'heart_rate': 110,
                'respiratory_rate': 22,
                'temperature': 36.8,
            },
            'lab_results': [
                {'test_name': '肌钙蛋白', 'result': '0.8 ng/mL', 'reference': '<0.04'},
                {'test_name': 'CK-MB', 'result': '45 U/L', 'reference': '<25'},
            ]
        }
        
        # 执行分析
        result = dd.analyze(test_patient)
        
        print(f"患者ID: {result['patient_id']}")
        print(f"\n可能的诊断:")
        for i, diagnosis in enumerate(result['diagnoses'], 1):
            print(f"  {i}. {diagnosis['name']} (置信度: {diagnosis.get('confidence', 0):.2f})")
            if diagnosis.get('evidence'):
                print(f"     证据: {diagnosis['evidence'][:100]}...")
        
        print(f"\n推荐检查: {', '.join(result['recommended_tests'])}")
        print(f"\n治疗建议:")
        for suggestion in result['treatment_suggestions']:
            print(f"  - {suggestion}")
        
    except Exception as e:
        print(f"测试失败: {e}")
        print("请确保正确配置了LLM接口")
