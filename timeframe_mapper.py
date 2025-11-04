"""
时间框架映射模块
用于将交易信号的时间框架映射到更高级别的时间框架
"""

import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class TimeframeMapper:
    """时间框架映射器"""
    
    TIMEFRAME_HIERARCHY = {
        '1': '15',     # 1分钟 → 15分钟
        '3': '15',     # 3分钟 → 15分钟
        '5': '15',     # 5分钟 → 15分钟
        '15': '60',    # 15分钟 → 60分钟（1小时）
        '30': '120',   # 30分钟 → 120分钟（2小时）
        '60': '240',   # 60分钟 → 240分钟（4小时）
        '240': 'D',    # 4小时 → 日线
        'D': 'W',      # 日线 → 周线
        'W': 'M',      # 周线 → 月线
        'M': 'M',      # 月线 → 月线（最高级别）
    }
    
    TIMEFRAME_MINUTES = {
        '1': 1,
        '3': 3,
        '5': 5,
        '15': 15,
        '30': 30,
        '60': 60,
        '120': 120,
        '240': 240,
        'D': 1440,      # 1天 = 1440分钟
        'W': 10080,     # 1周 = 10080分钟
        'M': 43200,     # 1月约 = 43200分钟
    }
    
    def __init__(self):
        """初始化映射器"""
        pass
    
    def get_higher_timeframe(self, timeframe: str) -> str:
        """
        获取更高级别的时间框架
        
        Args:
            timeframe: 当前时间框架，如 '15', '60', 'D'
            
        Returns:
            更高级别的时间框架
        """
        # 标准化时间框架字符串
        tf = self._normalize_timeframe(timeframe)
        
        # 查找映射
        higher_tf = self.TIMEFRAME_HIERARCHY.get(tf)
        
        if higher_tf is None:
            logger.warning(f"未找到时间框架 {timeframe} 的映射，使用默认60分钟")
            return '60'
        
        logger.info(f"时间框架映射: {timeframe} → {higher_tf}")
        return higher_tf
    
    def get_timeframe_multiplier(self, source_tf: str, target_tf: str) -> int:
        """
        计算两个时间框架之间的倍数关系
        
        Args:
            source_tf: 源时间框架
            target_tf: 目标时间框架
            
        Returns:
            倍数（target / source）
        """
        source_minutes = self.TIMEFRAME_MINUTES.get(self._normalize_timeframe(source_tf), 15)
        target_minutes = self.TIMEFRAME_MINUTES.get(self._normalize_timeframe(target_tf), 60)
        
        return target_minutes // source_minutes
    
    def _normalize_timeframe(self, timeframe: str) -> str:
        """
        标准化时间框架字符串
        
        Args:
            timeframe: 原始时间框架字符串
            
        Returns:
            标准化的时间框架
        """
        # 移除可能的后缀（如 '15m' → '15'）
        tf = timeframe.upper().replace('MIN', '').replace('M', '').replace('H', '')
        
        # 处理特殊情况
        if tf in ['1D', 'D', 'DAY', 'DAILY']:
            return 'D'
        elif tf in ['1W', 'W', 'WEEK', 'WEEKLY']:
            return 'W'
        elif tf in ['1M', 'MONTH', 'MONTHLY']:
            return 'M'
        elif tf == '4H':
            return '240'
        elif tf == '1H':
            return '60'
        
        # 返回数字部分
        return ''.join(filter(str.isdigit, tf)) or '15'
    
    def get_adaptive_timeframe(self, base_timeframe: str, market_volatility: float = 1.0) -> str:
        """
        根据市场波动率自适应调整目标时间框架
        
        Args:
            base_timeframe: 基础时间框架
            market_volatility: 市场波动率系数（1.0为正常）
            
        Returns:
            调整后的时间框架
        """
        higher_tf = self.get_higher_timeframe(base_timeframe)
        
        # 如果市场高波动，可能需要看更高时间框架
        if market_volatility > 1.5:
            # 再跳一级
            higher_tf = self.get_higher_timeframe(higher_tf)
            logger.info(f"市场高波动 ({market_volatility:.2f})，使用更高时间框架: {higher_tf}")
        
        return higher_tf


def calculate_adaptive_timeframe(signal_timeframe: str, 
                                market_condition: Optional[Dict] = None) -> str:
    """
    计算自适应的更高时间框架（兼容函数）
    
    Args:
        signal_timeframe: 信号的时间框架
        market_condition: 市场条件字典（可选），包含volatility等
        
    Returns:
        推荐的更高时间框架
    """
    mapper = TimeframeMapper()
    
    if market_condition and 'volatility' in market_condition:
        return mapper.get_adaptive_timeframe(signal_timeframe, market_condition['volatility'])
    
    return mapper.get_higher_timeframe(signal_timeframe)


if __name__ == '__main__':
    # 测试
    logging.basicConfig(level=logging.INFO)
    
    mapper = TimeframeMapper()
    
    print("=== 时间框架映射测试 ===")
    test_cases = ['1', '5', '15', '60', '240', 'D', 'W', 'M']
    
    for tf in test_cases:
        higher = mapper.get_higher_timeframe(tf)
        multiplier = mapper.get_timeframe_multiplier(tf, higher)
        print(f"{tf:5s} → {higher:5s} (倍数: {multiplier}x)")
    
    print("\n=== 自适应时间框架测试 ===")
    print(f"15分钟 (正常波动): {calculate_adaptive_timeframe('15')}")
    print(f"15分钟 (高波动): {calculate_adaptive_timeframe('15', {'volatility': 2.0})}")
