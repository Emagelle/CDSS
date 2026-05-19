"""
医学知识图谱模块

提供医学知识图谱的构建、查询和管理功能。
"""

import logging
import json
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path

from common.config import load_config
from common.logger import get_logger

logger = get_logger(__name__)


class MedicalKnowledgeGraph:
    """
    医学知识图谱
    
    构建和查询医学知识图谱，支持实体关系推理。
    """
    
    def __init__(self):
        """初始化医学知识图谱"""
        self.config = load_config()
        self.model_config = self.config.get('MODEL_CONFIG', {})
        self.kg_config = self.model_config.get('knowledge_base', {}).get('knowledge_graph', {})
        
        # 图谱路径
        self.kg_path = Path(self.kg_config.get('path', 'data/knowledge_base/graph/'))
        self.kg_path.mkdir(parents=True, exist_ok=True)
        
        # 实体类型和关系类型
        self.entity_types = self.kg_config.get('entity_types', [
            "疾病", "症状", "药物", "检查", "手术", "解剖部位"
        ])
        self.relation_types = self.kg_config.get('relation_types', [
            "引起", "治疗", "检查", "并发", "禁忌"
        ])
        
        # 图谱数据（内存缓存）
        self._entities = {}  # 实体字典
        self._relations = []  # 关系列表
        
        # 加载知识图谱
        self._load_knowledge_graph()
        
        logger.info(f"医学知识图谱初始化完成 - 实体数: {len(self._entities)}, 关系数: {len(self._relations)}")
    
    def query(self, query: str, max_depth: int = 2) -> List[Dict[str, Any]]:
        """
        查询知识图谱
        
        Args:
            query: 查询文本
            max_depth: 最大查询深度
        
        Returns:
            查询结果列表
        """
        logger.debug(f"查询知识图谱: {query}")
        
        # 提取查询中的实体
        query_entities = self._extract_entities(query)
        
        if not query_entities:
            logger.debug("未识别到实体")
            return []
        
        # 从识别的实体开始图遍历
        results = []
        
        for entity_id in query_entities:
            # 获取实体信息
            entity = self._entities.get(entity_id)
            if not entity:
                continue
            
            # 遍历关联的关系
            neighbors = self._get_neighbors(entity_id, max_depth)
            
            results.append({
                'center_entity': entity,
                'neighbors': neighbors,
            })
        
        return results
    
    def add_entity(self, name: str, entity_type: str, properties: Optional[Dict] = None) -> str:
        """
        添加实体
        
        Args:
            name: 实体名称
            entity_type: 实体类型
            properties: 属性字典（可选）
        
        Returns:
            实体ID
        """
        import uuid
        
        # 验证实体类型
        if entity_type not in self.entity_types:
            logger.warning(f"未知的实体类型: {entity_type}")
        
        # 生成唯一ID
        entity_id = str(uuid.uuid4())
        
        # 创建实体
        entity = {
            'id': entity_id,
            'name': name,
            'type': entity_type,
            'properties': properties or {},
            'create_time': self._get_current_time(),
        }
        
        # 添加到图谱
        self._entities[entity_id] = entity
        
        # 持久化保存
        self._save_entity(entity_id, entity)
        
        logger.info(f"添加实体成功 - ID: {entity_id}, 名称: {name}, 类型: {entity_type}")
        
        return entity_id
    
    def add_relation(self, source_id: str, relation_type: str, target_id: str, properties: Optional[Dict] = None) -> bool:
        """
        添加关系
        
        Args:
            source_id: 源实体ID
            relation_type: 关系类型
            target_id: 目标实体ID
            properties: 属性字典（可选）
        
        Returns:
            是否添加成功
        """
        # 验证实体是否存在
        if source_id not in self._entities:
            logger.error(f"源实体不存在: {source_id}")
            return False
        
        if target_id not in self._entities:
            logger.error(f"目标实体不存在: {target_id}")
            return False
        
        # 验证关系类型
        if relation_type not in self.relation_types:
            logger.warning(f"未知的关系类型: {relation_type}")
        
        # 创建关系
        relation = {
            'source': source_id,
            'type': relation_type,
            'target': target_id,
            'properties': properties or {},
            'create_time': self._get_current_time(),
        }
        
        # 添加到图谱
        self._relations.append(relation)
        
        # 持久化保存
        self._save_relation(relation)
        
        logger.info(f"添加关系成功 - {self._entities[source_id]['name']} --[{relation_type}]--> {self._entities[target_id]['name']}")
        
        return True
    
    def get_entity(self, entity_id: str) -> Optional[Dict]:
        """
        获取实体信息
        
        Args:
            entity_id: 实体ID
        
        Returns:
            实体字典，不存在返回None
        """
        return self._entities.get(entity_id)
    
    def find_entities(self, name: str, entity_type: Optional[str] = None) -> List[Dict]:
        """
        查找实体
        
        Args:
            name: 实体名称（模糊匹配）
            entity_type: 实体类型（可选）
        
        Returns:
            实体列表
        """
        results = []
        
        name_lower = name.lower()
        
        for entity_id, entity in self._entities.items():
            # 名称匹配
            if name_lower in entity['name'].lower():
                # 类型过滤
                if entity_type is None or entity['type'] == entity_type:
                    results.append(entity)
        
        return results
    
    def _extract_entities(self, text: str) -> List[str]:
        """
        从文本中提取实体
        
        Args:
            text: 文本
        
        Returns:
            实体ID列表
        """
        # 简化的实体识别（实际应使用NER模型）
        found_entities = []
        
        text_lower = text.lower()
        
        for entity_id, entity in self._entities.items():
            entity_name = entity['name'].lower()
            
            # 简单匹配：如果实体名称出现在文本中
            if entity_name in text_lower:
                found_entities.append(entity_id)
        
        return found_entities
    
    def _get_neighbors(self, entity_id: str, max_depth: int) -> List[Dict]:
        """
        获取邻居节点
        
        Args:
            entity_id: 实体ID
            max_depth: 最大深度
        
        Returns:
            邻居节点列表
        """
        neighbors = []
        visited = set()
        
        self._dfs_traverse(entity_id, 0, max_depth, visited, neighbors)
        
        return neighbors
    
    def _dfs_traverse(self, current_id: str, depth: int, max_depth: int, visited: set, results: List):
        """
        深度优先遍历
        
        Args:
            current_id: 当前节点ID
            depth: 当前深度
            max_depth: 最大深度
            visited: 已访问节点集合
            results: 结果列表
        """
        if depth > max_depth or current_id in visited:
            return
        
        visited.add(current_id)
        
        # 查找所有关系
        for relation in self._relations:
            if relation['source'] == current_id:
                neighbor_id = relation['target']
                neighbor = self._entities.get(neighbor_id)
                
                if neighbor:
                    results.append({
                        'entity': neighbor,
                        'relation': relation,
                        'depth': depth + 1,
                    })
                    
                    # 递归遍历
                    self._dfs_traverse(neighbor_id, depth + 1, max_depth, visited, results)
    
    def _load_knowledge_graph(self):
        """加载知识图谱"""
        logger.debug("加载知识图谱...")
        
        # 加载实体
        entities_file = self.kg_path / 'entities.json'
        if entities_file.exists():
            try:
                with open(entities_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self._entities = {item['id']: item for item in data}
            except Exception as e:
                logger.error(f"加载实体失败: {e}")
        
        # 加载关系
        relations_file = self.kg_path / 'relations.json'
        if relations_file.exists():
            try:
                with open(relations_file, 'r', encoding='utf-8') as f:
                    self._relations = json.load(f)
            except Exception as e:
                logger.error(f"加载关系失败: {e}")
        
        logger.debug(f"知识图谱加载完成 - 实体: {len(self._entities)}, 关系: {len(self._relations)}")
    
    def _save_entity(self, entity_id: str, entity: Dict):
        """
        保存实体到磁盘
        
        Args:
            entity_id: 实体ID
            entity: 实体字典
        """
        # 保存所有实体
        entities_file = self.kg_path / 'entities.json'
        
        try:
            with open(entities_file, 'w', encoding='utf-8') as f:
                json.dump(list(self._entities.values()), f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存实体失败: {e}")
    
    def _save_relation(self, relation: Dict):
        """
        保存关系到磁盘
        
        Args:
            relation: 关系字典
        """
        # 添加关系到列表
        self._relations.append(relation)
        
        # 保存所有关系
        relations_file = self.kg_path / 'relations.json'
        
        try:
            with open(relations_file, 'w', encoding='utf-8') as f:
                json.dump(self._relations, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存关系失败: {e}")
    
    def _get_current_time(self) -> str:
        """获取当前时间字符串"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def build_sample_graph(self):
        """构建示例知识图谱"""
        logger.info("构建示例知识图谱...")
        
        # 添加实体
        disease1 = self.add_entity("急性心肌梗死", "疾病")
        symptom1 = self.add_entity("胸痛", "症状")
        symptom2 = self.add_entity("气短", "症状")
        drug1 = self.add_entity("阿司匹林", "药物")
        exam1 = self.add_entity("心电图", "检查")
        
        # 添加关系
        self.add_relation(disease1, "引起", symptom1)
        self.add_relation(disease1, "引起", symptom2)
        self.add_relation(drug1, "治疗", disease1)
        self.add_relation(exam1, "检查", disease1)
        
        logger.info("示例知识图谱构建完成")


if __name__ == '__main__':
    # 测试医学知识图谱
    try:
        kg = MedicalKnowledgeGraph()
        
        print("测试医学知识图谱:")
        print("=" * 50)
        
        # 构建示例图谱
        print("\n1. 构建示例知识图谱:")
        kg.build_sample_graph()
        print(f"   实体数: {len(kg._entities)}")
        print(f"   关系数: {len(kg._relations)}")
        
        # 测试查询
        print("\n2. 查询知识图谱:")
        results = kg.query("急性心肌梗死的症状")
        print(f"   查询结果: {len(results)} 个中心实体")
        
        # 测试查找实体
        print("\n3. 查找实体:")
        entities = kg.find_entities("胸痛")
        print(f"   找到 {len(entities)} 个相关实体")
        for entity in entities:
            print(f"   - {entity['name']} ({entity['type']})")
        
    except Exception as e:
        print(f"测试失败: {e}")
