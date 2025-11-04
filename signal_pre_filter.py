"""
信号预过滤模块
在HTF数据采集前，使用信号本身携带的指标值进行初步过滤
"""

import os
import logging
import re
import psycopg2
from typing import Dict, Optional, Tuple
from enum import Enum

logger = logging.getLogger(__name__)


class PreFilterDecision(Enum):
    """预过滤决策"""
    PASS = "pass"              # 通过预过滤，继续HTF采集
    REJECT = "reject"          # 预过滤拒绝
    SKIP = "skip"              # 跳过预过滤（缺少数据）


def get_db_connection():
    """获取数据库连接"""
    return psycopg2.connect(os.getenv('DATABASE_URL'))


def get_pre_filter_config() -> Dict:
    """
    从数据库获取预过滤配置
    
    Returns:
        配置字典，包含TSI阈值等参数
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT config_key, config_value, description
            FROM pre_filter_config
            WHERE is_active = true
        """)
        
        rows = cursor.fetchall()
        
        config = {}
        for row in rows:
            key, value, description = row
            try:
                # 尝试转换为数值
                config[key] = float(value)
            except ValueError:
                config[key] = value
        
        cursor.close()
        conn.close()
        
        # 如果没有配置，使用默认值
        if not config:
            logger.warning("⚠️ 未找到预过滤配置，使用默认值")
            config = {
                'tsi_long_max': 45.0,      # 做多TSI上限（避免超买）
                'tsi_short_min': -35.0,    # 做空TSI下限（避免超卖）
                'min_indicators_match': 2  # wave/tsima/rsiha至少匹配数量
            }
        
        return config
        
    except Exception as e:
        logger.error(f"❌ 获取预过滤配置失败: {e}")
        # 返回默认配置
        return {
            'tsi_long_max': 45.0,
            'tsi_short_min': -35.0,
            'min_indicators_match': 2
        }


def parse_indicator_string(indicator_str: str) -> Dict:
    """
    解析extras.indicator字符串
    
    示例输入: "wave: 1, tsima: 1, rsiha: 1, tsi: 23.5, hmalong: 1"
    
    Args:
        indicator_str: 指标字符串
        
    Returns:
        解析后的指标字典 {'wave': 1, 'tsima': 1, 'rsiha': 1, 'tsi': 23.5, 'hmalong': 1}
    """
    indicators = {}
    
    if not indicator_str or not isinstance(indicator_str, str):
        return indicators
    
    # 使用正则表达式提取键值对
    # 匹配模式: "key: value" 或 "key:value"
    pattern = r'(\w+)\s*:\s*([+-]?\d+\.?\d*)'
    matches = re.findall(pattern, indicator_str)
    
    for key, value in matches:
        try:
            # 尝试转换为浮点数
            indicators[key.lower()] = float(value)
        except ValueError:
            logger.warning(f"⚠️ 无法解析指标值: {key}={value}")
            continue
    
    return indicators


def check_direction_consistency(action: str, wave: Optional[float], 
                                tsima: Optional[float], rsiha: Optional[float],
                                min_match: int = 2) -> Tuple[bool, str]:
    """
    检查wave/tsima/rsiha方向一致性
    
    规则：至少有min_match个指标与action方向一致
    1 = bullish (看涨)
    -1 = bearish (看跌)
    
    Args:
        action: 信号方向 ('buy', 'sell', 'long', 'short')
        wave: wave指标值
        tsima: tsima指标值
        rsiha: rsiha指标值
        min_match: 最少需要匹配的指标数量
        
    Returns:
        (是否通过, 原因说明)
    """
    # 标准化action为bullish/bearish
    action_normalized = action.lower()
    is_bullish = action_normalized in ['buy', 'long', 'bullish']
    is_bearish = action_normalized in ['sell', 'short', 'bearish']
    
    if not (is_bullish or is_bearish):
        return False, f"无法识别action方向: {action}"
    
    expected_value = 1 if is_bullish else -1
    action_type = "做多" if is_bullish else "做空"
    
    # 收集可用的指标
    available_indicators = []
    matched_indicators = []
    
    for name, value in [('wave', wave), ('tsima', tsima), ('rsiha', rsiha)]:
        if value is not None:
            available_indicators.append(name)
            if value == expected_value:
                matched_indicators.append(name)
    
    # 如果没有任何可用指标，跳过检查
    if not available_indicators:
        return True, "无可用的方向指标，跳过方向检查"
    
    # 检查匹配数量
    match_count = len(matched_indicators)
    
    if match_count >= min_match:
        return True, f"{action_type}信号，{match_count}/{len(available_indicators)}个指标匹配 ({', '.join(matched_indicators)})"
    else:
        return False, f"{action_type}信号，仅{match_count}/{len(available_indicators)}个指标匹配 ({', '.join(matched_indicators)}), 需要至少{min_match}个"


