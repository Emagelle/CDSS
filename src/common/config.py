"""
配置管理模块

负责加载和管理系统配置，支持从YAML文件和环境变量加载配置。
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any

# 配置根目录
CONFIG_DIR = Path(__file__).parent.parent.parent / 'config'

# 默认配置
DEFAULT_CONFIG = {
    'HOST': '0.0.0.0',
    'PORT': 5000,
    'DEBUG': False,
    'VERSION': '1.0.0',
    'ENV': 'development',
}


def load_config(config_name: str = 'development') -> Dict[str, Any]:
    """
    加载配置
    
    Args:
        config_name: 配置名称 ('development', 'production', 'testing')
    
    Returns:
        配置字典
    """
    # 加载默认配置
    config = DEFAULT_CONFIG.copy()
    
    # 加载YAML配置文件
    config_file = CONFIG_DIR / 'config.yaml'
    if config_file.exists():
        with open(config_file, 'r', encoding='utf-8') as f:
            yaml_config = yaml.safe_load(f)
            if yaml_config:
                _flatten_config(yaml_config, config)
    
    # 根据环境加载特定配置
    if config_name != 'development':
        env_config_file = CONFIG_DIR / f'config.{config_name}.yaml'
        if env_config_file.exists():
            with open(env_config_file, 'r', encoding='utf-8') as f:
                yaml_config = yaml.safe_load(f)
                if yaml_config:
                    _flatten_config(yaml_config, config)
    
    # 从环境变量覆盖配置
    _load_from_env(config)
    
    # 加载模型配置
    model_config_file = CONFIG_DIR / 'model_config.yaml'
    if model_config_file.exists():
        with open(model_config_file, 'r', encoding='utf-8') as f:
            model_config = yaml.safe_load(f)
            if model_config:
                config['MODEL_CONFIG'] = model_config
    
    # 加载数据库配置
    database_config_file = CONFIG_DIR / 'database_config.yaml'
    if database_config_file.exists():
        with open(database_config_file, 'r', encoding='utf-8') as f:
            db_config = yaml.safe_load(f)
            if db_config:
                config['DATABASE_CONFIG'] = db_config
    
    return config


def _flatten_config(yaml_config: Dict, flat_config: Dict, prefix: str = ''):
    """
    将嵌套的YAML配置扁平化为点分隔的配置项
    
    Args:
        yaml_config: YAML配置字典
        flat_config: 扁平配置字典
        prefix: 配置项前缀
    """
    for key, value in yaml_config.items():
        config_key = f"{prefix}_{key}".upper() if prefix else key.upper()
        
        if isinstance(value, dict):
            _flatten_config(value, flat_config, config_key)
        else:
            flat_config[config_key] = value


def _load_from_env(config: Dict[str, Any]):
    """
    从环境变量加载配置
    
    Args:
        config: 配置字典
    """
    # 环境变量映射
    env_mapping = {
        'ENV': 'ENV',
        'HOST': 'HOST',
        'PORT': 'PORT',
        'DEBUG': 'DEBUG',
        'SECRET_KEY': 'SECRET_KEY',
        'DATABASE_URL': 'DATABASE_URL',
    }
    
    for env_key, config_key in env_mapping.items():
        env_value = os.getenv(env_key)
        if env_value is not None:
            # 类型转换
            if config_key in ['PORT']:
                env_value = int(env_value)
            elif config_key in ['DEBUG']:
                env_value = env_value.lower() in ('true', '1', 'yes')
            
            config[config_key] = env_value
    
    # 加载.env文件
    env_file = CONFIG_DIR / '.env'
    if env_file.exists():
        _load_env_file(env_file, config)


def _load_env_file(env_file: Path, config: Dict[str, Any]):
    """
    加载.env文件
    
    Args:
        env_file: .env文件路径
        config: 配置字典
    """
    with open(env_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            
            # 跳过注释和空行
            if not line or line.startswith('#'):
                continue
            
            # 解析键值对
            if '=' in line:
                key, value = line.split('=', 1)
                key = key.strip()
                value = value.strip()
                
                # 移除引号
                if (value.startswith('"') and value.endswith('"')) or \
                   (value.startswith("'") and value.endswith("'")):
                    value = value[1:-1]
                
                # 添加到配置
                config[key] = value


if __name__ == '__main__':
    # 测试配置加载
    config = load_config('development')
    print("配置加载成功:")
    for key, value in config.items():
        print(f"  {key}: {value}")
