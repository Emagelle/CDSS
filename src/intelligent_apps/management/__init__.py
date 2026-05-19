"""
管理决策智能辅助模块

提供医疗管理驾驶舱、诊疗质量分析等功能，
为精细化管理提供精准数据支撑。
"""

from .dashboard import Dashboard
from .quality_analytics import QualityAnalytics

__all__ = [
    'Dashboard',
    'QualityAnalytics',
]
