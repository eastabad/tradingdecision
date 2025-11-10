"""
趋势过滤模块
用于分析更高时间框架的趋势，判断信号是否与主趋势一致
"""

import logging
from typing import Dict, Optional, Tuple
from enum import Enum
import signal_filter_rules

logger = logging.getLogger(__name__)


class TrendDirection(Enum):
    """趋势方向"""
    BULLISH = "bullish"      # 看涨
    BEARISH = "bearish"      # 看跌
    NEUTRAL = "neutral"      # 中性
    UNKNOWN = "unknown"      # 未知


class FilterDecision(Enum):
    """过滤决策"""
    REJECT = "reject"            # 拒绝
    PASS = "pass"                # 通过
    STRONG_PASS = "strong_pass"  # 强力通过


class TrendFilter:
    """趋势过滤器"""
    
    # WaveMatrix趋势阈值
    WAVEMATRIX_BULLISH = 1.0    # >= 1.0 为看涨
    WAVEMATRIX_BEARISH = -1.0   # <= -1.0 为看跌
    
    # MainTrend状态映射
    MAINTREND_BULLISH_STATES = ['上涨趋势', 'uptrend', '1']
    MAINTREND_BEARISH_STATES = ['下跌趋势', 'downtrend', '-1']
    
    def __init__(self):
        """初始化过滤器"""
        self._last_matched_rule = None  # 存储最后匹配的规则名称
    
    def analyze_higher_timeframe(self, indicator_data: Dict) -> Dict:
        """
        分析更高时间框架的趋势数据
        
        Args:
            indicator_data: 指标数据字典，包含 WaveMatrix, MainTrend 等
            
        Returns:
            分析结果字典
        """
        result = {
            'wavematrix_trend': TrendDirection.UNKNOWN,
            'maintrend': TrendDirection.UNKNOWN,
            'overall_trend': TrendDirection.UNKNOWN,
            'trend_strength': 0.0,  # 0-1之间
            'confidence': 0.0,       # 0-1之间
            'indicators': {}
        }
        
        # 提取 WaveMatrix 趋势
        wavematrix_value = indicator_data.get('Wavematrixtrend')
        if wavematrix_value is not None:
            try:
                wm_val = float(wavematrix_value)
                result['indicators']['wavematrix'] = wm_val
                
                if wm_val >= self.WAVEMATRIX_BULLISH:
                    result['wavematrix_trend'] = TrendDirection.BULLISH
                    result['trend_strength'] += 0.5
                elif wm_val <= self.WAVEMATRIX_BEARISH:
                    result['wavematrix_trend'] = TrendDirection.BEARISH
                    result['trend_strength'] += 0.5
                else:
                    result['wavematrix_trend'] = TrendDirection.NEUTRAL
                    result['trend_strength'] += 0.2
            except (ValueError, TypeError):
                logger.warning(f"无法解析 WaveMatrix 值: {wavematrix_value}")
        
        # 提取 MainTrend 状态
        maintrend_state = indicator_data.get('MAlongtermtrend')
        if maintrend_state is not None:
            state_str = str(maintrend_state).lower()
            result['indicators']['maintrend'] = maintrend_state
            
            if any(s in state_str for s in self.MAINTREND_BULLISH_STATES):
                result['maintrend'] = TrendDirection.BULLISH
                result['trend_strength'] += 0.5
            elif any(s in state_str for s in self.MAINTREND_BEARISH_STATES):
                result['maintrend'] = TrendDirection.BEARISH
                result['trend_strength'] += 0.5
            else:
                result['maintrend'] = TrendDirection.NEUTRAL
                result['trend_strength'] += 0.2
        
        # 综合判断整体趋势
        if result['wavematrix_trend'] == result['maintrend'] and result['maintrend'] != TrendDirection.UNKNOWN:
            result['overall_trend'] = result['maintrend']
            result['confidence'] = 0.9  # 两个指标一致，高置信度
        elif result['wavematrix_trend'] != TrendDirection.UNKNOWN:
            result['overall_trend'] = result['wavematrix_trend']
            result['confidence'] = 0.6  # 只有一个指标，中等置信度
        elif result['maintrend'] != TrendDirection.UNKNOWN:
            result['overall_trend'] = result['maintrend']
            result['confidence'] = 0.6
        else:
            result['overall_trend'] = TrendDirection.NEUTRAL
            result['confidence'] = 0.3
        
        # 标准化趋势强度 (0-1)
        result['trend_strength'] = min(1.0, result['trend_strength'])
        
        logger.info(f"趋势分析: WaveMatrix={result['wavematrix_trend'].value}, "
                   f"MainTrend={result['maintrend'].value}, "
                   f"Overall={result['overall_trend'].value}, "
                   f"Strength={result['trend_strength']:.2f}, "
                   f"Confidence={result['confidence']:.2f}")
        
        return result
    
    def make_decision(self, 
                     signal_direction: str,
                     htf_analysis: Dict,
                     indicator_data: Dict = None,
                     min_confidence: float = 0.5) -> Tuple[FilterDecision, str]:
        """
        根据信号方向和高时间框架分析做出过滤决策
        使用数据库中配置的规则进行匹配
        
        Args:
            signal_direction: 信号方向 ('bullish', 'bearish', 'long', 'short', 'buy', 'sell')
            htf_analysis: 高时间框架趋势分析结果
            indicator_data: HTF指标数据（用于规则匹配）
            min_confidence: 最小置信度阈值（保留用于兼容性）
            
        Returns:
            (决策, 原因说明)
        """
        # 标准化信号方向为long/short
        direction_mapping = self._get_direction_mapping(signal_direction)
        
        if not direction_mapping:
            return FilterDecision.REJECT, f"无法识别信号方向: {signal_direction}"
        
        # 如果没有提供indicator_data，使用htf_analysis中的indicators
        if indicator_data is None:
            indicator_data = htf_analysis.get('indicators', {})
        
        # 从数据库获取对应方向的激活规则
        try:
            all_rules = signal_filter_rules.get_all_filter_rules(active_only=True)
            direction_rules = [r for r in all_rules if r.get('direction', 'long') == direction_mapping]
            
            if not direction_rules:
                logger.warning(f"⚠️ 没有配置 {direction_mapping} 方向的规则，拒绝信号")
                return FilterDecision.REJECT, f"没有配置 {direction_mapping} 方向的过滤规则"
            
            logger.info(f"📋 检查 {len(direction_rules)} 个 {direction_mapping} 方向的规则")
            
            # 检查每个规则（OR逻辑：任意一个规则匹配即放行）
            for rule in direction_rules:
                rule_name = rule.get('rule_name', '未命名')
                conditions = rule.get('conditions', [])
                pass_level = rule.get('pass_level', 'pass')
                
                # 检查规则的所有条件（AND逻辑）
                if signal_filter_rules.check_rule_conditions(conditions, indicator_data):
                    # 规则匹配！根据pass_level返回决策
                    decision = FilterDecision.STRONG_PASS if pass_level == 'strong_pass' else FilterDecision.PASS
                    reason = f"匹配规则「{rule_name}」(级别:{pass_level}, {len(conditions)}个条件)"
                    logger.info(f"✅ {reason}")
                    # 存储匹配的规则名称到实例变量
                    self._last_matched_rule = rule_name
                    return decision, reason
            
            # 没有任何规则匹配
            self._last_matched_rule = None
            return FilterDecision.REJECT, f"未匹配任何 {direction_mapping} 规则 (共{len(direction_rules)}个规则)"
            
        except Exception as e:
            logger.error(f"❌ 规则匹配失败: {e}")
            # 发生错误时，回退到旧逻辑
            self._last_matched_rule = None
            return self._fallback_decision(signal_direction, htf_analysis, min_confidence)
    
    def _get_direction_mapping(self, signal_direction: str) -> Optional[str]:
        """
        将信号方向映射为long/short
        
        Args:
            signal_direction: 原始信号方向
            
        Returns:
            'long' 或 'short' 或 None
        """
        dir_lower = str(signal_direction).lower().strip()
        
        bullish_keywords = ['bullish', 'long', 'buy', 'up', '看涨', '多', '买入']
        bearish_keywords = ['bearish', 'short', 'sell', 'down', '看跌', '空', '卖出']
        
        if any(kw in dir_lower for kw in bullish_keywords):
            return 'long'
        elif any(kw in dir_lower for kw in bearish_keywords):
            return 'short'
        
        return None
    
    def _fallback_decision(self, signal_direction: str, htf_analysis: Dict, 
                          min_confidence: float) -> Tuple[FilterDecision, str]:
        """
        回退到旧的硬编码决策逻辑（用于错误恢复）
        """
        signal_dir = self._normalize_direction(signal_direction)
        
        if signal_dir == TrendDirection.UNKNOWN:
            return FilterDecision.REJECT, f"无法识别信号方向: {signal_direction}"
        
        overall_trend = htf_analysis['overall_trend']
        confidence = htf_analysis['confidence']
        trend_strength = htf_analysis['trend_strength']
        
        if confidence < min_confidence:
            return FilterDecision.REJECT, f"置信度不足 ({confidence:.2f} < {min_confidence:.2f})"
        
        if signal_dir != overall_trend:
            return FilterDecision.REJECT, \
                   f"信号方向({signal_dir.value})与主趋势({overall_trend.value})不一致"
        
        if trend_strength >= 0.8 and confidence >= 0.8:
            return FilterDecision.STRONG_PASS, \
                   f"[回退]强力通过: 信号与强劲主趋势一致 (强度={trend_strength:.2f}, 置信度={confidence:.2f})"
        else:
            return FilterDecision.PASS, \
                   f"[回退]通过: 信号与主趋势一致 (强度={trend_strength:.2f}, 置信度={confidence:.2f})"
    
    def _normalize_direction(self, direction: str) -> TrendDirection:
        """
        标准化方向字符串
        
        Args:
            direction: 方向字符串
            
        Returns:
            标准化的趋势方向
        """
        dir_lower = str(direction).lower().strip()
        
        bullish_keywords = ['bullish', 'long', 'buy', 'up', '看涨', '多', '买入']
        bearish_keywords = ['bearish', 'short', 'sell', 'down', '看跌', '空', '卖出']
        
        if any(kw in dir_lower for kw in bullish_keywords):
            return TrendDirection.BULLISH
        elif any(kw in dir_lower for kw in bearish_keywords):
            return TrendDirection.BEARISH
        
        return TrendDirection.UNKNOWN


