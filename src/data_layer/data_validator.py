"""
数据验证模块

提供数据格式验证、完整性检查等功能。
"""

import logging
from typing import Dict, Any, List, Optional
from schema import Optional as SchemaOptional
import re

from common.config import load_config
from common.logger import get_logger

logger = get_logger(__name__)


class DataValidator:
    """
    数据验证器
    
    验证数据格式、完整性、合理性等。
    """
    
    def __init__(self):
        """初始化数据验证器"""
        self.config = load_config()
        self.validation_rules = self._load_validation_rules()
        
        logger.info("数据验证器初始化完成")
    
    def validate(self, data: Dict[str, Any], data_type: str = 'patient') -> Dict[str, Any]:
        """
        验证数据
        
        Args:
            data: 待验证数据
            data_type: 数据类型（patient, lab_result等）
        
        Returns:
            验证结果字典
        """
        logger.debug(f"开始验证数据 - 类型: {data_type}")
        
        validation_result = {
            'is_valid': True,
            'errors': [],
            'warnings': [],
        }
        
        # 根据数据类型选择验证方法
        if data_type == 'patient':
            result = self._validate_patient(data)
        elif data_type == 'lab_result':
            result = self._validate_lab_result(data)
        elif data_type == 'vital_signs':
            result = self._validate_vital_signs(data)
        else:
            logger.warning(f"未知的数据类型: {data_type}")
        
        # 合并结果
        validation_result['is_valid'] = result.get('is_valid', True)
        validation_result['errors'].extend(result.get('errors', []))
        validation_result['warnings'].extend(result.get('warnings', []))
        
        if not validation_result['is_valid']:
            logger.warning(f"数据验证失败: {validation_result['errors']}")
        
        return validation_result
    
    def _validate_patient(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        验证患者数据
        
        Args:
            data: 患者数据
        
        Returns:
            验证结果
        """
        result = {'is_valid': True, 'errors': [], 'warnings': []}
        
        # 验证必填字段
        required_fields = ['patient_id']
        for field in required_fields:
            if field not in data or not data[field]:
                result['is_valid'] = False
                result['errors'].append(f"缺少必填字段: {field}")
        
        # 验证年龄
        if 'age' in data:
            age = data['age']
            if not isinstance(age, int) or age < 0 or age > 150:
                result['warnings'].append(f"年龄异常: {age}")
        
        # 验证性别
        if 'gender' in data:
            gender = str(data['gender']).lower()
            valid_genders = ['male', 'female', 'other', 'm', 'f', '男', '女']
            if gender not in valid_genders:
                result['warnings'].append(f"性别值可能不正确: {data['gender']}")
        
        # 验证身份证号（如果提供）
        if 'id_card' in data and data['id_card']:
            if not self._validate_id_card(data['id_card']):
                result['warnings'].append("身份证号格式不正确")
        
        # 验证手机号（如果提供）
        if 'phone' in data and data['phone']:
            if not self._validate_phone(data['phone']):
                result['warnings'].append("手机号格式不正确")
        
        return result
    
    def _validate_lab_result(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        验证检验结果数据
        
        Args:
            data: 检验数据
        
        Returns:
            验证结果
        """
        result = {'is_valid': True, 'errors': [], 'warnings': []}
        
        # 验证必填字段
        required_fields = ['test_name', 'result']
        for field in required_fields:
            if field not in data or not data[field]:
                result['is_valid'] = False
                result['errors'].append(f"缺少必填字段: {field}")
        
        # 验证数值结果（如果是数值）
        if 'result' in data and isinstance(data['result'], (int, float)):
            # 检查是否超出合理范围（根据具体检验项目）
            test_name = data.get('test_name', '').lower()
            
            if '血糖' in test_name or 'glucose' in test_name:
                if data['result'] < 2.0 or data['result'] > 50.0:
                    result['warnings'].append(f"血糖值异常: {data['result']}")
        
        return result
    
    def _validate_vital_signs(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        验证生命体征数据
        
        Args:
            data: 生命体征数据
        
        Returns:
            验证结果
        """
        result = {'is_valid': True, 'errors': [], 'warnings': []}
        
        # 验证心率
        if 'heart_rate' in data:
            hr = data['heart_rate']
            if not isinstance(hr, int) or hr < 20 or hr > 250:
                result['warnings'].append(f"心率异常: {hr}")
        
        # 验证血压
        if 'blood_pressure' in data:
            bp = str(data['blood_pressure'])
            match = re.match(r'(\d+)/(\d+)', bp)
            if match:
                sbp = int(match.group(1))
                dbp = int(match.group(2))
                if sbp < 50 or sbp > 300 or dbp < 30 or dbp > 200:
                    result['warnings'].append(f"血压异常: {bp}")
                if sbp <= dbp:
                    result['errors'].append(f"收缩压小于舒张压: {bp}")
                    result['is_valid'] = False
            else:
                result['warnings'].append(f"血压格式不正确: {bp}")
        
        # 验证体温
        if 'temperature' in data:
            temp = data['temperature']
            if not isinstance(temp, (int, float)) or temp < 30.0 or temp > 45.0:
                result['warnings'].append(f"体温异常: {temp}")
        
        # 验证呼吸频率
        if 'respiratory_rate' in data:
            rr = data['respiratory_rate']
            if not isinstance(rr, int) or rr < 5 or rr > 60:
                result['warnings'].append(f"呼吸频率异常: {rr}")
        
        return result
    
    def _validate_id_card(self, id_card: str) -> bool:
        """
        验证身份证号格式
        
        Args:
            id_card: 身份证号
        
        Returns:
            是否有效
        """
        # 简单验证：18位或15位
        if len(id_card) == 18:
            # 18位身份证验证（简化版）
            pattern = r'^\d{17}[\dXx]$'
            return bool(re.match(pattern, id_card))
        elif len(id_card) == 15:
            # 15位身份证验证
            pattern = r'^\d{15}$'
            return bool(re.match(pattern, id_card))
        else:
            return False
    
    def _validate_phone(self, phone: str) -> bool:
        """
        验证手机号格式
        
        Args:
            phone: 手机号
        
        Returns:
            是否有效
        """
        # 简单验证：11位数字，以1开头
        pattern = r'^1[3-9]\d{9}$'
        return bool(re.match(pattern, phone))
    
    def _load_validation_rules(self) -> Dict[str, Any]:
        """
        加载验证规则配置
        
        Returns:
            验证规则字典
        """
        # TODO: 从配置文件加载验证规则
        return {
            'patient': {
                'required': ['patient_id'],
                'optional': ['name', 'age', 'gender', 'id_card', 'phone'],
            },
            'lab_result': {
                'required': ['test_name', 'result'],
                'optional': ['reference', 'unit', 'test_time'],
            },
        }
    
    def batch_validate(self, data_list: List[Dict[str, Any]], data_type: str = 'patient') -> List[Dict[str, Any]]:
        """
        批量验证数据
        
        Args:
            data_list: 数据列表
            data_type: 数据类型
        
        Returns:
            验证结果列表
        """
        results = []
        
        for i, data in enumerate(data_list):
            try:
                result = self.validate(data, data_type)
                result['index'] = i
                results.append(result)
            except Exception as e:
                logger.error(f"验证第{i}条数据失败: {e}")
                results.append({
                    'index': i,
                    'is_valid': False,
                    'errors': [str(e)],
                    'warnings': [],
                })
        
        return results


if __name__ == '__main__':
    # 测试数据验证器
    validator = DataValidator()
    
    print("测试数据验证器:")
    print("=" * 50)
    
    # 测试患者数据验证
    print("\n1. 验证患者数据:")
    test_patient = {
        'patient_id': 'P123456',
        'name': '张三',
        'age': 45,
        'gender': '男',
        'phone': '13812345678',
    }
    
    result = validator.validate(test_patient, 'patient')
    print(f"   有效: {result['is_valid']}")
    if result['errors']:
        print(f"   错误: {result['errors']}")
    if result['warnings']:
        print(f"   警告: {result['warnings']}")
    
    # 测试生命体征验证
    print("\n2. 验证生命体征:")
    test_vitals = {
        'heart_rate': 88,
        'blood_pressure': '120/80',
        'temperature': 36.5,
        'respiratory_rate': 16,
    }
    
    result = validator.validate(test_vitals, 'vital_signs')
    print(f"   有效: {result['is_valid']}")
    if result['warnings']:
        print(f"   警告: {result['warnings']}")
    
    print("\n测试完成!")
