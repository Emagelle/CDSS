"""
循证医学知识库模块

提供循证医学知识的存储、检索和管理功能。
"""

import logging
import json
from typing import Dict, Any, List, Optional
from pathlib import Path

from common.config import load_config
from common.logger import get_logger

logger = get_logger(__name__)


class EvidenceKnowledgeBase:
    """
    循证医学知识库
    
    存储和管理循证医学知识，支持知识的检索和应用。
    """
    
    def __init__(self):
        """初始化循证医学知识库"""
        self.config = load_config()
        self.model_config = self.config.get('MODEL_CONFIG', {})
        self.kb_config = self.model_config.get('knowledge_base', {}).get('evidence', {})
        
        # 知识库路径
        self.kb_path = Path(self.kb_config.get('path', 'data/knowledge_base/evidence/'))
        self.kb_path.mkdir(parents=True, exist_ok=True)
        
        # 更新配置
        self.update_interval = self.kb_config.get('update_interval', 7)
        self.sources = self.kb_config.get('sources', [])
        
        # 知识库数据（内存缓存）
        self._kb_data = {}
        
        # 加载知识库
        self._load_knowledge_base()
        
        logger.info(f"循证医学知识库初始化完成 - 条目数: {len(self._kb_data)}")
    
    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        搜索知识库
        
        Args:
            query: 搜索查询
            top_k: 返回前k个结果
        
        Returns:
            相关知识列表
        """
        logger.debug(f"搜索知识库: {query}")
        
        # 简化的关键词匹配搜索（实际应使用向量检索）
        results = []
        
        query_lower = query.lower()
        query_keywords = set(query_lower.split())
        
        for doc_id, doc in self._kb_data.items():
            # 计算相似度（简化版）
            content = doc.get('content', '').lower()
            title = doc.get('title', '').lower()
            
            # 关键词匹配
            content_keywords = set(content.split())
            title_keywords = set(title.split())
            
            # 计算重叠度
            overlap_content = len(query_keywords & content_keywords)
            overlap_title = len(query_keywords & title_keywords) * 2  # 标题匹配权重更高
            
            score = overlap_content + overlap_title
            
            if score > 0:
                results.append({
                    'id': doc_id,
                    'title': doc.get('title', ''),
                    'content': doc.get('content', '')[:200] + '...',  # 截取前200字符
                    'score': score,
                    'source': doc.get('source', ''),
                    'update_time': doc.get('update_time', ''),
                })
        
        # 按分数排序
        results.sort(key=lambda x: x['score'], reverse=True)
        
        return results[:top_k]
    
    def add_knowledge(self, title: str, content: str, source: str, metadata: Optional[Dict] = None) -> str:
        """
        添加知识条目
        
        Args:
            title: 标题
            content: 内容
            source: 来源
            metadata: 元数据（可选）
        
        Returns:
            知识ID
        """
        import uuid
        
        # 生成唯一ID
        doc_id = str(uuid.uuid4())
        
        # 创建知识条目
        doc = {
            'id': doc_id,
            'title': title,
            'content': content,
            'source': source,
            'metadata': metadata or {},
            'create_time': self._get_current_time(),
            'update_time': self._get_current_time(),
        }
        
        # 添加到知识库
        self._kb_data[doc_id] = doc
        
        # 持久化保存
        self._save_knowledge(doc_id, doc)
        
        logger.info(f"添加知识条目成功 - ID: {doc_id}, 标题: {title}")
        
        return doc_id
    
    def update_knowledge(self, doc_id: str, **kwargs) -> bool:
        """
        更新知识条目
        
        Args:
            doc_id: 知识ID
            **kwargs: 要更新的字段
        
        Returns:
            是否更新成功
        """
        if doc_id not in self._kb_data:
            logger.error(f"知识条目不存在: {doc_id}")
            return False
        
        # 更新字段
        doc = self._kb_data[doc_id]
        
        for key, value in kwargs.items():
            if key in ['title', 'content', 'source', 'metadata']:
                doc[key] = value
        
        doc['update_time'] = self._get_current_time()
        
        # 持久化保存
        self._save_knowledge(doc_id, doc)
        
        logger.info(f"更新知识条目成功 - ID: {doc_id}")
        
        return True
    
    def delete_knowledge(self, doc_id: str) -> bool:
        """
        删除知识条目
        
        Args:
            doc_id: 知识ID
        
        Returns:
            是否删除成功
        """
        if doc_id not in self._kb_data:
            logger.error(f"知识条目不存在: {doc_id}")
            return False
        
        # 从内存删除
        del self._kb_data[doc_id]
        
        # 从磁盘删除
        doc_file = self.kb_path / f"{doc_id}.json"
        if doc_file.exists():
            doc_file.unlink()
        
        logger.info(f"删除知识条目成功 - ID: {doc_id}")
        
        return True
    
    def list_knowledge(self, source: Optional[str] = None, limit: int = 100, offset: int = 0) -> List[Dict]:
        """
        列出知识条目
        
        Args:
            source: 按来源过滤（可选）
            limit: 返回数量限制
            offset: 偏移量
        
        Returns:
            知识条目列表
        """
        results = []
        
        for doc_id, doc in self._kb_data.items():
            # 来源过滤
            if source and doc.get('source') != source:
                continue
            
            results.append({
                'id': doc_id,
                'title': doc.get('title', ''),
                'source': doc.get('source', ''),
                'update_time': doc.get('update_time', ''),
            })
        
        # 按更新时间排序
        results.sort(key=lambda x: x['update_time'], reverse=True)
        
        return results[offset:offset + limit]
    
    def _load_knowledge_base(self):
        """加载知识库"""
        logger.debug("加载知识库...")
        
        # 从磁盘加载所有知识条目
        for doc_file in self.kb_path.glob('*.json'):
            try:
                with open(doc_file, 'r', encoding='utf-8') as f:
                    doc = json.load(f)
                    self._kb_data[doc['id']] = doc
            except Exception as e:
                logger.error(f"加载知识条目失败 {doc_file}: {e}")
        
        logger.debug(f"知识库加载完成 - 共 {len(self._kb_data)} 个条目")
    
    def _save_knowledge(self, doc_id: str, doc: Dict):
        """
        保存知识条目到磁盘
        
        Args:
            doc_id: 知识ID
            doc: 知识条目
        """
        doc_file = self.kb_path / f"{doc_id}.json"
        
        try:
            with open(doc_file, 'w', encoding='utf-8') as f:
                json.dump(doc, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存知识条目失败 {doc_id}: {e}")
    
    def _get_current_time(self) -> str:
        """获取当前时间字符串"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def update_from_source(self, source_name: str) -> int:
        """
        从数据源更新知识
        
        Args:
            source_name: 数据源名称
        
        Returns:
            更新的知识条目数
        """
        logger.info(f"从数据源更新知识: {source_name}")
        
        # TODO: 实现从实际数据源（如PubMed、UpToDate等）获取最新知识
        
        # 示例：添加示例知识
        count = 0
        
        if source_name == 'PubMed':
            # 模拟从PubMed获取数据
            example_knowledge = [
                {
                    'title': '急性心肌梗死的诊断和治疗指南（2024版）',
                    'content': '急性心肌梗死（AMI）是由于冠状动脉急性阻塞导致的心肌缺血坏死...',
                    'source': 'PubMed',
                },
                {
                    'title': '社区获得性肺炎的诊疗规范',
                    'content': '社区获得性肺炎（CAP）是常见的呼吸道感染疾病...',
                    'source': 'PubMed',
                },
            ]
            
            for knowledge in example_knowledge:
                self.add_knowledge(
                    title=knowledge['title'],
                    content=knowledge['content'],
                    source=knowledge['source'],
                )
                count += 1
        
        logger.info(f"从数据源更新完成: {source_name}, 新增 {count} 条知识")
        
        return count


if __name__ == '__main__':
    # 测试循证医学知识库
    try:
        kb = EvidenceKnowledgeBase()
        
        print("测试循证医学知识库:")
        print("=" * 50)
        
        # 测试添加知识
        print("\n1. 添加知识条目:")
        doc_id = kb.add_knowledge(
            title='测试知识条目',
            content='这是一条测试知识内容...',
            source='Manual',
        )
        print(f"   添加成功 - ID: {doc_id}")
        
        # 测试搜索
        print("\n2. 搜索知识:")
        results = kb.search('急性心肌梗死', top_k=3)
        print(f"   找到 {len(results)} 条相关知识")
        for i, result in enumerate(results, 1):
            print(f"   {i}. {result['title']} (分数: {result['score']})")
        
        # 测试列出知识
        print("\n3. 列出知识条目:")
        knowledge_list = kb.list_knowledge(limit=5)
        print(f"   共 {len(knowledge_list)} 条知识")
        for knowledge in knowledge_list:
            print(f"   - {knowledge['title']}")
        
    except Exception as e:
        print(f"测试失败: {e}")
