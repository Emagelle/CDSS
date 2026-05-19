"""
数据库连接和ORM模块

提供数据库连接管理、ORM模型定义等功能。
"""

import logging
from typing import Optional
from flask import Flask
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, scoped_session, declarative_base
from sqlalchemy.pool import QueuePool

from common.config import load_config
from common.logger import get_logger

logger = get_logger(__name__)

# 创建声明式基类
Base = declarative_base()

# 全局会话管理器
SessionLocal = None
engine = None


def init_db(app: Optional[Flask] = None):
    """
    初始化数据库连接
    
    Args:
        app: Flask应用实例（可选）
    """
    global SessionLocal, engine
    
    # 加载配置
    config = load_config()
    db_config = config.get('DATABASE_CONFIG', {})
    db_type = db_config.get('type', 'postgresql')
    
    # 构建数据库连接字符串
    if db_type == 'postgresql':
        db_url = _build_postgres_url(db_config.get('postgresql', {}))
    elif db_type == 'mysql':
        db_url = _build_mysql_url(db_config.get('mysql', {}))
    elif db_type == 'dm':
        db_url = _build_dm_url(db_config.get('dm', {}))
    else:
        raise ValueError(f"不支持的数据库类型: {db_type}")
    
    # 创建数据库引擎
    engine = create_engine(
        db_url,
        poolclass=QueuePool,
        pool_size=db_config.get('postgresql', {}).get('pool', {}).get('size', 10),
        max_overflow=db_config.get('postgresql', {}).get('pool', {}).get('max_overflow', 20),
        pool_timeout=db_config.get('postgresql', {}).get('pool', {}).get('timeout', 30),
        echo=config.get('DEBUG', False),
    )
    
    # 创建会话工厂
    SessionLocal = scoped_session(
        sessionmaker(autocommit=False, autoflush=False, bind=engine)
    )
    
    # 如果提供了Flask应用，绑定到应用生命周期
    if app is not None:
        app.teardown_appcontext(shutdown_session)
    
    logger.info(f"数据库连接初始化成功 - 类型: {db_type}")


def get_db_session():
    """
    获取数据库会话
    
    Returns:
        SQLAlchemy会话对象
    """
    if SessionLocal is None:
        init_db()
    
    return SessionLocal()


def shutdown_session(exception=None):
    """
    关闭数据库会话
    
    Args:
        exception: 异常对象（可选）
    """
    if SessionLocal is not None:
        SessionLocal.remove()
    
    if exception:
        logger.error(f"数据库会话关闭时发生异常: {exception}")


def create_tables():
    """创建所有表"""
    if engine is None:
        init_db()
    
    Base.metadata.create_all(bind=engine)
    logger.info("数据库表创建成功")


def drop_tables():
    """删除所有表"""
    if engine is None:
        init_db()
    
    Base.metadata.drop_all(bind=engine)
    logger.info("数据库表删除成功")


def check_db_connection() -> bool:
    """
    检查数据库连接
    
    Returns:
        连接是否正常
    """
    try:
        if engine is None:
            init_db()
        
        # 执行简单查询测试连接
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        
        logger.debug("数据库连接正常")
        return True
    
    except Exception as e:
        logger.error(f"数据库连接失败: {e}")
        return False


def _build_postgres_url(config: dict) -> str:
    """
    构建PostgreSQL连接URL
    
    Args:
        config: PostgreSQL配置字典
    
    Returns:
        连接URL
    """
    host = config.get('host', 'localhost')
    port = config.get('port', 5432)
    database = config.get('database', 'cdss_db')
    username = config.get('username', 'cdss_user')
    password = config.get('password', 'cdss_password')
    
    url = f"postgresql://{username}:{password}@{host}:{port}/{database}"
    
    # SSL配置
    ssl_config = config.get('ssl', {})
    if ssl_config.get('enabled', False):
        url += "?sslmode=require"
    
    return url


def _build_mysql_url(config: dict) -> str:
    """
    构建MySQL连接URL
    
    Args:
        config: MySQL配置字典
    
    Returns:
        连接URL
    """
    host = config.get('host', 'localhost')
    port = config.get('port', 3306)
    database = config.get('database', 'cdss_db')
    username = config.get('username', 'cdss_user')
    password = config.get('password', 'cdss_password')
    charset = config.get('charset', 'utf8mb4')
    
    url = f"mysql+pymysql://{username}:{password}@{host}:{port}/{database}?charset={charset}"
    
    return url


def _build_dm_url(config: dict) -> str:
    """
    构建达梦数据库连接URL
    
    Args:
        config: 达梦数据库配置字典
    
    Returns:
        连接URL
    """
    host = config.get('host', 'localhost')
    port = config.get('port', 5236)
    database = config.get('database', 'cdss_db')
    username = config.get('username', 'cdss_user')
    password = config.get('password', 'cdss_password')
    
    # 达梦数据库使用类似Oracle的驱动
    url = f"dm://{username}:{password}@{host}:{port}/{database}"
    
    return url


# 定义ORM模型
class Patient(Base):
    """患者表模型"""
    
    __tablename__ = 'patients'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String(50), unique=True, nullable=False)
    name = Column(String(100))
    gender = Column(String(10))
    age = Column(Integer)
    id_card = Column(String(18))
    phone = Column(String(20))
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'name': self.name,
            'gender': self.gender,
            'age': self.age,
            'id_card': self.id_card,
            'phone': self.phone,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }


class Diagnosis(Base):
    """诊断表模型"""
    
    __tablename__ = 'diagnoses'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String(50), nullable=False)
    visit_id = Column(String(50))
    diagnosis_name = Column(String(200), nullable=False)
    confidence = Column(Float)
    evidence = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'visit_id': self.visit_id,
            'diagnosis_name': self.diagnosis_name,
            'confidence': self.confidence,
            'evidence': self.evidence,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class MedicalRecord(Base):
    """病历文书表模型"""
    
    __tablename__ = 'medical_records'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String(50), nullable=False)
    visit_id = Column(String(50))
    record_type = Column(String(50), nullable=False)
    content = Column(Text, nullable=False)
    word_count = Column(Integer)
    confidence = Column(Float)
    created_by = Column(String(50))
    created_at = Column(DateTime, default=datetime.now)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'visit_id': self.visit_id,
            'record_type': self.record_type,
            'content': self.content,
            'word_count': self.word_count,
            'confidence': self.confidence,
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


if __name__ == '__main__':
    # 测试数据库连接
    print("测试数据库连接:")
    print("=" * 50)
    
    try:
        # 初始化数据库
        init_db()
        
        # 检查连接
        if check_db_connection():
            print("✓ 数据库连接正常")
            
            # 创建表
            create_tables()
            print("✓ 数据库表创建/已存在")
        else:
            print("✗ 数据库连接失败")
    
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        print("请检查数据库配置")