def filter_signal(signal_direction: str, indicator_data: Dict) -> Dict:
    """
    过滤信号的便捷函数
    
    Args:
        signal_direction: 信号方向
        indicator_data: 高时间框架指标数据
        
    Returns:
        过滤结果字典
    """
    filter = TrendFilter()
    
    # 分析趋势
    analysis = filter.analyze_higher_timeframe(indicator_data)
    
    # 做出决策（传递indicator_data用于规则匹配）
    decision, reason = filter.make_decision(signal_direction, analysis, indicator_data)
    
    # 获取最后匹配的规则名称（从实例变量）
    matched_rule = getattr(filter, '_last_matched_rule', None)
    
    return {
        'decision': decision.value,
        'reason': reason,
        'matched_rule': matched_rule,  # 匹配的规则名称
        'analysis': analysis,
        'timestamp': None  # 调用者需要填充时间戳
    }


if __name__ == '__main__':
    # 测试
    logging.basicConfig(level=logging.INFO)
    
    print("=== 趋势过滤测试 ===\n")
    
    # 测试用例1：看涨信号 + 看涨趋势
    print("测试1: 看涨信号 + 看涨趋势")
    test_data_1 = {
        'Wavematrixtrend': 1.5,
        'MAlongtermtrend': 'uptrend'
    }
    result_1 = filter_signal('bullish', test_data_1)
    print(f"决策: {result_1['decision']}")
    print(f"原因: {result_1['reason']}\n")
    
    # 测试用例2：看涨信号 + 看跌趋势（应拒绝）
    print("测试2: 看涨信号 + 看跌趋势")
    test_data_2 = {
        'Wavematrixtrend': -1.5,
        'MAlongtermtrend': 'downtrend'
    }
    result_2 = filter_signal('long', test_data_2)
    print(f"决策: {result_2['decision']}")
    print(f"原因: {result_2['reason']}\n")
    
    # 测试用例3：看跌信号 + 看跌趋势
    print("测试3: 看跌信号 + 看跌趋势")
    result_3 = filter_signal('bearish', test_data_2)
    print(f"决策: {result_3['decision']}")
    print(f"原因: {result_3['reason']}\n")
