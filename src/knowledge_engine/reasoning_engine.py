"""
推理引擎模块

基于大模型推理能力，融合循证医学知识库和医学知识图谱，
提供智能推理和决策支持。
"""

import logging
import json
from typing import Dict, Any, List, Optional
from datetime import datetime

from common.config import load_config
from common.logger import get_logger
from .llm_interface import LLMInterface
from .evidence_knowledge_base import EvidenceKnowledgeBase
from .medical_knowledge_graph import MedicalKnowledgeGraph

logger = get_logger(__name__)


class ReasoningEngine:
    """
    推理引擎
    
    融合大模型推理、循证医学知识库和医学知识图谱，
    提供多层次的智能推理能力。
    """
    
    def __init__(self):
        """初始化推理引擎"""
        self.config = load_config()
        self.model_config = self.config.get('MODEL_CONFIG', {})
        self.reasoning_config = self.model_config.get('reasoning', {})
        
        # 初始化LLM接口
        self.llm = LLMInterface()
        
        # 初始化知识库
        self.evidence_kb = EvidenceKnowledgeBase()
        self.knowledge_graph = MedicalKnowledgeGraph()
        
        # 推理策略
        self.strategy = self.reasoning_config.get('strategy', 'chain_of_thought')
        self.max_iterations = self.reasoning_config.get('max_iterations', 5)
        self.timeout = self.reasoning_config.get('timeout', 60)
        
        # 是否启用知识增强
        self.knowledge_graph_enabled = self.reasoning_config.get('knowledge_graph_enabled', True)
        self.evidence_knowledge_enabled = self.reasoning_config.get('evidence_knowledge_enabled', True)
        
        logger.info(f"推理引擎初始化完成 - 策略: {self.strategy}")
    
    def reason(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        执行推理
        
        Args:
            query: 查询/问题
            context: 上下文信息（可选）
        
        Returns:
            推理结果字典
        """
        logger.info(f"开始推理 - 查询: {query[:50]}...")
        
        # 根据策略选择推理方法
        if self.strategy == 'direct':
            result = self._direct_reasoning(query, context)
        elif self.strategy == 'chain_of_thought':
            result = self._chain_of_thought_reasoning(query, context)
        elif self.strategy == 'tree_of_thought':
            result = self._tree_of_thought_reasoning(query, context)
        else:
            logger.warning(f"未知的推理策略: {self.strategy}，使用默认策略")
            result = self._chain_of_thought_reasoning(query, context)
        
        logger.info(f"推理完成 - 置信度: {result.get('confidence', 0):.2f}")
        return result
    
    def _direct_reasoning(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        直接推理（单次推理）
        
        Args:
            query: 查询/问题
            context: 上下文信息
        
        Returns:
            推理结果
        """
        # 构建提示词
        prompt = self._build_prompt(query, context)
        
        # 调用LLM生成回复
        response = self.llm.generate(prompt)
        
        # 解析结果
        result = self._parse_response(response)
        
        return result
    
    def _chain_of_thought_reasoning(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        思维链推理（逐步推理）
        
        Args:
            query: 查询/问题
            context: 上下文信息
        
        Returns:
            推理结果
        """
        # 构建思维链提示词
        prompt = self._build_cot_prompt(query, context)
        
        # 调用LLM生成回复
        response = self.llm.generate(prompt)
        
        # 解析思维链结果
        result = self._parse_cot_response(response)
        
        return result
    
    def _tree_of_thought_reasoning(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        思维树推理（多路径探索）
        
        Args:
            query: 查询/问题
            context: 上下文信息
        
        Returns:
            推理结果
        """
        # 初始化推理树
        reasoning_tree = [{'thought': query, 'children': [], 'score': 0.0}]
        
        # 多轮迭代探索
        for i in range(self.max_iterations):
            # 生成多个可能的推理路径
            candidates = self._generate_candidates(reasoning_tree)
            
            if not candidates:
                break
            
            # 评估各路径
            evaluated = self._evaluate_candidates(candidates)
            
            # 选择最佳路径
            best_candidate = max(evaluated, key=lambda x: x['score'])
            reasoning_tree.append(best_candidate)
            
            # 检查是否达到最终答案
            if best_candidate.get('is_final', False):
                break
        
        # 整合推理结果
        result = self._synthesize_tree_result(reasoning_tree)
        
        return result
    
    def _build_prompt(self, query: str, context: Optional[Dict[str, Any]] = None) -> str:
        """
        构建提示词
        
        Args:
            query: 查询/问题
            context: 上下文信息
        
        Returns:
            完整的提示词
        """
        # 基础提示词
        prompt = f"用户问题：{query}\n\n"
        
        # 添加上下文
        if context:
            prompt += f"上下文信息：\n{json.dumps(context, ensure_ascii=False, indent=2)}\n\n"
        
        # 添加知识库信息
        if self.evidence_knowledge_enabled:
            evidence = self.evidence_kb.search(query)
            if evidence:
                prompt += f"相关知识：\n{evidence}\n\n"
        
        # 添加知识图谱信息
        if self.knowledge_graph_enabled:
            kg_info = self.knowledge_graph.query(query)
            if kg_info:
                prompt += f"知识图谱信息：\n{kg_info}\n\n"
        
        prompt += "请提供详细、准确的回答。"
        
        return prompt
    
    def _build_cot_prompt(self, query: str, context: Optional[Dict[str, Any]] = None) -> str:
        """
        构建思维链提示词
        
        Args:
            query: 查询/问题
            context: 上下文信息
        
        Returns:
            思维链提示词
        """
        prompt = f"请逐步思考以下问题：\n\n{query}\n\n"
        
        # 添加上下文
        if context:
            prompt += f"已知信息：\n{json.dumps(context, ensure_ascii=False, indent=2)}\n\n"
        
        # 添加知识库信息
        if self.evidence_knowledge_enabled:
            evidence = self.evidence_kb.search(query)
            if evidence:
                prompt += f"参考资料：\n{evidence}\n\n"
        
        prompt += """请按照以下步骤进行思考：
1. 理解问题：明确问题的核心要素
2. 分析已知信息：梳理已有的关键信息
3. 推理过程：逐步推导，给出每一步的推理依据
4. 得出结论：给出最终答案，并说明置信度

请详细输出每一步的思考过程。"""
        
        return prompt
    
    def _parse_response(self, response: str) -> Dict[str, Any]:
        """
        解析LLM响应
        
        Args:
            response: LLM生成的文本
        
        Returns:
            解析后的结果字典
        """
        # 简单解析：实际应用中应根据具体格式解析
        result = {
            'answer': response,
            'confidence': 0.8,  # 默认值
            'reasoning': '',
            'timestamp': datetime.now().isoformat(),
        }
        
        return result
    
    def _parse_cot_response(self, response: str) -> Dict[str, Any]:
        """
        解析思维链响应
        
        Args:
            response: LLM生成的思维链文本
        
        Returns:
            解析后的结果字典
        """
        # 解析思维步骤
        steps = []
        lines = response.split('\n')
        
        current_step = ''
        for line in lines:
            if line.strip():
                current_step += line + '\n'
            else:
                if current_step:
                    steps.append(current_step.strip())
                    current_step = ''
        
        if current_step:
            steps.append(current_step.strip())
        
        # 构建结果
        result = {
            'answer': steps[-1] if steps else response,
            'reasoning_steps': steps,
            'confidence': 0.85,  # 思维链通常更可靠
            'timestamp': datetime.now().isoformat(),
        }
        
        return result
    
    def _generate_candidates(self, reasoning_tree: List[Dict]) -> List[Dict]:
        """
        生成候选推理路径
        
        Args:
            reasoning_tree: 当前推理树
        
        Returns:
            候选路径列表
        """
        # 获取当前最新节点
        current_node = reasoning_tree[-1]
        
        # 构建提示词生成多个候选
        prompt = f"当前思考：{current_node['thought']}\n\n请生成3-5个不同的后续思考方向，每个方向一行。"
        
        response = self.llm.generate(prompt)
        
        # 解析候选
        candidates = []
        for line in response.split('\n'):
            line = line.strip()
            if line:
                candidates.append({
                    'thought': line,
                    'parent': current_node,
                    'children': [],
                    'score': 0.0,
                })
        
        return candidates
    
    def _evaluate_candidates(self, candidates: List[Dict]) -> List[Dict]:
        """
        评估候选推理路径
        
        Args:
            candidates: 候选路径列表
        
        Returns:
            评估后的候选路径列表
        """
        for candidate in candidates:
            # 构建评估提示词
            prompt = f"评估以下思考的质量（0-1分）：\n{candidate['thought']}\n\n只输出分数，不要输出其他内容。"
            
            try:
                score_response = self.llm.generate(prompt, max_tokens=10)
                score = float(score_response.strip())
                candidate['score'] = max(0.0, min(1.0, score))
            except Exception:
                candidate['score'] = 0.5  # 默认中等分数
        
        return candidates
    
    def _synthesize_tree_result(self, reasoning_tree: List[Dict]) -> Dict[str, Any]:
        """
        整合推理树结果
        
        Args:
            reasoning_tree: 推理树
        
        Returns:
            整合后的结果字典
        """
        # 提取所有思考步骤
        steps = [node['thought'] for node in reasoning_tree]
        
        # 生成最终答案
        prompt = f"基于以下思考过程，给出最终答案：\n\n" + '\n'.join(steps)
        final_answer = self.llm.generate(prompt)
        
        # 构建结果
        result = {
            'answer': final_answer,
            'reasoning_steps': steps,
            'confidence': sum(node.get('score', 0.5) for node in reasoning_tree) / len(reasoning_tree),
            'timestamp': datetime.now().isoformat(),
        }
        
        return result
    
    def batch_reason(self, queries: List[str], contexts: Optional[List[Dict]] = None) -> List[Dict[str, Any]]:
        """
        批量推理
        
        Args:
            queries: 查询列表
            contexts: 上下文列表（可选）
        
        Returns:
            推理结果列表
        """
        results = []
        
        for i, query in enumerate(queries):
            context = contexts[i] if contexts else None
            result = self.reason(query, context)
            results.append(result)
        
        return results


if __name__ == '__main__':
    # 测试推理引擎
    try:
        engine = ReasoningEngine()
        
        print("测试推理引擎:")
        print("=" * 50)
        
        # 测试直接推理
        query = "患者出现发热、咳嗽、乏力症状，可能是什么疾病？"
        print(f"查询: {query}")
        print("-" * 50)
        
        result = engine.reason(query)
        print(f"回答: {result['answer']}")
        print(f"置信度: {result['confidence']:.2f}")
        
    except Exception as e:
        print(f"测试失败: {e}")
        print("请确保正确配置了LLM接口")
