"""
大模型接口模块

提供与大语言模型的交互接口，支持多种LLM供应商。
"""

import logging
from typing import Dict, Any, List, Optional, Generator
from abc import ABC, abstractmethod

from common.config import load_config
from common.logger import get_logger

logger = get_logger(__name__)


class BaseLLMInterface(ABC):
    """
    大模型接口基类
    
    所有LLM接口的抽象基类，定义通用接口。
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化LLM接口
        
        Args:
            config: 配置字典
        """
        self.config = config
        self.model_name = config.get('name', '')
        self.max_tokens = config.get('max_tokens', 4096)
        self.temperature = config.get('temperature', 0.7)
    
    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> str:
        """
        生成文本
        
        Args:
            prompt: 输入提示词
            **kwargs: 其他参数
        
        Returns:
            生成的文本
        """
        pass
    
    @abstractmethod
    def generate_with_context(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """
        基于上下文生成文本
        
        Args:
            messages: 消息列表，格式: [{"role": "user", "content": "..."}]
            **kwargs: 其他参数
        
        Returns:
            生成的文本
        """
        pass
    
    @abstractmethod
    def stream_generate(self, prompt: str, **kwargs) -> Generator[str, None, None]:
        """
        流式生成文本
        
        Args:
            prompt: 输入提示词
            **kwargs: 其他参数
        
        Yields:
            生成的文本片段
        """
        pass


class OpenAIInterface(BaseLLMInterface):
    """
    OpenAI API接口
    
    对接OpenAI的GPT系列模型。
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化OpenAI接口
        
        Args:
            config: 配置字典
        """
        super().__init__(config)
        self.api_key = config.get('api_key', '')
        self.api_base = config.get('api_base', 'https://api.openai.com/v1')
        
        try:
            import openai
            self.client = openai.OpenAI(
                api_key=self.api_key,
                base_url=self.api_base
            )
            logger.info(f"OpenAI接口初始化完成 - 模型: {self.model_name}")
        except ImportError:
            logger.error("openai包未安装，请运行: pip install openai")
            raise
    
    def generate(self, prompt: str, **kwargs) -> str:
        """
        生成文本
        
        Args:
            prompt: 输入提示词
            **kwargs: 其他参数
        
        Returns:
            生成的文本
        """
        try:
            max_tokens = kwargs.get('max_tokens', self.max_tokens)
            temperature = kwargs.get('temperature', self.temperature)
            
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=temperature,
            )
            
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI生成失败: {e}")
            raise
    
    def generate_with_context(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """
        基于上下文生成文本
        
        Args:
            messages: 消息列表
            **kwargs: 其他参数
        
        Returns:
            生成的文本
        """
        try:
            max_tokens = kwargs.get('max_tokens', self.max_tokens)
            temperature = kwargs.get('temperature', self.temperature)
            
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
            )
            
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI生成失败: {e}")
            raise
    
    def stream_generate(self, prompt: str, **kwargs) -> Generator[str, None, None]:
        """
        流式生成文本
        
        Args:
            prompt: 输入提示词
            **kwargs: 其他参数
        
        Yields:
            生成的文本片段
        """
        try:
            max_tokens = kwargs.get('max_tokens', self.max_tokens)
            temperature = kwargs.get('temperature', self.temperature)
            
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=temperature,
                stream=True,
            )
            
            for chunk in response:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            logger.error(f"OpenAI流式生成失败: {e}")
            raise


class HunyuanInterface(BaseLLMInterface):
    """
    腾讯混元API接口
    
    对接腾讯混元大模型。
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化混元接口
        
        Args:
            config: 配置字典
        """
        super().__init__(config)
        self.api_key = config.get('api_key', '')
        self.api_base = config.get('api_base', 'https://api.hunyuan.cloud.tencent.com/hyllm')
        
        try:
            import openai
            self.client = openai.OpenAI(
                api_key=self.api_key,
                base_url=self.api_base
            )
            logger.info(f"混元接口初始化完成 - 模型: {self.model_name}")
        except ImportError:
            logger.error("openai包未安装，请运行: pip install openai")
            raise
    
    def generate(self, prompt: str, **kwargs) -> str:
        """生成文本"""
        try:
            max_tokens = kwargs.get('max_tokens', self.max_tokens)
            temperature = kwargs.get('temperature', self.temperature)
            
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=temperature,
            )
            
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"混元生成失败: {e}")
            raise
    
    def generate_with_context(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """基于上下文生成文本"""
        try:
            max_tokens = kwargs.get('max_tokens', self.max_tokens)
            temperature = kwargs.get('temperature', self.temperature)
            
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
            )
            
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"混元生成失败: {e}")
            raise
    
    def stream_generate(self, prompt: str, **kwargs) -> Generator[str, None, None]:
        """流式生成文本"""
        try:
            max_tokens = kwargs.get('max_tokens', self.max_tokens)
            temperature = kwargs.get('temperature', self.temperature)
            
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=temperature,
                stream=True,
            )
            
            for chunk in response:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            logger.error(f"混元流式生成失败: {e}")
            raise


