"""
管理决策模块测试

测试医疗管理驾驶舱、质量分析等功能。
"""

import pytest
import sys
from pathlib import Path

# 添加项目根目录到Python路径
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.intelligent_apps.management import Dashboard, QualityAnalytics


class TestDashboard:
    """管理驾驶舱测试类"""
    
    @pytest.fixture
    def dashboard(self):
        """创建驾驶舱实例"""
        return Dashboard()
    
    def test_dashboard_initialization(self, dashboard):
        """测试驾驶舱初始化"""
        assert dashboard is not None
        assert dashboard.refresh_interval > 0
        assert dashboard.data_retention_days > 0
        assert len(dashboard.dimensions) > 0
        
        print(f"✓ 管理驾驶舱初始化成功 - 刷新间隔: {dashboard.refresh_interval}秒")
    
    def test_get_overview(self, dashboard):
        """测试获取总览数据"""
        result = dashboard.get_overview()
        
        # 验证返回结果结构
        assert 'time_range' in result
        assert 'statistics' in result
        assert 'trends' in result
        assert 'timestamp' in result
        
        assert 'start' in result['time_range']
        assert 'end' in result['time_range']
        assert 'total_patients' in result['statistics']
        
        print(f"✓ 获取总览数据成功 - 患者总数: {result['statistics']['total_patients']}")
    
    def test_get_department_stats(self, dashboard):
        """测试获取科室统计"""
        # 测试所有科室
        result = dashboard.get_department_stats()
        
        assert 'departments' in result or 'department' in result
        
        print(f"✓ 获取科室统计成功")
        
        # 测试单个科室
        result = dashboard.get_department_stats('内科')
        
        assert 'department' in result
        assert result['department'] == '内科'
        
        print(f"✓ 获取单个科室统计成功 - 科室: {result['department']}")
    
    def test_get_alert_summary(self, dashboard):
        """测试获取预警总览"""
        result = dashboard.get_alert_summary()
        
        assert 'total_alerts' in result
        assert 'by_severity' in result
        assert 'response_rate' in result
        
        print(f"✓ 获取预警总览成功 - 预警总数: {result['total_alerts']}")
    
    def test_get_quality_metrics(self, dashboard):
        """测试获取质量指标"""
        result = dashboard.get_quality_metrics('department')
        
        assert 'dimension' in result
        assert 'metrics' in result
        assert 'trends' in result
        
        assert result['dimension'] == 'department'
        assert 'diagnosis_accuracy' in result['metrics']
        
        print(f"✓ 获取质量指标成功 - 诊断准确率: {result['metrics']['diagnosis_accuracy']*100:.1f}%")


if __name__ == '__main__':
    # 直接运行测试
    pytest.main([__file__, '-v', '-s'])
