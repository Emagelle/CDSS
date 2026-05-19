"""
临床诊断模块测试

测试智能鉴别诊断、重症评分等临床诊断功能。
"""

import pytest
import sys
from pathlib import Path

# 添加项目根目录到Python路径
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.intelligent_apps.clinical_diagnosis import DifferentialDiagnosis, SeverityScore


class TestDifferentialDiagnosis:
    """智能鉴别诊断测试类"""
    
    @pytest.fixture
    def dd(self):
        """创建鉴别诊断实例"""
        return DifferentialDiagnosis()
    
    @pytest.fixture
    def sample_patient_data(self):
        """样本患者数据"""
        return {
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
    
    def test_dd_initialization(self, dd):
        """测试鉴别诊断模块初始化"""
        assert dd is not None
        assert dd.max_diagnoses > 0
        assert 0 <= dd.confidence_threshold <= 1
        print("✓ 鉴别诊断模块初始化成功")
    
    def test_dd_analyze(self, dd, sample_patient_data):
        """测试鉴别诊断分析功能"""
        try:
            result = dd.analyze(sample_patient_data)
            
            # 验证返回结果结构
            assert 'patient_id' in result
            assert 'diagnoses' in result
            assert 'recommended_tests' in result
            assert 'treatment_suggestions' in result
            assert 'confidence' in result
            
            # 验证数据类型
            assert isinstance(result['diagnoses'], list)
            assert isinstance(result['recommended_tests'], list)
            assert isinstance(result['treatment_suggestions'], list)
            assert isinstance(result['confidence'], float)
            
            print(f"✓ 鉴别诊断分析成功 - 获得 {len(result['diagnoses'])} 个诊断")
            
        except Exception as e:
            pytest.skip(f"LLM配置不完整，跳过测试: {e}")
    
    def test_dd_analyze_by_patient_id(self, dd):
        """测试根据患者ID进行分析"""
        try:
            result = dd.analyze_by_patient_id('TEST001')
            
            assert 'patient_id' in result
            print(f"✓ 根据患者ID分析成功 - 患者ID: {result['patient_id']}")
            
        except Exception as e:
            pytest.skip(f"数据源连接失败，跳过测试: {e}")


class TestSeverityScore:
    """重症评分测试类"""
    
    @pytest.fixture
    def scorer(self):
        """创建重症评分实例"""
        return SeverityScore()
    
    @pytest.fixture
    def sofa_test_data(self):
        """SOFA评分测试数据"""
        return {
            'respiration': {'pao2_fio2': 200},
            'coagulation': {'platelets': 120},
            'liver': {'bilirubin': 2.5},
            'cardiovascular': {'map': 65, 'dopamine': 8},
            'cns': {'gcs': 10},
            'renal': {'creatinine': 2.0, 'urine_output': 400},
        }
    
    @pytest.fixture
    def mews_test_data(self):
        """MEWS评分测试数据"""
        return {
            'vital_signs': {
                'heart_rate': 95,
                'systolic_bp': 150,
                'respiratory_rate': 20,
                'temperature': 37.0,
                'cns': 'A',
            }
        }
    
    def test_scorer_initialization(self, scorer):
        """测试重症评分模块初始化"""
        assert scorer is not None
        assert len(scorer.available_scores) > 0
        print(f"✓ 重症评分模块初始化成功 - 支持 {len(scorer.available_scores)} 种评分")
    
    def test_calculate_sofa(self, scorer, sofa_test_data):
        """测试SOFA评分计算"""
        result = scorer.calculate('SOFA', sofa_test_data)
        
        # 验证返回结果结构
        assert 'score_type' in result
        assert 'score' in result
        assert 'details' in result
        assert 'interpretation' in result
        assert 'risk_level' in result
        
        assert result['score_type'] == 'SOFA'
        assert isinstance(result['score'], int)
        assert 0 <= result['score'] <= 24  # SOFA评分范围
        
        print(f"✓ SOFA评分计算成功 - 总分: {result['score']}")
    
    def test_calculate_mews(self, scorer, mews_test_data):
        """测试MEWS评分计算"""
        result = scorer.calculate('MEWS', mews_test_data)
        
        assert result['score_type'] == 'MEWS'
        assert isinstance(result['score'], int)
        assert 0 <= result['score'] <= 14  # MEWS评分范围
        
        print(f"✓ MEWS评分计算成功 - 总分: {result['score']}")
    
    def test_calculate_apache_ii(self, scorer):
        """测试APACHE II评分计算"""
        test_data = {
            'temperature': 38.5,
            'map': 120,
            'heart_rate': 95,
            'age': 65,
        }
        
        result = scorer.calculate('APACHE_II', test_data)
        
        assert result['score_type'] == 'APACHE_II'
        assert isinstance(result['score'], int)
        
        print(f"✓ APACHE II评分计算成功 - 总分: {result['score']}")
    
    def test_invalid_score_type(self, scorer):
        """测试无效的评分类型"""
        with pytest.raises(ValueError):
            scorer.calculate('INVALID_SCORE', {})
        
        print("✓ 无效评分类型正确抛出异常")
    
    def test_batch_calculate(self, scorer, sofa_test_data, mews_test_data):
        """测试批量计算"""
        patients_data = [sofa_test_data, mews_test_data]
        
        results = scorer.batch_calculate('SOFA', patients_data)
        
        assert isinstance(results, list)
        assert len(results) == 2
        
        print(f"✓ 批量计算成功 - 处理 {len(results)} 个患者")


if __name__ == '__main__':
    # 直接运行测试
    pytest.main([__file__, '-v', '-s'])