class LLMInterface:
    """
    LLM接口统一管理器
    
    统一管理多种LLM接口，提供统一的调用接口。
    """
    
    def __init__(self):
        """初始化LLM接口管理器"""
        config = load_config()
        self.model_config = config.get('MODEL_CONFIG', {})
        self.llm_provider = self.model_config.get('llm', {}).get('provider', 'openai')
        
        # 初始化LLM接口
        self.interfaces = {}
        self._init_interfaces()
        
        logger.info(f"LLM接口管理器初始化完成 - 供应商: {self.llm_provider}")
    
    def _init_interfaces(self):
        """初始化各LLM接口"""
        llm_config = self.model_config.get('llm', {})
        models_config = llm_config.get('models', {})
        
        # 初始化OpenAI接口
        if 'openai' in models_config:
            openai_configs = models_config['openai'].get('models', [])
            for model_config in openai_configs:
                if model_config.get('enabled', False):
                    self.interfaces[f"openai/{model_config['name']}"] = OpenAIInterface(model_config)
        
        # 初始化混元接口
        if 'hunyuan' in models_config:
            hunyuan_configs = models_config['hunyuan'].get('models', [])
            for model_config in hunyuan_configs:
                if model_config.get('enabled', False):
                    self.interfaces[f"hunyuan/{model_config['name']}"] = HunyuanInterface(model_config)
    
    def generate(self, prompt: str, model: Optional[str] = None, **kwargs) -> str:
        """
        生成文本
        
        Args:
            prompt: 输入提示词
            model: 指定模型（格式: "provider/model_name"），为None则使用默认模型
            **kwargs: 其他参数
        
        Returns:
            生成的文本
        """
        # 选择模型
        interface = self._get_interface(model)
        
        # 生成文本
        return interface.generate(prompt, **kwargs)
    
    def generate_with_context(self, messages: List[Dict[str, str]], model: Optional[str] = None, **kwargs) -> str:
        """
        基于上下文生成文本
        
        Args:
            messages: 消息列表
            model: 指定模型
            **kwargs: 其他参数
        
        Returns:
            生成的文本
        """
        # 选择模型
        interface = self._get_interface(model)
        
        # 生成文本
        return interface.generate_with_context(messages, **kwargs)
    
    def stream_generate(self, prompt: str, model: Optional[str] = None, **kwargs) -> Generator[str, None, None]:
        """
        流式生成文本
        
        Args:
            prompt: 输入提示词
            model: 指定模型
            **kwargs: 其他参数
        
        Yields:
            生成的文本片段
        """
        # 选择模型
        interface = self._get_interface(model)
        
        # 流式生成
        yield from interface.stream_generate(prompt, **kwargs)
    
    def _get_interface(self, model: Optional[str] = None) -> BaseLLMInterface:
        """
        获取LLM接口
        
        Args:
            model: 模型标识符
        
        Returns:
            LLM接口实例
        """
        if model is None:
            # 使用默认模型（优先级最高的）
            if not self.interfaces:
                raise ValueError("没有可用的LLM接口")
            
            # 返回第一个接口（应该按优先级排序）
            return next(iter(self.interfaces.values()))
        
        # 使用指定模型
        if model not in self.interfaces:
            raise ValueError(f"模型不存在: {model}")
        
        return self.interfaces[model]
    
    def list_available_models(self) -> List[str]:
        """
        列出所有可用的模型
        
        Returns:
            模型标识符列表
        """
        return list(self.interfaces.keys())


if __name__ == '__main__':
    # 测试LLM接口
    try:
        llm_manager = LLMInterface()
        
        print("可用模型:")
        models = llm_manager.list_available_models()
        for model in models:
            print(f"  - {model}")
        
        print("\n测试生成文本:")
        if models:
            response = llm_manager.generate("你好，请介绍一下自己。")
            print(f"  回复: {response}")
    except Exception as e:
        print(f"测试失败: {e}")
        print("请检查LLM配置")
