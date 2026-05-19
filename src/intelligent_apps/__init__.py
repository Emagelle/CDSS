"""
顶层智能应用层

提供临床诊疗智能辅助、病历书写智能辅助、管理决策智能辅助等
面向用户的智能应用功能。
"""

from .clinical_diagnosis import DifferentialDiagnosis, CriticalCareAlert, TreatmentRecommendation
from .medical_record import RecordGenerator
from .management import Dashboard, QualityAnalytics

__all__ = [
    'DifferentialDiagnosis',
    'CriticalCareAlert',
    'TreatmentRecommendation',
    'RecordGenerator',
    'Dashboard',
    'QualityAnalytics',
]
