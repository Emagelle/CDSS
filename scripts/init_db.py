"""
数据库初始化脚本

用于初始化数据库，创建表结构和初始数据。
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.data_layer.database import init_db, create_tables, SessionLocal
from src.data_layer.database import Patient, Diagnosis, MedicalRecord
from common.logger import setup_logging, get_logger

# 设置日志
setup_logging()
logger = get_logger(__name__)


def init_database():
    """初始化数据库"""
    print("开始初始化数据库...")
    logger.info("开始初始化数据库...")
    
    try:
        # 初始化数据库连接
        init_db()
        print("✓ 数据库连接初始化成功")
        
        # 创建表
        create_tables()
        print("✓ 数据库表创建成功")
        
        # 创建初始数据
        create_initial_data()
        print("✓ 初始数据创建成功")
        
        print("\n数据库初始化完成!")
        logger.info("数据库初始化完成")
        
    except Exception as e:
        print(f"✗ 数据库初始化失败: {e}")
        logger.error(f"数据库初始化失败: {e}")
        sys.exit(1)


def create_initial_data():
    """创建初始数据"""
    print("\n创建初始数据...")
    
    session = SessionLocal()
    
    try:
        # 创建示例患者
        sample_patient = Patient(
            patient_id='P001',
            name='张三',
            gender='Male',
            age=45,
            id_card='320311197901011234',
            phone='13812345678',
        )
        
        session.add(sample_patient)
        session.commit()
        
        print(f"  ✓ 创建示例患者: {sample_patient.name}")
        
        # 创建示例诊断
        sample_diagnosis = Diagnosis(
            patient_id='P001',
            visit_id='V001',
            diagnosis_name='急性心肌梗死',
            confidence=0.95,
            evidence='胸痛、心电图改变、肌钙蛋白升高',
        )
        
        session.add(sample_diagnosis)
        session.commit()
        
        print(f"  ✓ 创建示例诊断: {sample_diagnosis.diagnosis_name}")
        
        # 创建示例病历
        sample_record = MedicalRecord(
            patient_id='P001',
            visit_id='V001',
            record_type='admission',
            content='入院记录\n\n主诉：胸痛3小时...\n\n初步诊断：急性心肌梗死',
            word_count=500,
            confidence=0.9,
            created_by='doctor001',
        )
        
        session.add(sample_record)
        session.commit()
        
        print(f"  ✓ 创建示例病历: {sample_record.record_type}")
        
    except Exception as e:
        session.rollback()
        raise e
    
    finally:
        session.close()


if __name__ == '__main__':
    init_database()
