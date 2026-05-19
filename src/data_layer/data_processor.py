"""
数据处理和脱敏模块

提供数据清洗、转换、脱敏等数据处理功能，确保数据质量和安全性。
"""

import logging
import re
from typing import Dict, Any, List, Optional
from datetime import datetime

from common.config import load_config
from common.logger import get_logger

logger = get_logger(__name__)


class DataProcessor:
    """
    数据处理器
    
    负责数据的清洗、转换、脱敏等处理工作。
    """
    
    def __init__(self):
        """初始化数据处理器"""
        self.config = load_config()
        self.masking_config = self.config.get('DATA_MASKING', {})
        self.masking_enabled = self.masking_config.get('enabled', True)
        self.mask_method = self.masking_config.get('mask_method', 'partial')
        
        # 需要脱敏的字段
        self.sensitive_fields = self.masking_config.get('fields', [
            'patient_name',
            'id_card',
            'phone',
            'address',
            'email',
        ])
        
        logger.info("数据处理器初始化完成")
    
    def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        处理数据（清洗+脱敏）
        
        Args:
            data: 原始数据
        
        Returns:
            处理后的数据
        """
        # 数据清洗
        cleaned_data = self.clean(data)
        
        # 数据脱敏
        if self.masking_enabled:
            masked_data = self.mask_sensitive_data(cleaned_data)
        else:
            masked_data = cleaned_data
        
        # 数据验证
        if self.validate(masked_data):
            return masked_data
        else:
            logger.warning("数据验证失败")
            return masked_data
    
    def clean(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        清洗数据
        
        Args:
            data: 原始数据
        
        Returns:
            清洗后的数据
        """
        cleaned = {}
        
        for key, value in data.items():
            if isinstance(value, str):
                # 去除首尾空格
                cleaned_value = value.strip()
                # 统一日期格式
                cleaned_value = self._normalize_date(cleaned_value)
                cleaned[key] = cleaned_value
            elif isinstance(value, dict):
                cleaned[key] = self.clean(value)
            elif isinstance(value, list):
                cleaned[key] = [self.clean(item) if isinstance(item, dict) else item for item in value]
            else:
                cleaned[key] = value
        
        return cleaned
    
    def mask_sensitive_data(self, data: Dict[str, Any], parent_key: str = '') -> Dict[str, Any]:
        """
        脱敏敏感数据
        
        Args:
            data: 待脱敏数据
            parent_key: 父级键名（用于递归）
        
        Returns:
            脱敏后的数据
        """
        masked = {}
        
        for key, value in data.items():
            full_key = f"{parent_key}.{key}" if parent_key else key
            
            # 检查是否需要脱敏
            if key.lower() in [field.lower() for field in self.sensitive_fields]:
                if isinstance(value, str):
                    masked[key] = self._mask_string(value)
                else:
                    masked[key] = value
            elif isinstance(value, dict):
                masked[key] = self.mask_sensitive_data(value, full_key)
            elif isinstance(value, list):
                masked[key] = [
                    self.mask_sensitive_data(item, full_key) if isinstance(item, dict) else item
                    for item in value
                ]
            else:
                masked[key] = value
        
        return masked
    
    def validate(self, data: Dict[str, Any]) -> bool:
        """
        验证数据
        
        Args:
            data: 待验证数据
        
        Returns:
            数据是否有效
        """
        # 基本验证：检查必填字段
        required_fields = ['patient_id']
        
        for field in required_fields:
            if field not in data or not data[field]:
                logger.error(f"缺少必填字段: {field}")
                return False
        
        return True
    
    def _mask_string(self, value: str) -> str:
        """
        对字符串进行脱敏
        
        Args:
            value: 原始字符串
        
        Returns:
            脱敏后的字符串
        """
        if not value:
            return value
        
        if self.mask_method == 'full':
            # 完全脱敏
            return '*' * len(value)
        elif self.mask_method == 'partial':
            # 部分脱敏：保留首尾字符
            if len(value) <= 2:
                return '*' * len(value)
            return value[0] + '*' * (len(value) - 2) + value[-1]
        elif self.mask_method == 'hash':
            # 哈希脱敏
            import hashlib
            return hashlib.sha256(value.encode()).hexdigest()[:16]
        else:
            return value
    
    def _normalize_date(self, date_str: str) -> str:
        """
        标准化日期格式
        
        Args:
            date_str: 日期字符串
        
        Returns:
            标准化后的日期字符串
        """
        # 简单的日期格式标准化（实际应使用dateutil等库）
        date_patterns = [
            (r'\d{4}/\d{1,2}/\d{1,2}', lambda m: m.group(0).replace('/', '-')),
            (r'\d{4}年\d{1,2}月\d{1,2}日', lambda m: m.group(0).replace('年', '-').replace('月', '-').replace('日', '')),
        ]
        
        for pattern, replace_func in date_patterns:
            match = re.search(pattern, date_str)
            if match:
                try:
                    return replace_func(match)
                except Exception:
                    pass
        
        return date_str
    
    def extract_features(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        从数据中提取特征
        
        Args:
            data: 原始数据
        
        Returns:
            特征字典
        """
        features = {}
        
        # 提取年龄
        if 'age' in data:
            features['age'] = data['age']
        elif 'birth_date' in data:
            # 根据出生日期计算年龄
            try:
                birth_date = datetime.strptime(data['birth_date'], '%Y-%m-%d')
                today = datetime.now()
                features['age'] = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
            except Exception:
                pass
        
        # 提取性别（统一格式）
        if 'gender' in data:
            gender = data['gender'].lower()
            if gender in ['男', 'male', 'm']:
                features['gender'] = 'Male'
            elif gender in ['女', 'female', 'f']:
                features['gender'] = 'Female'
            else:
                features['gender'] = 'Unknown'
        
        # 提取生命体征
        if 'vital_signs' in data:
            features['vital_signs'] = data['vital_signs']
        
        # 提取检验结果
        if 'lab_results' in data:
            features['lab_results'] = data['lab_results']
        
        return features


if __name__ == '__main__':
    # 测试数据处理器
    processor = DataProcessor()
    
    # 测试数据清洗
    test_data = {
        'patient_id': 'P123456  ',
        'patient_name': '  张三  ',
        'age': 45,
        'gender': '男',
        'phone': '13812345678',
        'id_card': '320311199001011234',
    }
    
    print("原始数据:")
    print(test_data)
    
    print("\n清洗后数据:")
    cleaned = processor.clean(test_data)
    print(cleaned)
    
    print("\n脱敏后数据:")
    masked = processor.mask_sensitive_data(cleaned)
    print(masked)
    
    print("\n提取的特征:")
    features = processor.extract_features(cleaned)
    print(features)
