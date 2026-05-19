"""
重症评分模块

提供SOFA、MEWS、APACHE II等重症评分功能。
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

from common.config import load_config
from common.logger import get_logger

logger = get_logger(__name__)


class SeverityScore:
    """
    重症评分计算器
    
    提供多种重症评分系统的计算功能。
    """
    
    def __init__(self):
        """初始化重症评分计算器"""
        self.config = load_config()
        self.scores_config = self.config.get('CLINICAL_DIAGNOSIS', {}).get('SEVERITY_SCORES', [])
        
        # 支持的评分系统
        self.available_scores = {
            'SOFA': self.calculate_sofa,
            'MEWS': self.calculate_mews,
            'APACHE_II': self.calculate_apache_ii,
            'SAPS_II': self.calculate_saps_ii,
            'APACHE_III': self.calculate_apache_iii,
        }
        
        logger.info(f"重症评分模块初始化完成 - 支持 {len(self.available_scores)} 种评分")
    
    def calculate(self, score_type: str, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        计算重症评分
        
        Args:
            score_type: 评分类型（SOFA, MEWS, APACHE_II等）
            patient_data: 患者数据
        
        Returns:
            评分结果字典
        """
        if score_type not in self.available_scores:
            raise ValueError(f"不支持的评分类型: {score_type}")
        
        logger.info(f"计算 {score_type} 评分")
        
        # 调用对应的评分函数
        score_func = self.available_scores[score_type]
        score_result = score_func(patient_data)
        
        # 添加元数据
        result = {
            'score_type': score_type,
            'score': score_result['score'],
            'details': score_result['details'],
            'interpretation': score_result.get('interpretation', ''),
            'risk_level': score_result.get('risk_level', 'unknown'),
            'timestamp': datetime.now().isoformat(),
        }
        
        logger.info(f"{score_type} 评分完成: {result['score']} 分")
        
        return result
    
    def calculate_sofa(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        计算SOFA评分（序贯器官衰竭评估）
        
        Args:
            patient_data: 患者数据，需包含各器官系统参数
        
        Returns:
            评分结果
        """
        logger.debug("计算SOFA评分")
        
        # SOFA评分包含6个器官系统
        scores = {
            'respiration': 0,  # 呼吸
            'coagulation': 0,  # 凝血
            'liver': 0,         # 肝脏
            'cardiovascular': 0, # 心血管
            'cns': 0,            # 中枢神经系统
            'renal': 0,          # 肾脏
        }
        
        details = {}
        
        # 呼吸评分（基于PaO2/FiO2）
        respiration = patient_data.get('respiration', {})
        pao2_fio2 = respiration.get('pao2_fio2', 400)
        if pao2_fio2 < 100:
            scores['respiration'] = 4
        elif pao2_fio2 < 200:
            scores['respiration'] = 3
        elif pao2_fio2 < 300:
            scores['respiration'] = 2
        elif pao2_fio2 < 400:
            scores['respiration'] = 1
        
        details['respiration'] = {
            'pao2_fio2': pao2_fio2,
            'score': scores['respiration'],
        }
        
        # 凝血评分（基于血小板）
        coagulation = patient_data.get('coagulation', {})
        platelets = coagulation.get('platelets', 150)
        if platelets < 20:
            scores['coagulation'] = 4
        elif platelets < 50:
            scores['coagulation'] = 3
        elif platelets < 100:
            scores['coagulation'] = 2
        elif platelets < 150:
            scores['coagulation'] = 1
        
        details['coagulation'] = {
            'platelets': platelets,
            'score': scores['coagulation'],
        }
        
        # 肝脏评分（基于胆红素）
        liver = patient_data.get('liver', {})
        bilirubin = liver.get('bilirubin', 1.0)
        if bilirubin >= 12.0:
            scores['liver'] = 4
        elif bilirubin >= 6.0:
            scores['liver'] = 3
        elif bilirubin >= 2.0:
            scores['liver'] = 2
        elif bilirubin >= 1.2:
            scores['liver'] = 1
        
        details['liver'] = {
            'bilirubin': bilirubin,
            'score': scores['liver'],
        }
        
        # 心血管评分（基于血压和血管活性药物）
        cardiovascular = patient_data.get('cardiovascular', {})
        map = cardiovascular.get('map', 70)
        dopamine = cardiovascular.get('dopamine', 0)
        dobutamine = cardiovascular.get('dobutamine', 0)
        epinephrine = cardiovascular.get('epinephrine', 0)
        norepinephrine = cardiovascular.get('norepinephrine', 0)
        
        if dopamine > 15 or epinephrine > 0.1 or norepinephrine > 0.1:
            scores['cardiovascular'] = 4
        elif dopamine > 5 or epinephrine > 0 or norepinephrine > 0:
            scores['cardiovascular'] = 3
        elif dopamine > 0 or dobutamine > 0:
            scores['cardiovascular'] = 2
        elif map < 70:
            scores['cardiovascular'] = 1
        
        details['cardiovascular'] = {
            'map': map,
            'dopamine': dopamine,
            'score': scores['cardiovascular'],
        }
        
        # 中枢神经系统评分（基于GCS）
        cns = patient_data.get('cns', {})
        gcs = cns.get('gcs', 15)
        if gcs < 6:
            scores['cns'] = 4
        elif gcs < 10:
            scores['cns'] = 3
        elif gcs < 13:
            scores['cns'] = 2
        elif gcs < 15:
            scores['cns'] = 1
        
        details['cns'] = {
            'gcs': gcs,
            'score': scores['cns'],
        }
        
        # 肾脏评分（基于肌酐和尿量）
        renal = patient_data.get('renal', {})
        creatinine = renal.get('creatinine', 1.0)
        urine_output = renal.get('urine_output', 1500)
        
        if creatinine >= 5.0 or urine_output < 200:
            scores['renal'] = 4
        elif creatinine >= 3.5 or urine_output < 500:
            scores['renal'] = 3
        elif creatinine >= 2.0:
            scores['renal'] = 2
        elif creatinine >= 1.2:
            scores['renal'] = 1
        
        details['renal'] = {
            'creatinine': creatinine,
            'urine_output': urine_output,
            'score': scores['renal'],
        }
        
        # 计算总分
        total_score = sum(scores.values())
        
        # 解释
        if total_score >= 12:
            interpretation = "严重器官衰竭，死亡率高"
            risk_level = "high"
        elif total_score >= 8:
            interpretation = "明显器官功能障碍"
            risk_level = "moderate"
        elif total_score >= 4:
            interpretation = "轻度器官功能障碍"
            risk_level = "low"
        else:
            interpretation = "器官功能基本正常"
            risk_level = "minimal"
        
        return {
            'score': total_score,
            'details': {
                'scores': scores,
                'parameters': details,
            },
            'interpretation': interpretation,
            'risk_level': risk_level,
        }
    
    def calculate_mews(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        计算MEWS评分（改良早期预警评分）
        
        Args:
            patient_data: 患者数据
        
        Returns:
            评分结果
        """
        logger.debug("计算MEWS评分")
        
        # MEWS评分参数
        scores = {
            'heart_rate': 0,
            'systolic_bp': 0,
            'respiratory_rate': 0,
            'temperature': 0,
            'cns': 0,
        }
        
        vital_signs = patient_data.get('vital_signs', {})
        details = {}
        
        # 心率评分
        hr = vital_signs.get('heart_rate', 70)
        if hr < 40:
            scores['heart_rate'] = 2
        elif hr <= 50:
            scores['heart_rate'] = 1
        elif hr <= 100:
            scores['heart_rate'] = 0
        elif hr <= 110:
            scores['heart_rate'] = 1
        else:
            scores['heart_rate'] = 2
        
        details['heart_rate'] = {'value': hr, 'score': scores['heart_rate']}
        
        # 收缩压评分
        sbp = vital_signs.get('systolic_bp', 120)
        if sbp < 70:
            scores['systolic_bp'] = 3
        elif sbp <= 80:
            scores['systolic_bp'] = 2
        elif sbp <= 100:
            scores['systolic_bp'] = 1
        elif sbp <= 199:
            scores['systolic_bp'] = 0
        else:
            scores['systolic_bp'] = 2
        
        details['systolic_bp'] = {'value': sbp, 'score': scores['systolic_bp']}
        
        # 呼吸频率评分
        rr = vital_signs.get('respiratory_rate', 16)
        if rr < 9:
            scores['respiratory_rate'] = 2
        elif rr <= 14:
            scores['respiratory_rate'] = 0
        elif rr <= 20:
            scores['respiratory_rate'] = 1
        elif rr <= 29:
            scores['respiratory_rate'] = 2
        else:
            scores['respiratory_rate'] = 3
        
        details['respiratory_rate'] = {'value': rr, 'score': scores['respiratory_rate']}
        
        # 体温评分
        temp = vital_signs.get('temperature', 36.5)
        if temp < 35.0:
            scores['temperature'] = 2
        elif temp <= 36.4:
            scores['temperature'] = 1
        elif temp <= 37.4:
            scores['temperature'] = 0
        elif temp <= 38.4:
            scores['temperature'] = 1
        else:
            scores['temperature'] = 2
        
        details['temperature'] = {'value': temp, 'score': scores['temperature']}
        
        # 中枢神经系统评分（AVPU或GCS）
        cns_value = vital_signs.get('cns', 'A')
        if cns_value == 'U' or (isinstance(cns_value, int) and cns_value < 9):
            scores['cns'] = 3
        elif cns_value == 'P' or (isinstance(cns_value, int) and cns_value < 13):
            scores['cns'] = 2
        elif cns_value == 'V' or (isinstance(cns_value, int) and cns_value < 15):
            scores['cns'] = 1
        else:
            scores['cns'] = 0
        
        details['cns'] = {'value': cns_value, 'score': scores['cns']}
        
        # 计算总分
        total_score = sum(scores.values())
        
        # 解释
        if total_score >= 7:
            interpretation = "需要紧急医疗干预，立即通知医生"
            risk_level = "high"
        elif total_score >= 5:
            interpretation = "患者病情恶化风险高，密切观察"
            risk_level = "moderate"
        elif total_score >= 3:
            interpretation = "需要增加观察频率"
            risk_level = "low"
        else:
            interpretation = "病情稳定"
            risk_level = "minimal"
        
        return {
            'score': total_score,
            'details': {
                'scores': scores,
                'parameters': details,
            },
            'interpretation': interpretation,
            'risk_level': risk_level,
        }
    
    def calculate_apache_ii(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        计算APACHE II评分（急性生理学和慢性健康状况评分II）
        
        Args:
            patient_data: 患者数据
        
        Returns:
            评分结果
        """
        logger.debug("计算APACHE II评分")
        
        # APACHE II包含12个生理参数和年龄、慢性健康状况
        # 这里是简化版实现
        
        scores = {}
        details = {}
        
        # 体温
        temp = patient_data.get('temperature', 37.0)
        if temp >= 41 or temp < 30:
            scores['temperature'] = 4
        elif temp >= 39 or temp < 32:
            scores['temperature'] = 3
        elif temp >= 38.5 or temp < 34:
            scores['temperature'] = 1
        else:
            scores['temperature'] = 0
        
        details['temperature'] = {'value': temp, 'score': scores['temperature']}
        
        # 平均动脉压
        map = patient_data.get('map', 70)
        if map >= 160 or map < 50:
            scores['map'] = 4
        elif map >= 130 or map < 60:
            scores['map'] = 3
        elif map >= 110:
            scores['map'] = 2
        elif map < 70:
            scores['map'] = 2
        else:
            scores['map'] = 0
        
        details['map'] = {'value': map, 'score': scores['map']}
        
        # 心率
        hr = patient_data.get('heart_rate', 70)
        if hr >= 180 or hr < 40:
            scores['heart_rate'] = 4
        elif hr >= 140 or hr < 55:
            scores['heart_rate'] = 3
        elif hr >= 110 or hr < 70:
            scores['heart_rate'] = 2
        else:
            scores['heart_rate'] = 0
        
        details['heart_rate'] = {'value': hr, 'score': scores['heart_rate']}
        
        # 简化：只计算部分参数
        # 实际APACHE II包含更多参数
        
        # 年龄加分
        age = patient_data.get('age', 50)
        if age >= 75:
            age_score = 6
        elif age >= 65:
            age_score = 5
        elif age >= 55:
            age_score = 3
        elif age >= 45:
            age_score = 2
        else:
            age_score = 0
        
        details['age'] = {'value': age, 'score': age_score}
        
        # 计算总分（简化）
        total_score = sum(scores.values()) + age_score
        
        # 解释（基于死亡率预测）
        if total_score >= 35:
            mortality = ">80%"
            risk_level = "very_high"
        elif total_score >= 25:
            mortality = "50-80%"
            risk_level = "high"
        elif total_score >= 15:
            mortality = "15-50%"
            risk_level = "moderate"
        elif total_score >= 5:
            mortality = "5-15%"
            risk_level = "low"
        else:
            mortality = "<5%"
            risk_level = "minimal"
        
        return {
            'score': total_score,
            'details': {
                'physiological_scores': scores,
                'age_score': age_score,
                'parameters': details,
            },
            'interpretation': f"预测死亡率: {mortality}",
            'risk_level': risk_level,
            'predicted_mortality': mortality,
        }
    
    def calculate_saps_ii(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """计算SAPS II评分（简化急性生理评分II）"""
        # 简化实现
        logger.debug("计算SAPS II评分")
        
        # TODO: 完整实现SAPS II评分
        total_score = 30  # 示例值
        
        return {
            'score': total_score,
            'details': {},
            'interpretation': f"SAPS II评分: {total_score}",
            'risk_level': 'moderate',
        }
    
    def calculate_apache_iii(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """计算APACHE III评分"""
        # 简化实现
        logger.debug("计算APACHE III评分")
        
        # TODO: 完整实现APACHE III评分
        total_score = 45  # 示例值
        
        return {
            'score': total_score,
            'details': {},
            'interpretation': f"APACHE III评分: {total_score}",
            'risk_level': 'moderate',
        }
    
    def batch_calculate(self, score_type: str, patients_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        批量计算重症评分
        
        Args:
            score_type: 评分类型
            patients_data: 患者数据列表
        
        Returns:
            评分结果列表
        """
        results = []
        
        for patient_data in patients_data:
            try:
                result = self.calculate(score_type, patient_data)
                results.append(result)
            except Exception as e:
                logger.error(f"计算患者评分失败: {e}")
                results.append({
                    'error': str(e),
                    'patient_id': patient_data.get('patient_id', 'unknown'),
                })
        
        return results


if __name__ == '__main__':
    # 测试重症评分
    try:
        scorer = SeverityScore()
        
        print("测试重症评分模块:")
        print("=" * 50)
        
        # 测试SOFA评分
        test_data = {
            'respiration': {'pao2_fio2': 200},
            'coagulation': {'platelets': 120},
            'liver': {'bilirubin': 2.5},
            'cardiovascular': {'map': 65, 'dopamine': 8},
            'cns': {'gcs': 10},
            'renal': {'creatinine': 2.0, 'urine_output': 400},
        }
        
        print("\n1. SOFA评分:")
        sofa_result = scorer.calculate('SOFA', test_data)
        print(f"   总分: {sofa_result['score']}")
        print(f"   解释: {sofa_result['interpretation']}")
        print(f"   风险等级: {sofa_result['risk_level']}")
        
        # 测试MEWS评分
        test_data_2 = {
            'vital_signs': {
                'heart_rate': 95,
                'systolic_bp': 150,
                'respiratory_rate': 20,
                'temperature': 37.0,
                'cns': 'A',
            }
        }
        
        print("\n2. MEWS评分:")
        mews_result = scorer.calculate('MEWS', test_data_2)
        print(f"   总分: {mews_result['score']}")
        print(f"   解释: {mews_result['interpretation']}")
        print(f"   风险等级: {mews_result['risk_level']}")
        
    except Exception as e:
        print(f"测试失败: {e}")
