"""
病历文书生成模块

支持一键生成入院记录、病程记录、手术记录、出院小结等
10余类病历文书，内容可追溯核查。
"""

import logging
import json
from typing import Dict, Any, List, Optional
from datetime import datetime

from common.config import load_config
from common.logger import get_logger
from knowledge_engine.reasoning_engine import ReasoningEngine
from data_layer.data_connector import DataConnector
from data_layer.data_processor import DataProcessor

logger = get_logger(__name__)


class RecordGenerator:
    """
    病历文书生成器
    
    基于患者数据和知识库，自动生成各类病历文书。
    """
    
    def __init__(self):
        """初始化病历文书生成器"""
        self.config = load_config()
        self.record_config = self.config.get('MEDICAL_RECORD', {})
        self.model_config = self.config.get('MODEL_CONFIG', {})
        
        # 初始化推理引擎
        self.reasoning_engine = ReasoningEngine()
        
        # 初始化数据连接器
        self.data_connector = DataConnector()
        
        # 初始化数据处理器
        self.data_processor = DataProcessor()
        
        # 配置参数
        self.record_types = self.record_config.get('record_types', [])
        self.max_length = self.record_config.get('generation', {}).get('max_length', 2000)
        self.temperature = self.record_config.get('generation', {}).get('temperature', 0.7)
        self.enable_traceability = self.record_config.get('generation', {}).get('enable_traceability', True)
        self.confidence_threshold = self.record_config.get('generation', {}).get('confidence_threshold', 0.8)
        
        logger.info(f"病历文书生成器初始化完成 - 支持 {len(self.record_types)} 种文书类型")
    
    def generate(self, patient_id: str, record_type: str, visit_id: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        生成病历文书
        
        Args:
            patient_id: 患者ID
            record_type: 文书类型（admission, progress, surgery, discharge等）
            visit_id: 就诊ID（可选）
            **kwargs: 其他参数（如template_id等）
        
        Returns:
            生成的病历文书字典
        """
        logger.info(f"开始生成病历文书 - 患者: {patient_id}, 类型: {record_type}")
        
        # 验证文书类型
        if record_type not in self.record_types:
            logger.warning(f"不支持的文书类型: {record_type}，将使用通用模板")
        
        # 获取患者数据
        patient_data = self._get_patient_data(patient_id, visit_id)
        
        # 处理数据
        processed_data = self.data_processor.process(patient_data)
        
        # 构建生成提示词
        prompt = self._build_generation_prompt(record_type, processed_data)
        
        # 调用推理引擎生成
        reasoning_result = self.reasoning_engine.reason(prompt, processed_data)
        
        # 解析生成结果
        generated_content = reasoning_result['answer']
        
        # 数据溯源（如果启用）
        traceability = None
        if self.enable_traceability:
            traceability = self._generate_traceability(generated_content, processed_data)
        
        # 构建返回结果
        result = {
            'patient_id': patient_id,
            'visit_id': visit_id,
            'record_type': record_type,
            'content': generated_content,
            'word_count': len(generated_content),
            'confidence': reasoning_result.get('confidence', 0.0),
            'traceability': traceability,
            'generated_at': datetime.now().isoformat(),
            'metadata': {
                'model_used': self.model_config.get('llm', {}).get('provider', 'unknown'),
                'reasoning_steps': reasoning_result.get('reasoning_steps', []),
            }
        }
        
        logger.info(f"病历文书生成完成 - 字数: {result['word_count']}, 置信度: {result['confidence']:.2f}")
        
        return result
    
    def generate_batch(self, patients: List[Dict[str, str]]) -> List[Dict[str, Any]]:
        """
        批量生成病历文书
        
        Args:
            patients: 患者列表，每项为{'patient_id': '', 'record_type': ''}
        
        Returns:
            生成结果列表
        """
        results = []
        
        for patient in patients:
            try:
                result = self.generate(
                    patient['patient_id'],
                    patient['record_type'],
                    patient.get('visit_id'),
                )
                results.append(result)
            except Exception as e:
                logger.error(f"生成病历失败 (患者: {patient.get('patient_id')}): {e}")
                results.append({
                    'patient_id': patient.get('patient_id'),
                    'error': str(e),
                })
        
        return results
    
    def _get_patient_data(self, patient_id: str, visit_id: Optional[str] = None) -> Dict[str, Any]:
        """
        获取患者数据
        
        Args:
            patient_id: 患者ID
            visit_id: 就诊ID（可选）
        
        Returns:
            患者数据字典
        """
        # 从各系统获取患者数据
        patient_data = self.data_connector.fetch_patient_data(patient_id)
        
        # TODO: 根据visit_id获取特定就诊的数据
        
        return patient_data
    
    def _build_generation_prompt(self, record_type: str, patient_data: Dict[str, Any]) -> str:
        """
        构建生成提示词
        
        Args:
            record_type: 文书类型
            patient_data: 患者数据
        
        Returns:
            生成提示词
        """
        # 获取提示词模板
        prompt_template = self._get_prompt_template(record_type)
        
        # 提取患者信息
        patient_info = self._extract_patient_info(patient_data)
        clinical_info = self._extract_clinical_info(patient_data)
        
        # 填充模板
        prompt = prompt_template.format(
            record_type=record_type,
            patient_info=json.dumps(patient_info, ensure_ascii=False, indent=2),
            clinical_info=json.dumps(clinical_info, ensure_ascii=False, indent=2),
        )
        
        return prompt
    
    def _get_prompt_template(self, record_type: str) -> str:
        """
        获取提示词模板
        
        Args:
            record_type: 文书类型
        
        Returns:
            提示词模板
        """
        # 从配置文件加载提示词模板
        prompts = self.model_config.get('prompts', {})
        
        if record_type == 'admission':
            template = prompts.get('admission_record', '')
        elif record_type == 'progress':
            template = prompts.get('progress_note', '')
        elif record_type == 'discharge':
            template = prompts.get('discharge_summary', '')
        else:
            template = prompts.get('medical_record_generation', '')
        
        # 如果没有配置模板，使用默认模板
        if not template:
            template = """
            请根据以下信息生成{record_type}：
            
            患者信息：
            {patient_info}
            
            临床信息：
            {clinical_info}
            
            请生成规范、完整、符合医学文书要求的{record_type}。
            """
        
        return template
    
    def _extract_patient_info(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        提取患者基本信息
        
        Args:
            patient_data: 患者全量数据
        
        Returns:
            患者基本信息字典
        """
        his_data = patient_data.get('his', {})
        
        patient_info = {
            'patient_id': patient_data.get('patient_id', ''),
            'name': his_data.get('patient_name', '未知'),
            'age': his_data.get('age', ''),
            'gender': his_data.get('gender', ''),
            'department': his_data.get('department', ''),
            'admission_time': his_data.get('admission_time', ''),
        }
        
        return patient_info
    
    def _extract_clinical_info(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        提取临床信息
        
        Args:
            patient_data: 患者全量数据
        
        Returns:
            临床信息字典
        """
        clinical_info = {
            'diagnosis': patient_data.get('his', {}).get('diagnosis', ''),
            'symptoms': patient_data.get('symptoms', []),
            'vital_signs': patient_data.get('vital_signs', {}),
            'lab_results': patient_data.get('lis', {}).get('lab_results', []),
            'imaging_reports': patient_data.get('pacs', {}).get('imaging_reports', []),
        }
        
        return clinical_info
    
    def _generate_traceability(self, content: str, source_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成数据溯源信息
        
        Args:
            content: 生成的文书内容
            source_data: 源数据
        
        Returns:
            溯源信息字典
        """
        traceability = {
            'enabled': True,
            'source_systems': list(source_data.keys()),
            'data_points': [],
            'confidence_by_section': {},
        }
        
        # TODO: 实现更详细的数据溯源逻辑
        # 例如：识别文书中的每个数据点，标注其来源
        
        return traceability
    
    def get_supported_record_types(self) -> List[str]:
        """
        获取支持的文书类型
        
        Returns:
            支持的文书类型列表
        """
        return self.record_types
    
    def validate_content(self, content: str, record_type: str) -> Dict[str, Any]:
        """
        验证生成的文书内容
        
        Args:
            content: 文书内容
            record_type: 文书类型
        
        Returns:
            验证结果字典
        """
        validation_result = {
            'is_valid': True,
            'issues': [],
            'warnings': [],
        }
        
        # 检查长度
        if len(content) < 100:
            validation_result['is_valid'] = False
            validation_result['issues'].append('文书内容过短')
        
        # 检查必要章节（根据文书类型）
        required_sections = self._get_required_sections(record_type)
        for section in required_sections:
            if section not in content:
                validation_result['warnings'].append(f"缺少章节: {section}")
        
        return validation_result
    
    def _get_required_sections(self, record_type: str) -> List[str]:
        """
        获取文书的必要章节
        
        Args:
            record_type: 文书类型
        
        Returns:
            必要章节列表
        """
        # 不同文书类型的必要章节
        required = {
            'admission': ['主诉', '现病史', '体格检查', '初步诊断'],
            'progress': ['病情变化情况', '诊疗措施', '下一步计划'],
            'discharge': ['入院情况', '诊疗经过', '出院情况', '出院医嘱'],
        }
        
        return required.get(record_type, [])


if __name__ == '__main__':
    # 测试病历文书生成
    try:
        generator = RecordGenerator()
        
        print("测试病历文书生成器:")
        print("=" * 50)
        
        # 测试生成入院记录
        print("\n1. 生成入院记录:")
        result = generator.generate('P123456', 'admission')
        print(f"   患者ID: {result['patient_id']}")
        print(f"   文书类型: {result['record_type']}")
        print(f"   字数: {result['word_count']}")
        print(f"   置信度: {result['confidence']:.2f}")
        print(f"   内容预览: {result['content'][:200]}...")
        
        # 测试获取支持的文书类型
        print(f"\n2. 支持的文书类型 ({len(generator.get_supported_record_types())}种):")
        for rt in generator.get_supported_record_types():
            print(f"   - {rt}")
        
    except Exception as e:
        print(f"测试失败: {e}")
        print("请确保正确配置了LLM接口和数据源")