def check_tsi_threshold(action: str, tsi: Optional[float], 
                       tsi_long_max: float, tsi_short_min: float) -> Tuple[bool, str]:
    """
    检查TSI阈值
    
    规则：
    - 做多（buy/long）: TSI < tsi_long_max (避免超买)
    - 做空（sell/short）: TSI > tsi_short_min (避免超卖)
    
    Args:
        action: 信号方向
        tsi: TSI值
        tsi_long_max: 做多TSI上限
        tsi_short_min: 做空TSI下限
        
    Returns:
        (是否通过, 原因说明)
    """
    if tsi is None:
        return True, "无TSI数据，跳过TSI检查"
    
    action_normalized = action.lower()
    is_bullish = action_normalized in ['buy', 'long', 'bullish']
    is_bearish = action_normalized in ['sell', 'short', 'bearish']
    
    if is_bullish:
        if tsi < tsi_long_max:
            return True, f"做多TSI={tsi:.2f} < {tsi_long_max} ✓ (未超买)"
        else:
            return False, f"做多TSI={tsi:.2f} >= {tsi_long_max} ✗ (超买区域)"
    
    elif is_bearish:
        if tsi > tsi_short_min:
            return True, f"做空TSI={tsi:.2f} > {tsi_short_min} ✓ (未超卖)"
        else:
            return False, f"做空TSI={tsi:.2f} <= {tsi_short_min} ✗ (超卖区域)"
    
    return False, f"无法识别action方向: {action}"


def pre_filter_signal(signal_data: Dict) -> Tuple[PreFilterDecision, str, Dict]:
    """
    信号预过滤主函数
    
    只检查是否是平仓信号（sentiment=="flat"），如果是则直接通过
    开仓信号则进入后续过滤流程
    
    Args:
        signal_data: 完整的信号数据
        
    Returns:
        (决策, 原因, 详细分析)
    """
    logger.info("=" * 60)
    logger.info("🔍 预过滤：检查是否为平仓信号")
    
    # 检查是否是平仓信号
    extras = signal_data.get('extras', {})
    sentiment = extras.get('sentiment', '').lower()
    action = (signal_data.get('action') or signal_data.get('direction', '')).lower()
    
    analysis = {
        'sentiment': sentiment,
        'action': action,
        'is_close_signal': False
    }
    
    # 平仓信号: sentiment="flat" 或 action包含"flat"/"close"
    is_close_signal = (
        sentiment == 'flat' or 
        'flat' in action or 
        'close' in action
    )
    
    if is_close_signal:
        analysis['is_close_signal'] = True
        logger.info("✅ 平仓信号，直接通过预过滤")
        logger.info("=" * 60)
        return PreFilterDecision.PASS, "平仓信号，跳过过滤直接转发", analysis
    
    # 开仓信号，进入后续过滤流程
    logger.info("📊 开仓信号，进入第二层过滤")
    logger.info("=" * 60)
    
    return PreFilterDecision.PASS, "开仓信号，继续过滤流程", analysis


