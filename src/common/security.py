"""
安全工具模块

提供密码哈希、Token管理、权限控制等安全功能。
"""

import hashlib
import secrets
import jwt
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List

from common.config import load_config

# 加载配置
_config = load_config()
_secret_key = _config.get('SECRET_KEY', 'default-secret-key')
_token_expiry_hours = _config.get('TOKEN_EXPIRY_HOURS', 24)


def hash_password(password: str, salt: Optional[str] = None) -> tuple:
    """
    哈希密码
    
    Args:
        password: 明文密码
        salt: 盐值（如果为None则自动生成）
    
    Returns:
        (哈希后的密码, 盐值)
    """
    if salt is None:
        salt = secrets.token_hex(16)
    
    # 使用SHA256哈希密码
    password_hash = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        100000  # 迭代次数
    ).hex()
    
    return password_hash, salt


def verify_password(password: str, password_hash: str, salt: str) -> bool:
    """
    验证密码
    
    Args:
        password: 明文密码
        password_hash: 哈希后的密码
        salt: 盐值
    
    Returns:
        密码是否正确
    """
    computed_hash, _ = hash_password(password, salt)
    return secrets.compare_digest(computed_hash, password_hash)


def generate_token(user_id: str, roles: List[str]) -> str:
    """
    生成JWT Token
    
    Args:
        user_id: 用户ID
        roles: 用户角色列表
    
    Returns:
        JWT Token字符串
    """
    payload = {
        'user_id': user_id,
        'roles': roles,
        'exp': datetime.utcnow() + timedelta(hours=_token_expiry_hours),
        'iat': datetime.utcnow()
    }
    
    token = jwt.encode(payload, _secret_key, algorithm='HS256')
    return token


def verify_token(token: str) -> Dict[str, Any]:
    """
    验证JWT Token
    
    Args:
        token: JWT Token字符串
    
    Returns:
        解码后的payload
    
    Raises:
        jwt.ExpiredSignatureError: Token已过期
        jwt.InvalidTokenError: Token无效
    """
    try:
        payload = jwt.decode(token, _secret_key, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        raise
    except jwt.InvalidTokenError:
        raise


class SecurityManager:
    """
    安全管理器
    
    负责系统的安全功能，包括认证、授权、数据加密等。
    """
    
    def __init__(self, app=None):
        """
        初始化安全管理器
        
        Args:
            app: Flask应用实例
        """
        self.app = app
        self._secret_key = _secret_key
    
    def init_app(self, app=None):
        """
        初始化应用
        
        Args:
            app: Flask应用实例
        """
        if app is not None:
            self.app = app
        
        # 设置Flask应用的secret key
        if self.app is not None:
            self.app.config['SECRET_KEY'] = self._secret_key
    
    @staticmethod
    def check_permission(user_roles: List[str], required_roles: List[str]) -> bool:
        """
        检查用户权限
        
        Args:
            user_roles: 用户角色列表
            required_roles: 需要的角色列表
        
        Returns:
            是否有权限
        """
        # 管理员拥有所有权限
        if 'admin' in user_roles:
            return True
        
        # 检查是否有任一需要的角色
        return any(role in user_roles for role in required_roles)
    
    @staticmethod
    def encrypt_sensitive_data(data: str) -> str:
        """
        加密敏感数据
        
        Args:
            data: 明文数据
        
        Returns:
            加密后的数据
        """
        # 简单示例：实际使用应使用更强的加密算法
        return hashlib.sha256(data.encode('utf-8')).hexdigest()
    
    @staticmethod
    def mask_sensitive_data(data: str, mask_char: str = '*') -> str:
        """
        脱敏敏感数据
        
        Args:
            data: 原始数据
            mask_char: 脱敏字符
        
        Returns:
            脱敏后的数据
        """
        if not data or len(data) < 3:
            return mask_char * len(data) if data else ''
        
        # 保留首尾字符，中间用脱敏字符替换
        return data[0] + mask_char * (len(data) - 2) + data[-1]
