"""
病历书写智能辅助模块

提供一键生成入院记录、病程记录、手术记录、出院小结等
10余类病历文书的功能。
"""

from .record_generator import RecordGenerator
from .data_traceability import DataTraceability

__all__ = [
    'RecordGenerator',
    'DataTraceability',
]