def apply_htf_filter(
    htf_plots: Dict,
    direction: str,
    htf_timeframe: str
) -> Tuple[bool, str, bool]:
    """
    应用HTF (Higher Timeframe) 过滤
    
    使用智能过滤规则检查更高时间框架
    
    Args:
        htf_plots: HTF时间框架的指标数据
        direction: 交易方向 ("long" 或 "short")
        htf_timeframe: HTF时间框架
    
    Returns:
        (is_passed, reason, is_strong)
        - is_passed: 是否通过HTF过滤
        - reason: 过滤原因（包含匹配规则列表）
        - is_strong: 是否为强势（abs(WAVEScore) >= 4）
    """
    from signal_filter_rules import apply_filter_rules
    
    logger.info(f"🔍 HTF过滤检查 ({htf_timeframe})")
    
    try:
        # 获取关键指标
        wave_score = htf_plots.get('Final_WAVEScore', 0)
        logger.info(f"   WAVEScore: {wave_score}")
        
        # 应用智能过滤规则（规则本身已包含方向和pass_level）
        filter_result = apply_filter_rules(htf_plots, direction)
        
        if not filter_result['passed']:
            return False, filter_result['reason'], False
        
        # 判断是否强势（abs(WAVEScore) >= 4）
        is_strong = abs(wave_score) >= 4
        
        # 构建原因描述：列出匹配的规则及其pass_level
        matched_rules_info = filter_result.get('matched_rules_info', [])
        if matched_rules_info:
            rules_desc = ', '.join([f"{r['name']}({r['pass_level']})" for r in matched_rules_info])
            reason = f"匹配规则: {rules_desc}"
        else:
            reason = f"匹配规则: {', '.join(filter_result['matched_rules'])}"
        
        # 如果匹配了2个或更多规则，显示规则个数
        matched_count = len(matched_rules_info) if matched_rules_info else len(filter_result['matched_rules'])
        if matched_count >= 2:
            reason += f" 同时符合条件：{matched_count}个"
        
        return True, reason, is_strong
    
    except Exception as e:
        logger.error(f"❌ HTF过滤出错: {e}")
        return False, f"HTF过滤异常: {str(e)}", False


if __name__ == '__main__':
    # 测试代码
    logging.basicConfig(level=logging.INFO)
    
    # 测试信号1: 应该通过
    test_signal_1 = {
        'ticker': 'TSLA',
        'action': 'buy',
        'extras': {
            'indicator': 'wave: 1, tsima: 1, rsiha: 1, tsi: 23.5, hmalong: 1'
        }
    }
    
    decision, reason, analysis = pre_filter_signal(test_signal_1)
    print(f"\n测试1结果: {decision.value} - {reason}")
    
    # 测试信号2: 应该被拒绝（TSI超买）
    test_signal_2 = {
        'ticker': 'AAPL',
        'action': 'buy',
        'extras': {
            'indicator': 'wave: 1, tsima: 1, rsiha: 1, tsi: 55.0, hmalong: 1'
        }
    }
    
    decision, reason, analysis = pre_filter_signal(test_signal_2)
    print(f"\n测试2结果: {decision.value} - {reason}")
    
    # 测试信号3: 应该被拒绝（方向不一致）
    test_signal_3 = {
        'ticker': 'NVDA',
        'action': 'buy',
        'extras': {
            'indicator': 'wave: -1, tsima: -1, rsiha: 1, tsi: 20.0, hmalong: 1'
        }
    }
    
    decision, reason, analysis = pre_filter_signal(test_signal_3)
    print(f"\n测试3结果: {decision.value} - {reason}")
    
    # 测试信号4: 应该跳过（无indicator数据）
    test_signal_4 = {
        'ticker': 'GOOGL',
        'action': 'buy',
        'extras': {}
    }
    
    decision, reason, analysis = pre_filter_signal(test_signal_4)
    print(f"\n测试4结果: {decision.value} - {reason}")
