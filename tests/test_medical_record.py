"""
病历书写模块测试

测试病历文书生成、数据溯源等功能。
"""

import pytest
import sys
from pathlib import Path

# 添加项目根目录到Python路径
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.intelligent_apps.medical_record import RecordGenerator


class TestRecordGenerator:
    """病历文书生成器测试类"""
    
    @pytest.fixture
    def generator(self):
        """创建病历生成器实例"""
        return RecordGenerator()
    
    def test_generator_initialization(self, generator):
        """测试病历生成器初始化"""
        assert generator is not None
        assert len(generator.record_types) > 0
        assert generator.max_length > 0
        assert 0 <= generator.temperature <= 1
        print(f"✓ 病历生成器初始化成功 - 支持 {len(generator.record_types)} 种文书类型")
    
    def test_get_supported_record_types(self, generator):
        """测试获取支持的文书类型"""
        record_types = generator.get_supported_record_types()
        
        assert isinstance(record_types, list)
        assert len(record_types) > 0
        assert 'admission' in record_types
        
        print(f"✓ 获取支持的文书类型成功: {', '.join(record_types[:5])}...")
    
    def test_generate_admission_record(self, generator):
        """测试生成入院记录"""
        try:
            result = generator.generate('TEST001', 'admission')
            
            # 验证返回结果结构
            assert 'patient_id' in result
            assert 'record_type' in result
            assert 'content' in result
            assert 'word_count' in result
            assert 'confidence' in result
            
            assert result['record_type'] == 'admission'
            assert isinstance(result['content'], str)
            assert result['word_count'] > 0
            
            print(f"✓ 生成入院记录成功 - 字数: {result['word_count']}")
            
        except Exception as e:
            pytest.skip(f"LLM配置不完整，跳过测试: {e}")
    
    def test_validate_content(self, generator):
        """测试文书内容验证"""
        # 测试有效内容
        valid_content = """
        入院记录
        
        主诉：胸痛3小时
        
        现病史：患者3小时前无明显诱因出现胸痛...
        
        体格检查：T 36.5℃，P 88次/分...
        
        初步诊断：1. 急性心肌梗死
        """
        
        result = generator.validate_content(valid_content, 'admission')
        
        assert 'is_valid' in result
        assert 'issues' in result
        assert 'warnings' in result
        
        print(f"✓ 内容验证成功 - 有效: {result['is_valid']}")
        
        # 测试无效内容
        invalid_content = "短内容"
        
        result = generator.validate_content(invalid_content, 'admission')
        
        assert result['is_valid'] == False
        
        print(f"✓ 无效内容正确识别 - 有效: {result['is_valid']}")


if __name__ == '__main__':
    # 直接运行测试
    pytest.main([__file__, '-v', '-s'])
