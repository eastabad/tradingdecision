"""
智能化当前级别ABC评分系统
Intelligent Current-Timeframe ABC Rating System

统一两阶段过滤流程 - 阶段1：当前级别ABC评分
1. 评分加权系统（归一化）- Main Trend 50% + Wave 40% + Structure 10%
2. 交易决策与分级（A/B/C）
3. 无硬性过滤，所有信号都会得到ABC评级
"""

import logging
from typing import Dict, Tuple, Optional

logger = logging.getLogger(__name__)


class IntelligentFilter:
    """
    智能化当前级别ABC评分器
    
    权重配置：
    - Main Trend Score: 50%
    - Wave Momentum Score: 40%
    - Structural Score: 10%
    """
    
    WEIGHT_MAIN_TREND = 0.50
    WEIGHT_WAVE = 0.40
    WEIGHT_STRUCTURAL = 0.10
    
    MAX_MAIN_TREND = 6.0
    MAX_WAVE = 5.0
    MAX_STRUCTURAL = 2.0
    
    def __init__(self):
        pass
    
    def filter_signal(
        self,
        direction: str,
        indicator_data: Dict,
        reference_price: float,
        skip_hard_filter: bool = False
    ) -> Tuple[bool, str, str]:
        """
        信号过滤方法（兼容旧接口）
        
        参数:
            direction: 交易方向 ("long" 或 "short")
            indicator_data: 采集到的指标数据字典
            reference_price: 参考价格
            skip_hard_filter: 跳过硬性过滤（已废弃，保留参数用于兼容）
        
        返回:
            Tuple[bool, str, str]: (is_passed, grade, reason)
            - is_passed: 总是True（无硬性过滤）
            - grade: 评级 'A+' | 'A' | 'B' | 'C'
            - reason: 评级原因
        """
        result = self.calculate_rating(
            direction=direction,
            indicator_data=indicator_data,
            reference_price=reference_price
        )
        
        # 构建评级原因
        score = result.get('score', 0)
        rating = result.get('rating', 'C')
        wm_value = result.get('wm_value', 0)
        score_details = result.get('score_details', {})
        
        # 检查是否有错误
        if 'error' in result:
            reason = f"评级计算错误: {result['error']}"
            return True, 'C', reason
        
        # 构建详细原因
        momentum_check = score_details.get('momentum_check', {})
        tsi_check = score_details.get('tsi_check', {})
        
        reason_parts = []
        reason_parts.append(f"归一化总分={score:.4f}")
        
        if momentum_check.get('passed'):
            reason_parts.append(f"动能一致性✓({momentum_check.get('details', '')})")
        else:
            reason_parts.append(f"动能一致性✗({momentum_check.get('details', '')})")
        
        if tsi_check.get('passed'):
            reason_parts.append(f"TSI阈值✓({tsi_check.get('details', '')})")
        else:
            reason_parts.append(f"TSI阈值✗({tsi_check.get('details', '')})")
        
        reason = ", ".join(reason_parts)
        
        # 所有信号都通过（无硬性过滤），返回评级
        return True, rating, reason
    
    def calculate_rating(
        self,
        direction: str,
        indicator_data: Dict,
        reference_price: float
    ) -> Dict:
        """
        计算当前级别自我信号智能评级
        
        新规则：
        1. 动能指标一致性：TSIHA、TSIMASTATUS、RSIHA至少2个与方向一致
        2. TSI阈值检查：做多避免超买，做空避免超卖
        
        参数:
            direction: 交易方向 ("long" 或 "short")
            indicator_data: 采集到的指标数据字典
            reference_price: 参考价格（通常是信号价格）
        
        返回:
            {
                'rating': 'A+' | 'A' | 'B' | 'C',
                'score': float,
                'wm_value': float,  # TSI值
                'score_details': dict
            }
        """
        logger.info("=" * 60)
        logger.info("🧠 开始当前级别自我信号智能评级")
        logger.info(f"📊 方向: {direction}, 参考价格: {reference_price}")
        logger.info("=" * 60)
        
        try:
            # 提取关键指标
            tsi = indicator_data.get('TSI', 0)
            tsiha = indicator_data.get('TSIHA', 0)
            tsimastatus = indicator_data.get('TSIMASTATUS', 0)
            rsiha = indicator_data.get('RSIHA', 0)
            wavematrixtrend = indicator_data.get('Wavematrixtrend', 0)
            
            logger.info(f"📊 TSI={tsi}, TSIHA={tsiha}, TSIMASTATUS={tsimastatus}, RSIHA={rsiha}, Wavematrixtrend={wavematrixtrend}")
            
            # 步骤1：动能指标一致性检查（4个指标）
            momentum_check = self._check_momentum_consistency(
                direction, tsiha, tsimastatus, rsiha, wavematrixtrend
            )
            
            # 步骤2：TSI阈值检查
            tsi_check = self._check_tsi_threshold(direction, tsi)
            
            # 步骤3：评分加权系统
            normalized_total_score, score_details = self._step2_scoring_system(
                direction, indicator_data, reference_price
            )
            
            # 添加检查结果到详情
            score_details['momentum_check'] = momentum_check
            score_details['tsi_check'] = tsi_check
            score_details['tsi_value'] = tsi
            
            logger.info(f"📊 归一化总分: {normalized_total_score:.4f}")
            logger.info(f"📋 动能一致性: {momentum_check}")
            logger.info(f"📋 TSI阈值检查: {tsi_check}")
            
            # 步骤4：计算最终评级（考虑新规则）
            rating = self._calculate_grade_with_rules(
                direction, normalized_total_score, momentum_check, tsi_check
            )
            
            result = {
                'rating': rating,
                'score': round(normalized_total_score, 4),
                'wm_value': round(tsi, 2),  # WMvalue = TSI值
                'score_details': score_details
            }
            
            logger.info(f"🎯 评级结果: {rating}, 总分: {normalized_total_score:.4f}, WMvalue: {tsi:.2f}")
            logger.info("=" * 60)
            
            return result
            
        except Exception as e:
            logger.error(f"❌ 评分出错: {e}", exc_info=True)
            return {
                'rating': 'C',
                'score': 0.0,
                'wm_value': 0.0,
                'score_details': {},
                'error': str(e)
            }
    
    def _check_momentum_consistency(
        self,
        direction: str,
        tsiha: int,
        tsimastatus: int,
        rsiha: int,
        wavematrixtrend: float
    ) -> Dict:
        """
        检查动能指标一致性（4个指标）
        
        规则：TSIHA、TSIMASTATUS、RSIHA、Wavematrixtrend至少3个与方向一致
        - TSIHA: 1 = 看涨, -1 = 看跌
        - TSIMASTATUS: 1 = 看涨, -1 = 看跌
        - RSIHA: 1 = 看涨, -1 = 看跌
        - Wavematrixtrend: 2=强势上涨, 1=上涨, -1=下跌, -2=强势下跌
        
        返回:
            {
                'passed': bool,
                'aligned_count': int,
                'details': str,
                'wavematrix_status': str
            }
        """
        expected_value = 1 if direction == "long" else -1
        
        aligned_indicators = []
        if tsiha == expected_value:
            aligned_indicators.append('TSIHA')
        if tsimastatus == expected_value:
            aligned_indicators.append('TSIMASTATUS')
        if rsiha == expected_value:
            aligned_indicators.append('RSIHA')
        
        # Wavematrixtrend判断：做多时>0，做空时<0
        wavematrix_aligned = False
        if direction == "long" and wavematrixtrend > 0:
            aligned_indicators.append('Wavematrixtrend')
            wavematrix_aligned = True
        elif direction == "short" and wavematrixtrend < 0:
            aligned_indicators.append('Wavematrixtrend')
            wavematrix_aligned = True
        
        # Wavematrixtrend状态描述
        if wavematrixtrend >= 2:
            wavematrix_status = "强势上涨"
        elif wavematrixtrend >= 1:
            wavematrix_status = "上涨"
        elif wavematrixtrend <= -2:
            wavematrix_status = "强势下跌"
        elif wavematrixtrend <= -1:
            wavematrix_status = "下跌"
        else:
            wavematrix_status = "中性"
        
        aligned_count = len(aligned_indicators)
        passed = aligned_count >= 3  # 4个指标至少3个一致
        
        direction_cn = "看涨" if direction == "long" else "看跌"
        details = f"{aligned_count}/4个指标{direction_cn}: {', '.join(aligned_indicators) if aligned_indicators else '无'}"
        
        logger.info(f"   动能一致性: {details} - {'✅ 通过' if passed else '❌ 不通过'}")
        
        return {
            'passed': passed,
            'aligned_count': aligned_count,
            'details': details,
            'wavematrix_status': wavematrix_status,
            'wavematrix_value': wavematrixtrend
        }
    
    def _check_tsi_threshold(self, direction: str, tsi: float) -> Dict:
        """
        TSI阈值检查
        
        规则：
        - 做多(buy)：TSI < 上限（避免超买区域，TSI < 40）
        - 做空(sell)：TSI > 下限（避免超卖区域，TSI > -38.5）
        
        返回:
            {
                'passed': bool,
                'threshold': float,
                'details': str
            }
        """
        if direction == "long":
            threshold = 40.0
            passed = tsi < threshold
            details = f"TSI={tsi:.2f} < {threshold} (避免超买)"
        else:  # short
            threshold = -38.5
            passed = tsi > threshold
            details = f"TSI={tsi:.2f} > {threshold} (避免超卖)"
        
        logger.info(f"   TSI阈值: {details} - {'✅ 通过' if passed else '❌ 不通过'}")
        
        return {
            'passed': passed,
            'threshold': threshold,
            'details': details
        }
    
    def _calculate_grade_with_rules(
        self,
        direction: str,
        normalized_score: float,
        momentum_check: Dict,
        tsi_check: Dict
    ) -> str:
        """
        根据归一化总分和新规则计算评级
        
        评级规则：
        - A+: 总分优秀 且 动能一致性通过 且 TSI阈值通过
        - A:  总分优秀
        - B:  总分良好
        - C:  总分较差
        
        买入信号:
        - A+/A: 总分≥0.6
        - B: 总分≥0.25
        - C: 总分<0.25
        
        卖出信号:
        - A+/A: 总分≤-0.6
        - B: 总分≤-0.25
        - C: 总分>-0.25
        """
        # 先计算基础评级
        base_rating = self._calculate_grade(direction, normalized_score)
        
        # 如果基础评级是A，且两项检查都通过，升级为A+
        if base_rating == "A" and momentum_check['passed'] and tsi_check['passed']:
            final_rating = "A+"
            logger.info(f"   ⭐ 升级为A+（动能一致性+TSI阈值检查均通过）")
        else:
            final_rating = base_rating
        
        return final_rating
    
    def _calculate_grade(
        self,
        direction: str,
        normalized_score: float
    ) -> str:
        """
        根据归一化总分计算基础ABC评级
        
        买入信号:
        - A级: 总分≥0.6
        - B级: 总分≥0.25
        - C级: 总分<0.25
        
        卖出信号:
        - A级: 总分≤-0.6
        - B级: 总分≤-0.25
        - C级: 总分>-0.25
        """
        if direction == "long":
            if normalized_score >= 0.6:
                return "A"
            elif normalized_score >= 0.25:
                return "B"
            else:
                return "C"
        elif direction == "short":
            if normalized_score <= -0.6:
                return "A"
            elif normalized_score <= -0.25:
                return "B"
            else:
                return "C"
        else:
            return "C"
    
    def _step2_scoring_system(
        self,
        direction: str,
        indicator_data: Dict,
        reference_price: float
    ) -> Tuple[float, Dict]:
        """
        步骤2：评分加权系统（归一化）
        
        总分 = (归一化主图分 * 50%) + (归一化Wave分 * 40%) + (归一化结构分 * 10%)
        
        返回归一化总分和详细评分信息
        """
        logger.info("📊 步骤2: 评分加权系统（归一化）")
        
        # 1. 主图趋势分 (50%)
        main_trend_raw = indicator_data.get('Final_maintrendScore', 0)
        main_trend_normalized = main_trend_raw / self.MAX_MAIN_TREND
        main_trend_weighted = main_trend_normalized * self.WEIGHT_MAIN_TREND
        
        # 2. Wave动能分 (40%) - 新的加权计算方案C
        # 提取5个Wave指标
        wavematrixtrend = indicator_data.get('Wavematrixtrend', 0)
        momentum_state = indicator_data.get('Momentum State', 0)  # 可能有空格
        if momentum_state == 0:
            momentum_state = indicator_data.get('MomentumState', 0)  # 也尝试无空格版本
        tsimastatus = indicator_data.get('TSIMASTATUS', 0)
        tsiha = indicator_data.get('TSIHA', 0)
        rsiha = indicator_data.get('RSIHA', 0)
        
        # 方案C加权公式：60%稳定指标 + 40%其他指标
        # Wavematrixtrend × 1.2 (24%) + Momentum_State × 1.2 (24%) + 
        # TSIMASTATUS × 1.2 (24%) + TSIHA × 0.7 (14%) + RSIHA × 0.7 (14%)
        wave_raw_calculated = (
            wavematrixtrend * 1.2 +      # 24% 权重
            momentum_state * 1.2 +       # 24% 权重
            tsimastatus * 1.2 +          # 24% 权重
            tsiha * 0.7 +                # 14% 权重
            rsiha * 0.7                  # 14% 权重
        )
        
        # 限制范围到 -5 到 +5（理论范围 -7.4到+7.4）
        wave_raw = max(-5.0, min(5.0, wave_raw_calculated))
        
        logger.info(f"   Wave指标原始值: Wavematrixtrend={wavematrixtrend}, MomentumState={momentum_state}, "
                   f"TSIMASTATUS={tsimastatus}, TSIHA={tsiha}, RSIHA={rsiha}")
        logger.info(f"   Wave加权计算: ({wavematrixtrend}×1.2) + ({momentum_state}×1.2) + "
                   f"({tsimastatus}×1.2) + ({tsiha}×0.7) + ({rsiha}×0.7) = {wave_raw_calculated:.2f} → 限制到{wave_raw:.2f}")
        
        wave_normalized = wave_raw / self.MAX_WAVE
        wave_weighted = wave_normalized * self.WEIGHT_WAVE
        
        # 3. 结构位置分 (10%)
        structural_raw = self._calculate_structural_score(
            direction, indicator_data, reference_price
        )
        structural_normalized = structural_raw / self.MAX_STRUCTURAL
        structural_weighted = structural_normalized * self.WEIGHT_STRUCTURAL
        
        # 总分
        total_score = main_trend_weighted + wave_weighted + structural_weighted
        
        score_details = {
            "main_trend_raw": main_trend_raw,
            "main_trend_normalized": round(main_trend_normalized, 4),
            "main_trend_weighted": round(main_trend_weighted, 4),
            "wave_raw": wave_raw,
            "wave_components": {
                "wavematrixtrend": wavematrixtrend,
                "momentum_state": momentum_state,
                "tsimastatus": tsimastatus,
                "tsiha": tsiha,
                "rsiha": rsiha,
                "calculated": round(wave_raw_calculated, 4),
                "limited": round(wave_raw, 4)
            },
            "wave_normalized": round(wave_normalized, 4),
            "wave_weighted": round(wave_weighted, 4),
            "structural_raw": structural_raw,
            "structural_normalized": round(structural_normalized, 4),
            "structural_weighted": round(structural_weighted, 4),
            "total_score": round(total_score, 4)
        }
        
        logger.info(f"   主图趋势分: {main_trend_raw}/6 → 归一化{main_trend_normalized:.4f} → 加权{main_trend_weighted:.4f}")
        logger.info(f"   Wave动能分: {wave_raw}/5 → 归一化{wave_normalized:.4f} → 加权{wave_weighted:.4f}")
        logger.info(f"   结构位置分: {structural_raw}/2 → 归一化{structural_normalized:.4f} → 加权{structural_weighted:.4f}")
        logger.info(f"   归一化总分: {total_score:.4f}")
        
        return total_score, score_details
    
    def _calculate_structural_score(
        self,
        direction: str,
        indicator_data: Dict,
        reference_price: float
    ) -> float:
        """
        计算结构位置分 (范围: -2 到 +2)
        
        对于买入信号:
        +2分: 价格 > Weekly_POC 且 价格 > Monthly_POC
        +1分: 价格 > Daily_POC 且 (价格 > Weekly_POC 或 价格 > Monthly_POC)
        0分: 价格在各个POC之间
        -1分: 价格 < Daily_POC
        -2分: 价格 < Weekly_POC 且 价格 < Monthly_POC
        
        对于卖出信号: 逻辑完全相反
        """
        daily_poc = indicator_data.get('Daily_POC')
        weekly_poc = indicator_data.get('Weekly_POC')
        monthly_poc = indicator_data.get('Monthly_POC')
        
        logger.info(f"   结构POC: Daily={daily_poc}, Weekly={weekly_poc}, Monthly={monthly_poc}")
        
        if direction == "long":
            # 买入信号结构评分
            if weekly_poc is not None and monthly_poc is not None:
                if reference_price > weekly_poc and reference_price > monthly_poc:
                    logger.info(f"   结构评分: +2 (价格>{weekly_poc} 且 >{monthly_poc})")
                    return 2.0
                elif reference_price < weekly_poc and reference_price < monthly_poc:
                    logger.info(f"   结构评分: -2 (价格<{weekly_poc} 且 <{monthly_poc})")
                    return -2.0
            
            if daily_poc is not None:
                if reference_price > daily_poc:
                    if (weekly_poc is not None and reference_price > weekly_poc) or \
                       (monthly_poc is not None and reference_price > monthly_poc):
                        logger.info(f"   结构评分: +1 (价格>{daily_poc} 且 >周/月POC)")
                        return 1.0
                else:
                    logger.info(f"   结构评分: -1 (价格<{daily_poc})")
                    return -1.0
            
            logger.info(f"   结构评分: 0 (中性)")
            return 0.0
            
        elif direction == "short":
            # 卖出信号结构评分（逻辑相反）
            if weekly_poc is not None and monthly_poc is not None:
                if reference_price < weekly_poc and reference_price < monthly_poc:
                    logger.info(f"   结构评分: +2 (价格<{weekly_poc} 且 <{monthly_poc})")
                    return 2.0
                elif reference_price > weekly_poc and reference_price > monthly_poc:
                    logger.info(f"   结构评分: -2 (价格>{weekly_poc} 且 >{monthly_poc})")
                    return -2.0
            
            if daily_poc is not None:
                if reference_price < daily_poc:
                    if (weekly_poc is not None and reference_price < weekly_poc) or \
                       (monthly_poc is not None and reference_price < monthly_poc):
                        logger.info(f"   结构评分: +1 (价格<{daily_poc} 且 <周/月POC)")
                        return 1.0
                else:
                    logger.info(f"   结构评分: -1 (价格>{daily_poc})")
                    return -1.0
            
            logger.info(f"   结构评分: 0 (中性)")
            return 0.0
        
        return 0.0
    


def test_intelligent_filter():
    """测试ABC评分系统"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    filter_instance = IntelligentFilter()
    
    print("\n" + "=" * 80)
    print("🧪 测试ABC评分系统（无硬性过滤）")
    print("=" * 80)
    
    # 测试案例1：A级买入信号
    print("\n📊 测试1：A级买入信号")
    print("-" * 80)
    
    test_data_1 = {
        'Final_HTFScore': 5,
        'Final_maintrendScore': 6,
        'Final_WAVEScore': 5,
        'Daily_POC': 170.0,
        'Weekly_POC': 165.0,
        'Monthly_POC': 160.0
    }
    
    result = filter_instance.calculate_rating(
        direction="long",
        indicator_data=test_data_1,
        reference_price=175.0
    )
    
    print(f"\n✅ 评级: {result['rating']}, 总分: {result['score']}")
    print(f"📋 HTFScore: {result['htf_score']}")
    print(f"📋 评分详情: {result['score_details']}")
    
    # 测试案例2：C级买入信号
    print("\n" + "=" * 80)
    print("📊 测试2：C级买入信号（低分）")
    print("-" * 80)
    
    test_data_2 = {
        'Final_HTFScore': 2,
        'Final_maintrendScore': 1,
        'Final_WAVEScore': 1,
        'Daily_POC': 160.0,
        'Weekly_POC': 155.0,
        'Monthly_POC': 150.0
    }
    
    result = filter_instance.calculate_rating(
        direction="long",
        indicator_data=test_data_2,
        reference_price=155.0
    )
    
    print(f"\n✅ 评级: {result['rating']}, 总分: {result['score']}")
    print(f"📋 HTFScore: {result['htf_score']}")
    
    # 测试案例3：B级买入信号
    print("\n" + "=" * 80)
    print("📊 测试3：B级买入信号")
    print("-" * 80)
    
    test_data_3 = {
        'Final_HTFScore': 3,
        'Final_maintrendScore': 2,
        'Final_WAVEScore': 3,
        'Daily_POC': 160.0,
        'Weekly_POC': 155.0,
        'Monthly_POC': 150.0
    }
    
    result = filter_instance.calculate_rating(
        direction="long",
        indicator_data=test_data_3,
        reference_price=165.0
    )
    
    print(f"\n✅ 评级: {result['rating']}, 总分: {result['score']}")
    print(f"📋 HTFScore: {result['htf_score']}")
    
    print("\n" + "=" * 80)
    print("✅ 测试完成！")
    print("=" * 80)


if __name__ == "__main__":
    test_intelligent_filter()
