"""
信号处理器
负责异步处理接收到的交易信号
"""

import os
import logging
import asyncio
import subprocess
import json
import re
import random
import threading
import time
from datetime import datetime
from typing import Dict, Optional, List
import psycopg2
from psycopg2.extras import Json
import httpx

from timeframe_mapper import TimeframeMapper, calculate_adaptive_timeframe
from trend_filter import TrendFilter, filter_signal
from discord_dm_notifier import send_filter_result_to_discord
from signal_pre_filter import pre_filter_signal, PreFilterDecision
from intelligent_filter import IntelligentFilter
import requests

logger = logging.getLogger(__name__)

# 配置：是否启用并发数据采集（从环境变量读取，默认启用）
ENABLE_PARALLEL_COLLECTION = os.getenv('ENABLE_PARALLEL_COLLECTION', 'true').lower() == 'true'

# 配置：是否使用微服务模式（从环境变量读取，默认启用）
USE_MICROSERVICE = os.getenv('USE_MICROSERVICE', 'true').lower() == 'true'
MICROSERVICE_URL = os.getenv('TRADINGVIEW_SERVICE_URL', 'http://localhost:3001')


# 全局URL池状态（线程安全，跨所有SignalProcessor实例共享）
class ChartURLPool:
    """
    线程安全的图表URL池
    使用单例模式确保所有SignalProcessor实例共享同一个URL轮询状态
    """
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._initialized = True
        self.chart_urls: List[str] = []
        self._url_index = 0
        self._url_usage: Dict[str, int] = {}
        self._rotation_lock = threading.Lock()  # 保护轮询状态
        
        # 加载URL池
        self._load_urls()
        logger.info(f"🌐 全局URL池初始化: {len(self.chart_urls)}个URL, 线程安全轮询")
    
    def _load_urls(self):
        """加载图表URL池"""
        try:
            from chart_url_manager import get_chart_urls
            self.chart_urls = get_chart_urls()
            self._url_usage = {url: 0 for url in self.chart_urls}
            logger.info(f"📊 加载图表URL池: {len(self.chart_urls)}个URL")
        except Exception as e:
            logger.warning(f"⚠️ 加载图表URL池失败: {e}")
            self.chart_urls = []
    
    def get_next_url(self) -> Optional[str]:
        """
        线程安全地获取下一个URL（Round-Robin）
        
        Returns:
            Optional[str]: 图表URL，如果没有URL池则返回None
        """
        if not self.chart_urls:
            return None
        
        with self._rotation_lock:
            # 轮询选择
            url = self.chart_urls[self._url_index % len(self.chart_urls)]
            self._url_index += 1
            
            # 更新使用统计
            self._url_usage[url] = self._url_usage.get(url, 0) + 1
            
            index_display = (self._url_index - 1) % len(self.chart_urls)
            logger.info(f"🔄 [线程安全] 选择URL [{index_display}]: {url[:60]}... (使用次数: {self._url_usage[url]})")
            
            return url
    
    def get_usage_stats(self) -> Dict[str, int]:
        """获取URL使用统计"""
        with self._rotation_lock:
            return self._url_usage.copy()
    
    def log_usage_stats(self):
        """记录URL使用统计"""
        if not self.chart_urls:
            logger.info("ℹ️ 未配置URL池")
            return
        
        with self._rotation_lock:
            logger.info("=" * 60)
            logger.info("📊 全局URL池使用统计（线程安全）")
            logger.info("=" * 60)
            logger.info(f"总URL数: {len(self.chart_urls)}")
            logger.info(f"总调用次数: {sum(self._url_usage.values())}")
            logger.info("")
            
            # 按使用次数排序
            sorted_usage = sorted(self._url_usage.items(), key=lambda x: x[1], reverse=True)
            
            for i, (url, count) in enumerate(sorted_usage, 1):
                from signal_processor import SignalProcessor  # 避免循环导入
                chart_id = SignalProcessor._extract_chart_id_static(url)
                logger.info(f"{i}. Chart ID: {chart_id or 'unknown':12s} | 使用次数: {count:3d} | URL: {url[:50]}...")
            
            logger.info("=" * 60)


# 全局单例实例
_url_pool = ChartURLPool()


class SignalProcessor:
    """信号处理器"""
    
    def __init__(self):
        """初始化处理器"""
        self.database_url = os.getenv('DATABASE_URL')
        self.timeframe_mapper = TimeframeMapper()
        self.trend_filter = TrendFilter()
        self.intelligent_filter = IntelligentFilter()
        self.target_api_url = os.getenv('TARGET_API_URL', '')
        
        logger.info(f"✅ 信号处理器初始化（使用全局URL池单例）")
    
    @staticmethod
    def _extract_chart_id_static(url: str) -> Optional[str]:
        """
        从TradingView URL中提取Chart ID（静态方法）
        
        例如:
        - https://www.tradingview.com/chart/H9T0AnUL/ → H9T0AnUL
        - https://www.tradingview.com/chart/DyooFBfn/?symbol=NASDAQ:AAPL → DyooFBfn
        
        Args:
            url: TradingView图表URL
            
        Returns:
            Optional[str]: Chart ID，失败返回None
        """
        try:
            match = re.search(r'/chart/([A-Za-z0-9_-]+)', url)
            if match:
                return match.group(1)
        except Exception as e:
            logger.error(f"❌ 提取Chart ID失败: {e}")
        return None
    
    def _get_db_connection(self):
        """获取数据库连接"""
        return psycopg2.connect(self.database_url)
    
    def _get_exchange_from_pool(self, ticker: str) -> Optional[str]:
        """
        从股票池数据库查询正确的交易所
        
        Args:
            ticker: 股票代码（如UNH、AAPL）
            
        Returns:
            交易所代码（如NYSE、NASDAQ），未找到返回None
        """
        try:
            conn = self._get_db_connection()
            cursor = conn.cursor()
            
            # 从stock_pool表查询交易所
            cursor.execute(
                "SELECT exchange FROM stock_pool WHERE stock_code = %s AND is_active = true",
                (ticker.upper(),)
            )
            
            result = cursor.fetchone()
            cursor.close()
            conn.close()
            
            if result:
                exchange = result[0]
                logger.info(f"📊 从股票池查询到 {ticker} 的交易所: {exchange}")
                return exchange
            else:
                logger.warning(f"⚠️ 股票 {ticker} 不在股票池中")
                return None
                
        except Exception as e:
            logger.error(f"❌ 查询股票池失败: {e}")
            return None
    
    def _get_filter_mode(self) -> str:
        """
        获取当前过滤模式配置
        
        Returns:
            str: 'htf' (高级别过滤) 或 'current' (当前级别智能过滤)
        """
        conn = self._get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT config_value
                FROM filter_mode_config
                WHERE config_key = 'filter_mode'
            """)
            
            result = cursor.fetchone()
            return result[0] if result else 'htf'
        except Exception as e:
            logger.warning(f"⚠️ 无法读取过滤模式配置: {e}，使用默认值'htf'")
            return 'htf'
        finally:
            cursor.close()
            conn.close()
    
    def _validate_htf_direction(self, signal_direction: str, htf_indicator_data: Dict) -> Dict:
        """
        HTF方向验证（统一过滤流程的第二阶段）
        
        使用数据库规则表进行HTF过滤
        
        Args:
            signal_direction: 信号方向 ("long" 或 "short")
            htf_indicator_data: HTF指标数据
            
        Returns:
            {
                'decision': 'pass' | 'strongpass' | 'reject',
                'reason': str,
                'matched_rule': str | None
            }
        """
        logger.info("=" * 60)
        logger.info("🔍 HTF方向验证（阶段2 - 使用规则表）")
        logger.info("=" * 60)
        
        # 映射信号方向到规则方向 (buy→long, sell→short)
        direction_mapping = {
            'buy': 'long',
            'sell': 'short',
            'long': 'long',
            'short': 'short'
        }
        
        filter_direction = direction_mapping.get(signal_direction.lower(), signal_direction.lower())
        logger.info(f"📊 信号方向: {signal_direction} → 规则方向: {filter_direction}")
        
        # 从数据库获取规则
        conn = self._get_db_connection()
        cursor = conn.cursor()
        
        try:
            # 获取与信号方向匹配的所有活跃规则
            cursor.execute("""
                SELECT name, conditions, result, description
                FROM filter_rules
                WHERE direction = %s AND is_active = true
                ORDER BY 
                    CASE result
                        WHEN 'strongpass' THEN 1
                        WHEN 'pass' THEN 2
                        ELSE 3
                    END
            """, (filter_direction,))
            
            rules = cursor.fetchall()
            logger.info(f"📋 找到 {len(rules)} 条{filter_direction}规则")
            
            if not rules:
                logger.warning(f"⚠️ 未找到{signal_direction}方向的规则")
                return {
                    'decision': 'reject',
                    'reason': f'未配置{signal_direction}方向的HTF规则',
                    'matched_rule': None
                }
            
            # 按优先级（strongpass > pass）检查每条规则
            for name, conditions_json, result_level, description in rules:
                # conditions_json可能已经是list类型（psycopg2自动解析JSON）
                if isinstance(conditions_json, str):
                    import json
                    conditions = json.loads(conditions_json)
                else:
                    conditions = conditions_json
                
                logger.info(f"   检查规则: {name} ({result_level}) - {len(conditions)}个条件")
                
                # 检查所有条件是否满足
                all_conditions_met = True
                failed_conditions = []
                
                for condition in conditions:
                    field = condition['field']
                    operator = condition['operator']
                    value = float(condition['value'])
                    
                    # 获取HTF数据中的字段值
                    actual_value = htf_indicator_data.get(field)
                    
                    if actual_value is None:
                        all_conditions_met = False
                        failed_conditions.append(f"{field}=None")
                        continue
                    
                    # 执行比较
                    condition_met = self._evaluate_condition(actual_value, operator, value)
                    
                    if not condition_met:
                        all_conditions_met = False
                        failed_conditions.append(f"{field}={actual_value}{operator}{value}")
                
                if all_conditions_met:
                    # 找到匹配的规则
                    decision = result_level
                    reason = f"匹配规则'{name}' ({description or ''})"
                    logger.info(f"   ✅ 规则匹配成功: {name} → {decision}")
                    logger.info("=" * 60)
                    
                    return {
                        'decision': decision,
                        'reason': reason,
                        'matched_rule': name
                    }
                else:
                    logger.debug(f"   ❌ 规则不匹配: {', '.join(failed_conditions)}")
            
            # 没有匹配任何规则
            logger.warning(f"❌ 未匹配任何{signal_direction}规则")
            logger.info("=" * 60)
            
            return {
                'decision': 'reject',
                'reason': f'HTF数据未匹配任何{signal_direction}规则',
                'matched_rule': None
            }
            
        except Exception as e:
            logger.error(f"❌ HTF规则验证失败: {e}", exc_info=True)
            return {
                'decision': 'reject',
                'reason': f'HTF规则验证出错: {str(e)}',
                'matched_rule': None
            }
        finally:
            cursor.close()
            conn.close()
    
    def _evaluate_condition(self, actual_value: float, operator: str, expected_value: float) -> bool:
        """
        评估单个条件
        
        Args:
            actual_value: 实际值
            operator: 比较运算符 ('>', '<', '>=', '<=', '==', '!=')
            expected_value: 期望值
            
        Returns:
            条件是否满足
        """
        try:
            if operator == '>':
                return actual_value > expected_value
            elif operator == '<':
                return actual_value < expected_value
            elif operator == '>=':
                return actual_value >= expected_value
            elif operator == '<=':
                return actual_value <= expected_value
            elif operator == '==':
                return actual_value == expected_value
            elif operator == '!=':
                return actual_value != expected_value
            else:
                logger.warning(f"⚠️ 未知运算符: {operator}")
                return False
        except Exception as e:
            logger.error(f"❌ 条件评估失败: {e}")
            return False
    
    async def _forward_signal_to_api(self, signal_data: Dict, signal_type: str = 'filtered', filter_result: Optional[Dict] = None) -> bool:
        """
        转发信号到目标API
        
        Args:
            signal_data: 信号数据
            signal_type: 信号类型 ('filtered'=过滤后的信号, 'flat'=平仓信号)
            filter_result: 过滤结果（包含评级、评分等信息）
            
        Returns:
            转发是否成功
        """
        if not self.target_api_url:
            logger.warning("⚠️ 未配置TARGET_API_URL，跳过API转发")
            return False
        
        try:
            logger.info(f"🚀 转发信号到API: {self.target_api_url}")
            logger.info(f"📦 信号类型: {signal_type}")
            logger.info(f"📊 信号内容: {signal_data.get('ticker')} {signal_data.get('action', signal_data.get('direction'))}")
            
            # 准备转发数据（深拷贝避免修改原始数据）
            import copy
            forward_data = copy.deepcopy(signal_data)
            
            # 去掉ticker中的交易所前缀（NASDAQ:TSLA -> TSLA）
            if 'ticker' in forward_data and ':' in forward_data['ticker']:
                exchange, symbol = forward_data['ticker'].split(':', 1)
                forward_data['ticker'] = symbol
                logger.info(f"📝 去掉交易所前缀: {exchange}:{symbol} -> {symbol}")
            
            # 如果是过滤后的信号，添加过滤结果并替换indicator
            if signal_type == 'filtered' and filter_result:
                # 提取评级和评分信息
                analysis = filter_result.get('analysis', {})
                rating = analysis.get('rating', 'N/A')
                final_rating = analysis.get('final_rating', rating)  # 多行字符串
                scores = analysis.get('scores', {})
                decision = filter_result.get('decision', 'unknown')
                reason = filter_result.get('reason', '')
                htf_mismatch = analysis.get('htf_mismatch', False)
                
                # 构建indicator字段值
                indicator_value = final_rating
                if htf_mismatch:
                    # HTF不一致时，新增一行显示"HTF⚠️方向不一致"
                    lines = final_rating.split('\n')
                    if len(lines) >= 3 and lines[-1].startswith('HTF:'):
                        lines.append('HTF⚠️方向不一致')  # 新增一行警告
                        indicator_value = '\n'.join(lines)
                        # 同时更新analysis中的final_rating，这样Discord通知也能看到警告标记
                        analysis['final_rating'] = indicator_value
                        logger.info(f"⚠️ HTF方向不一致，新增警告行：HTF⚠️方向不一致")
                
                # 替换extras.indicator为"ABC+决策"格式（含HTF不一致标记）
                if 'extras' in forward_data and isinstance(forward_data['extras'], dict):
                    forward_data['extras']['indicator'] = indicator_value
                    logger.info(f"📝 替换indicator字段:\n{indicator_value}")
                
                # 添加完整的过滤结果（使用可能已更新的analysis['final_rating']）
                forward_data['filter_result'] = {
                    'decision': decision,
                    'rating': rating,
                    'final_rating': analysis.get('final_rating', final_rating),  # 使用更新后的值
                    'reason': reason,
                    'scores': scores,
                    'htf_mismatch': htf_mismatch
                }
                
                logger.info(f"✅ 添加过滤结果: 最终评级={final_rating}, 决策={decision}, HTF不一致={htf_mismatch}")
            
            # 添加系统字段
            forward_data['signal_type'] = signal_type
            forward_data['forwarded_at'] = datetime.utcnow().isoformat()
            
            # 发送POST请求
            response = requests.post(
                self.target_api_url,
                json=forward_data,
                timeout=10,
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                logger.info(f"✅ 信号转发成功: {response.status_code}")
                logger.info(f"📥 API响应: {response.text[:200]}")
                return True
            else:
                logger.error(f"❌ 信号转发失败: HTTP {response.status_code}")
                logger.error(f"错误响应: {response.text[:200]}")
                return False
                
        except requests.exceptions.Timeout:
            logger.error("❌ API转发超时（10秒）")
            return False
        except Exception as e:
            logger.error(f"❌ API转发失败: {e}", exc_info=True)
            return False
    
    async def process_signal_sequential(self, signal_id: int, signal_data: Dict):
        """
        处理单个信号（顺序采集版本）
        
        工作流程（两层过滤）:
        0. 检查平仓信号（sentiment: flat）→ 直接转发
        1. 信号预过滤（使用信号自带的指标值）
        2. 如果预过滤通过，采集当前级别数据
        3. 计算ABC评级
        4. 采集HTF数据
        5. 执行HTF方向验证
        6. 如果通过，转发到目标API
        7. 保存结果并发送Discord通知
        
        数据采集方式：顺序执行（阶段1 → 阶段2，总耗时约40-45秒）
        
        Args:
            signal_id: 信号ID
            signal_data: 信号数据
        """
        logger.info(f"🔄 开始处理信号 {signal_id}: {signal_data.get('ticker')} {signal_data.get('timeframe')}")
        logger.info("=" * 80)
        
        try:
            # Step 0: 检查是否为平仓信号（sentiment: flat）
            sentiment = signal_data.get('sentiment', '').lower()
            if sentiment == 'flat':
                logger.info("📢 检测到平仓信号 (sentiment: flat)")
                logger.info("⚡ 平仓信号直接转发，绕过所有过滤")
                
                # 直接转发到目标API
                forward_success = await self._forward_signal_to_api(signal_data, signal_type='flat')
                
                # 保存结果
                decision = 'forwarded_flat'
                reason = '平仓信号，直接转发（绕过所有过滤）'
                self._save_filter_result(signal_id, decision, reason, {
                    'signal_type': 'flat',
                    'forwarded': forward_success
                })
                
                # 发送Discord通知
                await self._send_discord_notification(signal_id, signal_data, {
                    'decision': decision,
                    'reason': reason,
                    'analysis': {'signal_type': 'flat', 'forwarded': forward_success}
                })
                
                self._update_signal_status(signal_id, 'completed')
                logger.info(f"✅ 平仓信号处理完成: {decision}")
                logger.info("=" * 80)
                return
            
            # Step 1: 更新状态
            self._update_signal_status(signal_id, 'processing')
            
            # Step 2: 信号预过滤
            logger.info("🔍 第一层过滤：信号预过滤（使用信号自带指标）")
            pre_filter_decision, pre_filter_reason, pre_filter_analysis = pre_filter_signal(signal_data)
            
            if pre_filter_decision == PreFilterDecision.REJECT:
                # 预过滤拒绝，保存结果并返回
                logger.info(f"❌ 预过滤拒绝: {pre_filter_reason}")
                
                decision = 'reject_prefilter'
                self._save_filter_result(signal_id, decision, pre_filter_reason, pre_filter_analysis)
                
                await self._send_discord_notification(signal_id, signal_data, {
                    'decision': decision,
                    'reason': pre_filter_reason,
                    'analysis': pre_filter_analysis
                })
                
                self._update_signal_status(signal_id, 'completed')
                logger.info("=" * 80)
                return
            
            elif pre_filter_decision == PreFilterDecision.SKIP:
                logger.info(f"⏭️  跳过预过滤: {pre_filter_reason}")
            else:
                logger.info(f"✅ 预过滤通过: {pre_filter_reason}")
                
                # 如果是平仓信号，直接转发，不进入第二层过滤
                if pre_filter_analysis.get('is_close_signal'):
                    logger.info("📤 平仓信号，直接转发到目标API")
                    
                    forward_success = await self._forward_signal_to_api(signal_data, signal_type='close')
                    
                    decision = 'forwarded_flat'
                    reason = "平仓信号，直接转发"
                    
                    self._save_filter_result(signal_id, decision, reason, {
                        'is_close_signal': True,
                        'forwarded': forward_success
                    })
                    
                    await self._send_discord_notification(signal_id, signal_data, {
                        'decision': decision,
                        'reason': reason,
                        'analysis': {'is_close_signal': True}
                    })
                    
                    self._update_signal_status(signal_id, 'completed')
                    logger.info("=" * 80)
                    return
            
            # Step 3: 统一两阶段过滤流程开始
            logger.info("🎯 开始统一两阶段过滤流程")
            logger.info("=" * 80)
            
            source_timeframe = signal_data.get('timeframe', '15')
            ticker = signal_data.get('ticker')
            webhook_exchange = signal_data.get('exchange', '')
            signal_direction = signal_data.get('direction') or signal_data.get('action', 'unknown')
            
            # 构造完整的symbol（优先使用股票池中的交易所）
            # 🔒 关键修复：始终优先使用stock_pool，即使ticker包含交易所前缀
            
            # 提取纯ticker（去除交易所前缀）
            if ':' in ticker:
                _, pure_ticker = ticker.split(':', 1)
            else:
                pure_ticker = ticker
            
            # 从股票池查询正确的交易所（优先级最高）
            pool_exchange = self._get_exchange_from_pool(pure_ticker)
            
            if pool_exchange:
                # 使用股票池中的交易所（最可靠）
                full_symbol = f"{pool_exchange}:{pure_ticker}"
                logger.info(f"✅ 使用股票池交易所: {full_symbol}")
            elif webhook_exchange:
                # fallback：使用webhook提供的交易所
                full_symbol = f"{webhook_exchange}:{pure_ticker}"
                logger.warning(f"⚠️ 使用webhook交易所: {full_symbol}")
            elif ':' in ticker:
                # fallback：使用ticker自带的交易所前缀
                full_symbol = ticker
                logger.warning(f"⚠️ 使用ticker自带交易所: {full_symbol}")
            else:
                # 最后fallback：默认NASDAQ
                full_symbol = f"NASDAQ:{pure_ticker}"
                logger.warning(f"⚠️ 使用默认交易所: {full_symbol}")
            
            # ========== 阶段1：当前级别ABC评分 ==========
            logger.info("📊 阶段1：当前级别ABC评分")
            logger.info(f"📥 采集 {full_symbol} 的 {source_timeframe} 分钟数据（当前级别）...")
            
            # 采集当前级别数据（最多3次URL重试）
            current_tf_data = await self._collect_htf_data(full_symbol, source_timeframe)
            
            if not current_tf_data:
                # 3次URL重试都失败，只发Discord通知，不转发到API
                decision = 'data_collection_failed'
                reason = f'数据采集失败（3次URL重试后）：无法采集 {full_symbol} 的 {source_timeframe} 分钟数据'
                logger.error(f"❌ {reason}")
                
                self._save_filter_result(signal_id, decision, reason, {
                    'failed_stage': 'current_tf_collection',
                    'symbol': full_symbol,
                    'timeframe': source_timeframe,
                    'retry_attempts': 3
                })
                
                # 发送Discord通知（不转发到API）
                await self._send_discord_notification(signal_id, signal_data, {
                    'decision': decision,
                    'reason': reason,
                    'analysis': {
                        'failed_stage': 'current_tf_collection',
                        'retry_attempts': 3
                    }
                })
                
                self._update_signal_status(signal_id, 'completed')
                logger.info(f"⚠️ 信号 {signal_id} 处理完成（数据采集失败，仅通知）")
                logger.info("=" * 80)
                return
            
            logger.info(f"✅ 采集到 {len(current_tf_data)} 个指标数据")
            
            # 映射信号方向到标准方向 (buy→long, sell→short)
            direction_mapping = {
                'buy': 'long',
                'sell': 'short',
                'long': 'long',
                'short': 'short'
            }
            mapped_direction = direction_mapping.get(signal_direction.lower(), signal_direction.lower())
            
            # 使用智能过滤器计算ABC评级
            intelligent_filter = IntelligentFilter()
            reference_price = signal_data.get('price', current_tf_data.get('referencePrice', 0))
            
            rating_result = intelligent_filter.calculate_rating(
                direction=mapped_direction,  # 使用映射后的方向
                indicator_data=current_tf_data,
                reference_price=reference_price
            )
            
            abc_rating = rating_result['rating']
            abc_score = rating_result['score']
            wm_value = rating_result['wm_value']  # TSI值
            score_details = rating_result['score_details']
            
            logger.info(f"🎯 当前级别评级: {abc_rating}, 总分: {abc_score}, WMvalue: {wm_value}")
            
            # ========== 阶段2：HTF方向验证 ==========
            logger.info("📊 阶段2：HTF方向验证")
            
            higher_timeframe = self.timeframe_mapper.get_higher_timeframe(source_timeframe)
            logger.info(f"📊 时间框架映射: {source_timeframe} → {higher_timeframe}")
            
            logger.info(f"📥 采集 {full_symbol} 的 {higher_timeframe} 分钟数据（HTF）...")
            
            # 采集HTF数据（最多3次URL重试）
            htf_data = await self._collect_htf_data(full_symbol, higher_timeframe)
            
            if not htf_data:
                # 3次URL重试都失败，只发Discord通知，不转发到API
                decision = 'data_collection_failed'
                reason = f'数据采集失败（3次URL重试后）：无法采集 {full_symbol} 的 {higher_timeframe} 分钟HTF数据'
                logger.error(f"❌ {reason}")
                
                # 保存当前级别的数据快照（至少第一阶段成功了）
                self._save_htf_snapshot(signal_id, {
                    'current_tf': current_tf_data,
                    'htf': None
                })
                self._update_htf_timeframe(signal_id, higher_timeframe)
                
                self._save_filter_result(signal_id, decision, reason, {
                    'failed_stage': 'htf_collection',
                    'symbol': full_symbol,
                    'timeframe': higher_timeframe,
                    'retry_attempts': 3,
                    'current_tf_rating': abc_rating,
                    'current_tf_score': abc_score
                })
                
                # 发送Discord通知（不转发到API）
                await self._send_discord_notification(signal_id, signal_data, {
                    'decision': decision,
                    'reason': reason,
                    'analysis': {
                        'failed_stage': 'htf_collection',
                        'retry_attempts': 3,
                        'current_tf_rating': abc_rating,
                        'current_tf_score': abc_score
                    }
                })
                
                self._update_signal_status(signal_id, 'completed')
                logger.info(f"⚠️ 信号 {signal_id} 处理完成（HTF数据采集失败，仅通知）")
                logger.info("=" * 80)
                return
            
            logger.info(f"✅ 采集到 {len(htf_data)} 个HTF指标数据")
            
            # HTF方向验证
            htf_validation = self._validate_htf_direction(signal_direction, htf_data)
            htf_decision = htf_validation['decision']  # 'pass', 'strongpass', 'reject'
            htf_reason = htf_validation['reason']
            matched_rule = htf_validation.get('matched_rule')
            
            # 提取HTF的TSI值
            htf_wm_value = htf_data.get('TSI', 0)
            if htf_wm_value:
                htf_wm_value = round(htf_wm_value, 2)
            
            logger.info(f"🎯 HTF方向决策: {htf_decision}, HTF WMvalue: {htf_wm_value}")
            
            # 提取动能一致性状态
            momentum_check = score_details.get('momentum_check', {})
            wavematrix_status = momentum_check.get('wavematrix_status', '未知')
            aligned_count = momentum_check.get('aligned_count', 0)
            
            # ========== 组合最终结果 ==========
            # 新格式：分三行显示
            # Signal: A+, WMvalue: 22.68
            # 动能一致性: 强势上涨 (4/4)
            # HTF: strongpass, WMvalue: 34.52
            final_rating = f"Signal: {abc_rating}, WMvalue: {wm_value}\n动能一致性: {wavematrix_status} ({aligned_count}/4)\nHTF: {htf_decision}, WMvalue: {htf_wm_value}"
            logger.info(f"🏆 最终评级:\n{final_rating}")
            
            # 保存数据快照
            self._save_htf_snapshot(signal_id, {
                'current_tf': current_tf_data,
                'htf': htf_data
            })
            self._update_htf_timeframe(signal_id, higher_timeframe)
            
            # 构建过滤结果
            filter_result = {
                'decision': htf_decision,  # pass, strongpass, reject
                'reason': f"阶段1: {abc_rating}级 (总分{abc_score}, WMvalue: {wm_value}) | 阶段2: {htf_reason}",
                'analysis': {
                    'rating': abc_rating,
                    'final_rating': final_rating,
                    'abc_score': abc_score,
                    'wm_value': wm_value,
                    'htf_wm_value': htf_wm_value,
                    'scores': score_details,
                    'htf_decision': htf_decision,
                    'htf_reason': htf_reason,
                    'matched_rule': matched_rule,
                    'current_tf': source_timeframe,
                    'htf_tf': higher_timeframe
                }
            }
            
            decision = filter_result['decision']
            reason = filter_result['reason']
            
            logger.info(f"🎯 高级过滤决策: {decision} - {reason}")
            
            # Step 6: 转发决策逻辑
            should_forward = False
            htf_mismatch = False
            
            if decision in ['pass', 'strongpass']:
                # HTF通过，正常转发
                should_forward = True
                logger.info("✅ 信号通过所有过滤，准备转发到目标API")
            elif abc_rating in ['A', 'A+'] and decision == 'reject':
                # A/A+级信号，即使HTF reject也转发，但标记HTF不一致
                should_forward = True
                htf_mismatch = True
                logger.info(f"⚠️ A/A+级信号HTF方向不一致，但仍转发到目标API")
                logger.info(f"📊 当前级别评级: {abc_rating}, HTF决策: {decision}")
                
                # 更新决策和原因，标记HTF不一致
                filter_result['decision'] = 'pass_with_htf_mismatch'
                filter_result['reason'] = f"阶段1: {abc_rating}级 (总分{abc_score}, WMvalue: {wm_value}) | 阶段2: ⚠️ HTF方向不一致"
                filter_result['analysis']['htf_mismatch'] = True
            else:
                logger.info(f"❌ 高级过滤拒绝，不转发")
            
            # 执行转发
            if should_forward:
                forward_success = await self._forward_signal_to_api(signal_data, signal_type='filtered', filter_result=filter_result)
                filter_result['analysis']['forwarded'] = forward_success
            
            # Step 7: 保存结果
            self._save_filter_result(signal_id, decision, reason, filter_result['analysis'])
            
            # Step 8: 发送Discord通知
            await self._send_discord_notification(signal_id, signal_data, filter_result)
            
            # 更新最终状态
            self._update_signal_status(signal_id, 'completed')
            
            logger.info(f"✅ 信号 {signal_id} 处理完成: {decision}")
            logger.info("=" * 80)
            
        except Exception as e:
            logger.error(f"❌ 处理信号 {signal_id} 失败: {e}", exc_info=True)
            self._update_signal_status(signal_id, 'failed', str(e))
            raise
    
    async def process_signal_parallel(self, signal_id: int, signal_data: Dict):
        """
        处理单个信号（并发采集版本）
        
        工作流程（两层过滤，并发数据采集）:
        0. 检查平仓信号（sentiment: flat）→ 直接转发
        1. 信号预过滤（使用信号自带的指标值）
        2. 并发采集当前级别和HTF数据（同时进行，节约时间）
        3. 计算ABC评级
        4. 执行HTF方向验证
        5. 如果通过，转发到目标API
        6. 保存结果并发送Discord通知
        
        数据采集方式：并发执行（两个时间框架同时采集，总耗时约20-25秒，性能提升50%）
        
        Args:
            signal_id: 信号ID
            signal_data: 信号数据
        """
        logger.info(f"🔄 开始处理信号 {signal_id}: {signal_data.get('ticker')} {signal_data.get('timeframe')}")
        logger.info("🚀 使用并发数据采集模式")
        logger.info("=" * 80)
        
        try:
            # Step 0: 检查是否为平仓信号（sentiment: flat）
            sentiment = signal_data.get('sentiment', '').lower()
            if sentiment == 'flat':
                logger.info("📢 检测到平仓信号 (sentiment: flat)")
                logger.info("⚡ 平仓信号直接转发，绕过所有过滤")
                
                # 直接转发到目标API
                forward_success = await self._forward_signal_to_api(signal_data, signal_type='flat')
                
                # 保存结果
                decision = 'forwarded_flat'
                reason = '平仓信号，直接转发（绕过所有过滤）'
                self._save_filter_result(signal_id, decision, reason, {
                    'signal_type': 'flat',
                    'forwarded': forward_success
                })
                
                # 发送Discord通知
                await self._send_discord_notification(signal_id, signal_data, {
                    'decision': decision,
                    'reason': reason,
                    'analysis': {'signal_type': 'flat', 'forwarded': forward_success}
                })
                
                self._update_signal_status(signal_id, 'completed')
                logger.info(f"✅ 平仓信号处理完成: {decision}")
                logger.info("=" * 80)
                return
            
            # Step 1: 更新状态
            self._update_signal_status(signal_id, 'processing')
            
            # Step 2: 信号预过滤
            logger.info("🔍 第一层过滤：信号预过滤（使用信号自带指标）")
            pre_filter_decision, pre_filter_reason, pre_filter_analysis = pre_filter_signal(signal_data)
            
            if pre_filter_decision == PreFilterDecision.REJECT:
                # 预过滤拒绝，保存结果并返回
                logger.info(f"❌ 预过滤拒绝: {pre_filter_reason}")
                
                decision = 'reject_prefilter'
                self._save_filter_result(signal_id, decision, pre_filter_reason, pre_filter_analysis)
                
                await self._send_discord_notification(signal_id, signal_data, {
                    'decision': decision,
                    'reason': pre_filter_reason,
                    'analysis': pre_filter_analysis
                })
                
                self._update_signal_status(signal_id, 'completed')
                logger.info("=" * 80)
                return
            
            elif pre_filter_decision == PreFilterDecision.SKIP:
                logger.info(f"⏭️  跳过预过滤: {pre_filter_reason}")
            else:
                logger.info(f"✅ 预过滤通过: {pre_filter_reason}")
                
                # 如果是平仓信号，直接转发，不进入第二层过滤
                if pre_filter_analysis.get('is_close_signal'):
                    logger.info("📤 平仓信号，直接转发到目标API")
                    
                    forward_success = await self._forward_signal_to_api(signal_data, signal_type='close')
                    
                    decision = 'forwarded_flat'
                    reason = "平仓信号，直接转发"
                    
                    self._save_filter_result(signal_id, decision, reason, {
                        'is_close_signal': True,
                        'forwarded': forward_success
                    })
                    
                    await self._send_discord_notification(signal_id, signal_data, {
                        'decision': decision,
                        'reason': reason,
                        'analysis': {'is_close_signal': True}
                    })
                    
                    self._update_signal_status(signal_id, 'completed')
                    logger.info("=" * 80)
                    return
            
            # Step 3: 准备并发采集两个时间框架数据
            source_timeframe = signal_data.get('timeframe', '15')
            ticker = signal_data.get('ticker')
            webhook_exchange = signal_data.get('exchange', '')
            signal_direction = signal_data.get('direction') or signal_data.get('action', 'unknown')
            
            # 构造完整的symbol（优先使用股票池中的交易所）
            # 🔒 关键修复：始终优先使用stock_pool，即使ticker包含交易所前缀
            
            # 提取纯ticker（去除交易所前缀）
            if ':' in ticker:
                _, pure_ticker = ticker.split(':', 1)
            else:
                pure_ticker = ticker
            
            # 从股票池查询正确的交易所（优先级最高）
            pool_exchange = self._get_exchange_from_pool(pure_ticker)
            
            if pool_exchange:
                # 使用股票池中的交易所（最可靠）
                full_symbol = f"{pool_exchange}:{pure_ticker}"
                logger.info(f"✅ 使用股票池交易所: {full_symbol}")
            elif webhook_exchange:
                # fallback：使用webhook提供的交易所
                full_symbol = f"{webhook_exchange}:{pure_ticker}"
                logger.warning(f"⚠️ 使用webhook交易所: {full_symbol}")
            elif ':' in ticker:
                # fallback：使用ticker自带的交易所前缀
                full_symbol = ticker
                logger.warning(f"⚠️ 使用ticker自带交易所: {full_symbol}")
            else:
                # 最后fallback：默认NASDAQ
                full_symbol = f"NASDAQ:{pure_ticker}"
                logger.warning(f"⚠️ 使用默认交易所: {full_symbol}")
            
            # 获取HTF时间框架
            higher_timeframe = self.timeframe_mapper.get_higher_timeframe(source_timeframe)
            
            # ========== 错开采集两个时间框架数据（避免TradingView限流）==========
            logger.info("🚀 开始错开采集两个时间框架数据（间隔1.5秒）")
            logger.info(f"📊 当前级别: {source_timeframe} 分钟 | HTF: {higher_timeframe} 分钟")
            logger.info("⏱️ 预计耗时: 6-8秒（错开模式，避免触发TradingView限流）")
            
            start_time = time.time()
            
            # 🔄 步骤1: 先采集当前时间框架数据
            logger.info(f"📊 [1/2] 采集当前级别数据 ({source_timeframe}分钟)")
            current_tf_data_result = await self._collect_htf_data(full_symbol, source_timeframe)
            
            # ⏸️ 间隔1.5秒，避免触发TradingView "max sessions rate" 限流
            logger.info("⏸️ 等待1.5秒后采集HTF数据（避免TradingView限流）")
            await asyncio.sleep(1.5)
            
            # 🔄 步骤2: 再采集HTF数据
            logger.info(f"📊 [2/2] 采集HTF数据 ({higher_timeframe}分钟)")
            htf_data_result = await self._collect_htf_data(full_symbol, higher_timeframe)
            
            # 构造results数组（兼容原有代码结构）
            results = [current_tf_data_result, htf_data_result]
            
            elapsed = round(time.time() - start_time, 2)
            logger.info(f"⏱️ 错开采集总耗时: {elapsed}秒（避免TradingView限流）")
            
            # 提取结果
            current_tf_data = results[0]
            htf_data = results[1]
            
            # 检查是否为异常
            current_is_exception = isinstance(current_tf_data, Exception)
            htf_is_exception = isinstance(htf_data, Exception)
            
            # 检查是否成功（非None且非异常）- 修复：空字典{}也应视为有效数据
            current_success = (current_tf_data is not None) and not current_is_exception
            htf_success = (htf_data is not None) and not htf_is_exception
            
            # 记录详细结果
            logger.info(f"📊 采集结果汇总:")
            logger.info(f"   当前级别({source_timeframe}分钟): {'✅成功' if current_success else '❌失败'}")
            if current_is_exception:
                logger.error(f"   当前级别异常: {current_tf_data}")
            logger.info(f"   HTF({higher_timeframe}分钟): {'✅成功' if htf_success else '❌失败'}")
            if htf_is_exception:
                logger.error(f"   HTF异常: {htf_data}")
            
            # ========== 场景1：两个都失败 ❌❌ ==========
            if not current_success and not htf_success:
                decision = 'data_collection_failed'
                reason = f'两个时间框架数据采集都失败：当前级别({source_timeframe}分钟)和HTF({higher_timeframe}分钟)'
                
                logger.error(f"❌ {reason}")
                
                self._save_filter_result(signal_id, decision, reason, {
                    'failed_stage': 'both_parallel',
                    'current_tf_failed': True,
                    'htf_failed': True,
                    'symbol': full_symbol,
                    'retry_attempts': 6,
                    'collection_time': elapsed
                })
                
                # ✅ 无论成功或失败，都发送Discord通知（原始设计）
                await self._send_discord_notification(signal_id, signal_data, {
                    'decision': decision,
                    'reason': reason,
                    'analysis': {
                        'failed_stage': 'both_parallel',
                        'retry_attempts': 6,
                        'collection_time': elapsed
                    }
                })
                
                self._update_signal_status(signal_id, 'completed')
                logger.info("=" * 80)
                return
            
            # ========== 场景2：当前级别失败，HTF成功 ❌✅ ==========
            if not current_success and htf_success:
                decision = 'data_collection_failed'
                reason = f'当前级别({source_timeframe}分钟)数据采集失败（HTF成功但无法计算ABC评级）'
                
                logger.warning(f"⚠️ {reason}")
                logger.warning(f"⚠️ HTF数据已采集但无法利用")
                
                self._save_filter_result(signal_id, decision, reason, {
                    'failed_stage': 'current_tf_parallel',
                    'current_tf_failed': True,
                    'htf_success': True,
                    'htf_data_wasted': True,
                    'symbol': full_symbol,
                    'collection_time': elapsed
                })
                
                # ✅ 无论成功或失败，都发送Discord通知（原始设计）
                await self._send_discord_notification(signal_id, signal_data, {
                    'decision': decision,
                    'reason': reason,
                    'analysis': {
                        'failed_stage': 'current_tf_parallel',
                        'htf_data_wasted': True,
                        'collection_time': elapsed
                    }
                })
                
                self._update_signal_status(signal_id, 'completed')
                logger.info("=" * 80)
                return
            
            # ========== 场景3：当前级别成功，HTF失败 ✅❌ ==========
            if current_success and not htf_success:
                logger.info(f"✅ 当前级别数据采集成功，开始计算ABC评级")
                logger.warning(f"⚠️ HTF数据采集失败")
                
                # 计算ABC评级（仍然有参考价值）
                direction_mapping = {'buy': 'long', 'sell': 'short', 'long': 'long', 'short': 'short'}
                mapped_direction = direction_mapping.get(signal_direction.lower(), signal_direction.lower())
                
                intelligent_filter = IntelligentFilter()
                reference_price = signal_data.get('price', current_tf_data.get('referencePrice', 0))
                
                rating_result = intelligent_filter.calculate_rating(
                    direction=mapped_direction,
                    indicator_data=current_tf_data,
                    reference_price=reference_price
                )
                
                abc_rating = rating_result['rating']
                abc_score = rating_result['score']
                wm_value = rating_result['wm_value']
                
                logger.info(f"🎯 当前级别评级: {abc_rating}, 总分: {abc_score}, WMvalue: {wm_value}")
                
                decision = 'data_collection_failed'
                reason = f'HTF({higher_timeframe}分钟)数据采集失败（当前级别: {abc_rating}级，总分{abc_score}）'
                
                # 保存当前级别数据快照
                self._save_htf_snapshot(signal_id, {
                    'current_tf': current_tf_data,
                    'htf': None
                })
                
                self._save_filter_result(signal_id, decision, reason, {
                    'failed_stage': 'htf_parallel',
                    'current_tf_rating': abc_rating,
                    'current_tf_score': abc_score,
                    'current_tf_wm_value': wm_value,
                    'htf_failed': True,
                    'symbol': full_symbol,
                    'collection_time': elapsed
                })
                
                await self._send_discord_notification(signal_id, signal_data, {
                    'decision': decision,
                    'reason': reason,
                    'analysis': {
                        'failed_stage': 'htf_parallel',
                        'current_tf_rating': abc_rating,
                        'current_tf_score': abc_score,
                        'collection_time': elapsed
                    }
                })
                
                self._update_signal_status(signal_id, 'completed')
                logger.info("=" * 80)
                return
            
            # ========== 场景4：两个都成功 ✅✅ ==========
            logger.info("✅ 两个时间框架数据采集都成功")
            logger.info(f"✅ 当前级别: {len(current_tf_data)} 个指标")
            logger.info(f"✅ HTF: {len(htf_data)} 个指标")
            
            # 映射信号方向
            direction_mapping = {'buy': 'long', 'sell': 'short', 'long': 'long', 'short': 'short'}
            mapped_direction = direction_mapping.get(signal_direction.lower(), signal_direction.lower())
            
            # 计算ABC评级
            intelligent_filter = IntelligentFilter()
            reference_price = signal_data.get('price', current_tf_data.get('referencePrice', 0))
            
            rating_result = intelligent_filter.calculate_rating(
                direction=mapped_direction,
                indicator_data=current_tf_data,
                reference_price=reference_price
            )
            
            abc_rating = rating_result['rating']
            abc_score = rating_result['score']
            wm_value = rating_result['wm_value']
            score_details = rating_result['score_details']
            
            logger.info(f"🎯 当前级别评级: {abc_rating}, 总分: {abc_score}, WMvalue: {wm_value}")
            
            # HTF方向验证
            htf_validation = self._validate_htf_direction(signal_direction, htf_data)
            htf_decision = htf_validation['decision']
            htf_reason = htf_validation['reason']
            matched_rule = htf_validation.get('matched_rule')
            
            htf_wm_value = htf_data.get('TSI', 0)
            if htf_wm_value:
                htf_wm_value = round(htf_wm_value, 2)
            
            logger.info(f"🎯 HTF方向决策: {htf_decision}, HTF WMvalue: {htf_wm_value}")
            
            # 组合最终结果
            momentum_check = score_details.get('momentum_check', {})
            wavematrix_status = momentum_check.get('wavematrix_status', '未知')
            aligned_count = momentum_check.get('aligned_count', 0)
            
            final_rating = f"Signal: {abc_rating}, WMvalue: {wm_value}\n动能一致性: {wavematrix_status} ({aligned_count}/4)\nHTF: {htf_decision}, WMvalue: {htf_wm_value}"
            logger.info(f"🏆 最终评级:\n{final_rating}")
            
            # 保存数据快照
            self._save_htf_snapshot(signal_id, {
                'current_tf': current_tf_data,
                'htf': htf_data
            })
            self._update_htf_timeframe(signal_id, higher_timeframe)
            
            # 构建过滤结果
            filter_result = {
                'decision': htf_decision,
                'reason': f"阶段1: {abc_rating}级 (总分{abc_score}, WMvalue: {wm_value}) | 阶段2: {htf_reason}",
                'analysis': {
                    'rating': abc_rating,
                    'final_rating': final_rating,
                    'abc_score': abc_score,
                    'wm_value': wm_value,
                    'htf_wm_value': htf_wm_value,
                    'scores': score_details,
                    'htf_decision': htf_decision,
                    'htf_reason': htf_reason,
                    'matched_rule': matched_rule,
                    'current_tf': source_timeframe,
                    'htf_tf': higher_timeframe,
                    'parallel_collection': True,
                    'collection_time': elapsed
                }
            }
            
            decision = filter_result['decision']
            reason = filter_result['reason']
            
            logger.info(f"🎯 最终决策: {decision} - {reason}")
            logger.info(f"⚡ 性能提升: 并发采集耗时 {elapsed}秒（对比顺序采集约40-45秒）")
            
            # 转发决策逻辑
            should_forward = False
            htf_mismatch = False
            
            if decision in ['pass', 'strongpass']:
                # HTF通过，正常转发
                should_forward = True
                logger.info("✅ 信号通过所有过滤，准备转发到目标API")
            elif abc_rating in ['A', 'A+'] and decision == 'reject':
                # A/A+级信号，即使HTF reject也转发，但标记HTF不一致
                should_forward = True
                htf_mismatch = True
                logger.info(f"⚠️ A/A+级信号HTF方向不一致，但仍转发到目标API")
                logger.info(f"📊 当前级别评级: {abc_rating}, HTF决策: {decision}")
                
                # 更新决策和原因，标记HTF不一致
                filter_result['decision'] = 'pass_with_htf_mismatch'
                filter_result['reason'] = f"阶段1: {abc_rating}级 (总分{abc_score}, WMvalue: {wm_value}) | 阶段2: ⚠️ HTF方向不一致"
                filter_result['analysis']['htf_mismatch'] = True
            else:
                logger.info(f"❌ 过滤拒绝，不转发")
            
            # 执行转发
            if should_forward:
                forward_success = await self._forward_signal_to_api(
                    signal_data,
                    signal_type='filtered',
                    filter_result=filter_result
                )
                filter_result['analysis']['forwarded'] = forward_success
            
            # 保存结果
            self._save_filter_result(signal_id, decision, reason, filter_result['analysis'])
            
            # 发送Discord通知
            await self._send_discord_notification(signal_id, signal_data, filter_result)
            
            # 更新最终状态
            self._update_signal_status(signal_id, 'completed')
            
            logger.info(f"✅ 信号 {signal_id} 处理完成: {decision}")
            logger.info("=" * 80)
            
        except Exception as e:
            logger.error(f"❌ 处理信号 {signal_id} 失败: {e}", exc_info=True)
            self._update_signal_status(signal_id, 'failed', str(e))
            raise
    
    async def process_signal(self, signal_id: int, signal_data: Dict):
        """
        处理单个信号（路由器方法）
        
        根据环境变量 ENABLE_PARALLEL_COLLECTION 决定使用哪种采集模式：
        - True (默认): 使用并发采集模式 (process_signal_parallel) - 性能更优，耗时约20-25秒
        - False: 使用顺序采集模式 (process_signal_sequential) - 逻辑更清晰，耗时约40-45秒
        
        Args:
            signal_id: 信号ID
            signal_data: 信号数据
        """
        if ENABLE_PARALLEL_COLLECTION:
            logger.info("🚀 使用并发数据采集模式（ENABLE_PARALLEL_COLLECTION=true）")
            return await self.process_signal_parallel(signal_id, signal_data)
        else:
            logger.info("🔄 使用顺序数据采集模式（ENABLE_PARALLEL_COLLECTION=false）")
            return await self.process_signal_sequential(signal_id, signal_data)
    
    async def _collect_via_microservice(self, symbol: str, timeframe: str, chart_id: str = None, max_retries: int = 3) -> Optional[Dict]:
        """
        通过微服务采集TradingView数据（带指数退避重试）
        
        Args:
            symbol: 股票代码
            timeframe: 时间框架
            chart_id: Chart ID（可选）
            max_retries: 最大重试次数
            
        Returns:
            采集的数据，失败返回None
        """
        logger.info(f"🌐 使用微服务模式采集数据: {symbol} {timeframe}")
        
        for attempt in range(max_retries):
            try:
                logger.info(f"🔄 第{attempt+1}次尝试（共{max_retries}次）")
                
                # 调用微服务
                async with httpx.AsyncClient(timeout=95.0) as client:
                    resp = await client.post(
                        f'{MICROSERVICE_URL}/scrape',
                        json={
                            'symbol': symbol,
                            'timeframe': timeframe,
                            'chartId': chart_id,
                            'duration': 20  # 20秒采集时间（优化后的生产配置）
                        }
                    )
                    
                    if resp.status_code == 200:
                        result = resp.json()
                        if result.get('success') and result.get('data'):
                            data = result['data']
                            
                            # 🔄 微服务已经返回扁平化的数据，直接提取指标
                            # 过滤掉元数据字段（symbol, timeframe, chartId, error）
                            metadata_fields = {'symbol', 'timeframe', 'chartId', 'error'}
                            indicators = {k: v for k, v in data.items() if k not in metadata_fields and v is not None}
                            
                            if indicators and len(indicators) > 0:
                                logger.info(f"✅ 微服务采集成功: {len(indicators)} 个指标")
                                logger.info(f"📊 关键指标: TSI={indicators.get('TSI', 0):.2f}, Wavematrixtrend={indicators.get('Wavematrixtrend', 0)}")
                                return indicators  # 返回扁平字典
                            else:
                                logger.warning(f"⚠️ 微服务返回空数据（无有效指标）")
                        else:
                            logger.error(f"❌ 微服务返回错误: {result.get('error')}")
                    else:
                        logger.error(f"❌ 微服务HTTP错误: {resp.status_code}")
                        
            except httpx.TimeoutException:
                logger.error(f"❌ 微服务请求超时（95秒）")
            except Exception as e:
                logger.error(f"❌ 微服务请求异常: {e}")
            
            # 指数退避（带抖动）
            if attempt < max_retries - 1:
                base_wait = 2 ** attempt  # 2秒, 4秒, 8秒
                jitter = random.uniform(-base_wait * 0.25, base_wait * 0.25)
                wait_time = max(0.5, base_wait + jitter)
                logger.info(f"⏱️ 等待 {wait_time:.1f} 秒后重试...")
                await asyncio.sleep(wait_time)
        
        logger.error(f"❌ 微服务采集失败（已重试{max_retries}次）")
        return None
    
    async def _collect_htf_data(self, symbol: str, timeframe: str, tried_chart_ids: Optional[List[str]] = None) -> Optional[Dict]:
        """
        实时采集更高时间框架的指标数据
        每次收到信号都会重新采集最新数据，不使用数据库旧数据
        
        支持两种模式：
        1. 微服务模式（USE_MICROSERVICE=true，默认）：调用持久化Node.js服务，无冷启动
        2. Subprocess模式（USE_MICROSERVICE=false）：传统subprocess调用
        
        失败时自动切换URL重试机制：
        - 最多尝试3个不同的URL
        - 任何失败（超时、执行失败、数据解析失败）都会尝试下一个URL
        - 保证买卖信号过滤的可靠性
        
        Args:
            symbol: 股票代码（如 NASDAQ:AAPL 或 ALAB）
            timeframe: 时间框架（如 "15m", "1h", "D"等）
            tried_chart_ids: 已尝试过的chart_id列表（内部参数）
            
        Returns:
            指标数据字典，如果失败返回None
        """
        import time
        
        # === 模式选择：微服务 vs Subprocess ===
        if USE_MICROSERVICE:
            logger.info(f"📡 尝试使用微服务模式采集数据")
            
            # 确保symbol格式正确
            if ':' not in symbol:
                full_symbol = f"NASDAQ:{symbol}"
            else:
                full_symbol = symbol
            
            # 标准化时间框架格式
            mapper = TimeframeMapper()
            normalized_tf = mapper._normalize_timeframe(timeframe)
            
            # 从URL池获取Chart ID
            chart_url = _url_pool.get_next_url()
            chart_id = self._extract_chart_id_static(chart_url) if chart_url else None
            
            # 调用微服务（内置指数退避重试）
            result = await self._collect_via_microservice(full_symbol, normalized_tf, chart_id)
            
            # **Critical: 微服务失败时fallback到subprocess模式**
            if result is None:
                logger.warning(f"⚠️ 微服务采集失败，降级到Subprocess模式")
                logger.info(f"🔧 使用Subprocess模式采集数据（fallback）")
                # 继续执行下面的subprocess逻辑
            else:
                logger.info(f"✅ 微服务采集成功，返回数据")
                return result
        
        # === Subprocess模式（传统方式，保留作为备份） ===
        logger.info(f"🔧 使用Subprocess模式采集数据（传统方式）")
        
        # 初始化已尝试列表
        if tried_chart_ids is None:
            tried_chart_ids = []
        
        max_url_attempts = 5  # 最多尝试5个不同的URL（与chart_urls.json中的URL数量一致）
        timeout_seconds = 90  # 进程执行超时（增加到90秒以解决冷启动问题）
        
        # 检查是否已达到最大URL尝试次数
        if len(tried_chart_ids) >= max_url_attempts:
            logger.error(f"❌ 已尝试 {len(tried_chart_ids)} 个URL，全部失败")
            logger.error(f"❌ 已尝试的Chart IDs: {', '.join(tried_chart_ids)}")
            logger.error(f"❌ 可能原因：1) TradingView会话过期 2) 所有图表未配置指标 3) 网络问题")
            return None
        
        try:
            # 确保symbol格式正确（需要带交易所前缀）
            if ':' not in symbol:
                # 如果没有交易所前缀，默认添加NASDAQ
                full_symbol = f"NASDAQ:{symbol}"
                logger.info(f"📝 添加默认交易所前缀: {symbol} → {full_symbol}")
            else:
                full_symbol = symbol
            
            # 标准化时间框架格式（"15m" → "15", "1h" → "60"）
            mapper = TimeframeMapper()
            normalized_tf = mapper._normalize_timeframe(timeframe)
            logger.info(f"🔄 时间框架标准化: {timeframe} → {normalized_tf}")
            
            # 显示URL尝试信息
            attempt_info = f" [URL尝试 {len(tried_chart_ids) + 1}/{max_url_attempts}]" if tried_chart_ids else ""
            logger.info(f"🚀 开始实时采集 {full_symbol} 的 {timeframe} 分钟数据...{attempt_info}")
            
            # 从全局URL池轮询选择图表URL（线程安全）
            chart_url = _url_pool.get_next_url()
            if chart_url:
                chart_id = self._extract_chart_id_static(chart_url)
                if chart_id:
                    logger.info(f"📌 使用全局URL池: Chart ID = {chart_id}")
                else:
                    logger.warning(f"⚠️ 无法提取Chart ID，使用默认方式（chartId=null）")
                    chart_id = 'null'
            else:
                logger.info(f"ℹ️ 未配置URL池，使用默认方式（chartId=null）")
                chart_id = 'null'
            
            # 构造命令
            # tradingview_scraper.js参数：args[0]=sessionid, args[1]=symbol, args[2]=timeframe, ...
            # 当环境变量存在时，sessionid从env读取，但args索引不变，所以需要占位符
            cmd = [
                'node',
                'tradingview_scraper.js',
                'dummy',          # args[0] - sessionid占位符（env会覆盖）
                full_symbol,      # args[1] - symbol
                normalized_tf,    # args[2] - timeframe (标准化后的数字格式)
                chart_id,         # args[3] - chartId（从URL池轮询）
                '20',             # args[4] - duration (实时信号：20秒数据收集)
                '@TDindicator ABAD'  # args[5] - indicatorFilter
            ]
            
            logger.info(f"💻 执行命令: node tradingview_scraper.js ... {full_symbol} {timeframe} {chart_id} 20 @TDindicator_ABAD")
            logger.info(f"⏱️ 超时设置: {timeout_seconds}秒")
            
            start_time = time.time()
            
            # ========== 使用异步subprocess避免阻塞event loop ==========
            try:
                process = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                    cwd=os.getcwd()
                )
                
                # 等待进程完成（带超时）
                stdout_bytes, stderr_bytes = await asyncio.wait_for(
                    process.communicate(),
                    timeout=timeout_seconds
                )
                
                # 转换bytes为string
                stdout_str = stdout_bytes.decode('utf-8')
                stderr_str = stderr_bytes.decode('utf-8')
                returncode = process.returncode
                
            except asyncio.TimeoutError:
                logger.error(f"❌ 采集脚本超时（{timeout_seconds}秒）")
                process.kill()
                await process.wait()
                
                # 记录失败的chart_id并尝试下一个URL
                tried_chart_ids.append(chart_id)
                logger.warning(f"🔄 切换到下一个URL重试...")
                await asyncio.sleep(1)
                return await self._collect_htf_data(symbol, timeframe, tried_chart_ids)
            
            elapsed_time = round(time.time() - start_time, 2)
            
            # 检测并记录冷启动情况（首次采集通常需要30秒以上）
            if elapsed_time > 30:
                logger.warning(f"⏱️ 采集耗时较长 {elapsed_time}秒，可能是冷启动（首次请求需要加载TradingView库）")
            logger.info(f"⏱️ 采集耗时: {elapsed_time}秒")
            
            # 输出JavaScript调试日志（stderr）
            if stderr_str:
                for line in stderr_str.strip().split('\n'):
                    if line.strip():
                        logger.info(f"[Node.js] {line}")
            
            if returncode != 0:
                logger.error(f"❌ 采集脚本执行失败，返回码: {returncode}")
                logger.error(f"❌ 错误输出: {stderr_str[:500]}")
                
                # 记录失败的chart_id并尝试下一个URL
                tried_chart_ids.append(chart_id)
                logger.warning(f"🔄 切换到下一个URL重试...")
                await asyncio.sleep(1)  # 短暂等待
                return await self._collect_htf_data(symbol, timeframe, tried_chart_ids)
            
            # 解析JSON输出（stdout最后一行是JSON数据）
            output_lines = stdout_str.strip().split('\n')
            if not output_lines:
                logger.error(f"❌ 采集脚本无输出")
                
                # 记录失败的chart_id并尝试下一个URL
                tried_chart_ids.append(chart_id)
                logger.warning(f"🔄 切换到下一个URL重试...")
                await asyncio.sleep(1)
                return await self._collect_htf_data(symbol, timeframe, tried_chart_ids)
            
            # 找到JSON数据行（通常是最后一行）
            json_data = None
            for line in reversed(output_lines):
                line = line.strip()
                if line.startswith('{'):
                    try:
                        json_data = json.loads(line)
                        break
                    except json.JSONDecodeError:
                        continue
            
            if not json_data:
                logger.error(f"❌ 无法解析采集数据")
                logger.error(f"原始输出: {result.stdout[:500]}")
                
                # 记录失败的chart_id并尝试下一个URL
                tried_chart_ids.append(chart_id)
                logger.warning(f"🔄 切换到下一个URL重试...")
                await asyncio.sleep(1)
                return await self._collect_htf_data(symbol, timeframe, tried_chart_ids)
            
            # 提取studies中的plot数据
            if 'studies' not in json_data or not json_data['studies']:
                logger.warning(f"⚠️ 未找到指标数据 (Chart ID={chart_id})")
                logger.warning(f"⚠️ JSON响应: {str(json_data)[:200]}...")
                
                # 记录失败的chart_id并尝试下一个URL
                tried_chart_ids.append(chart_id)
                logger.warning(f"🔄 未找到指标数据，切换到下一个URL重试... (已尝试{len(tried_chart_ids)}/{max_url_attempts})")
                await asyncio.sleep(1)
                return await self._collect_htf_data(symbol, timeframe, tried_chart_ids)
            
            # 合并所有指标的plot数据
            # plots格式: [{'name': 'UpperBand', 'time': 123456, 'value': 274.89}, ...]
            indicators = {}
            for study in json_data['studies']:
                if 'plots' in study and study['plots']:
                    # plots是一个列表，每个元素是 {name, time, value}
                    for plot in study['plots']:
                        if isinstance(plot, dict) and 'name' in plot and 'value' in plot:
                            plot_name = plot['name']
                            plot_value = plot['value']
                            # 存储最新值（后面的会覆盖前面的）
                            indicators[plot_name] = plot_value
            
            # 检查指标数量是否足够（至少需要基本指标）
            if len(indicators) < 10:
                logger.warning(f"⚠️ 指标数量不足: {len(indicators)} 个（预期至少10个）, Chart ID={chart_id}")
                logger.warning(f"⚠️ 已采集指标: {list(indicators.keys())}")
                
                # 记录失败的chart_id并尝试下一个URL
                tried_chart_ids.append(chart_id)
                logger.warning(f"🔄 指标数量不足，切换到下一个URL重试... (已尝试{len(tried_chart_ids)}/{max_url_attempts})")
                await asyncio.sleep(1)
                return await self._collect_htf_data(symbol, timeframe, tried_chart_ids)
            
            logger.info(f"✅ 实时采集成功: {len(indicators)} 个指标")
            logger.info(f"📊 指标列表: {list(indicators.keys())[:10]}...")  # 显示前10个
            
            if tried_chart_ids:
                logger.info(f"🎯 成功使用 Chart ID={chart_id}（在 {len(tried_chart_ids) + 1} 次尝试后成功）")
            
            return indicators
                
        except subprocess.TimeoutExpired:
            logger.error(f"❌ 采集超时（{timeout_seconds}秒）")
            logger.error(f"❌ 超时诊断: symbol={full_symbol}, timeframe={timeframe}, chart_id={chart_id}")
            
            # 记录失败的chart_id并尝试下一个URL
            tried_chart_ids.append(chart_id)
            logger.warning(f"🔄 超时，切换到下一个URL重试...")
            await asyncio.sleep(1)
            return await self._collect_htf_data(symbol, timeframe, tried_chart_ids)
                
        except Exception as e:
            logger.error(f"❌ 实时采集失败: {e}", exc_info=True)
            
            # 记录失败的chart_id并尝试下一个URL
            # chart_id在try块开头就被定义，所以这里一定存在
            try:
                tried_chart_ids.append(chart_id)
                logger.warning(f"🔄 发生异常，切换到下一个URL重试...")
                await asyncio.sleep(1)
                return await self._collect_htf_data(symbol, timeframe, tried_chart_ids)
            except NameError:
                # 极少见情况：chart_id未定义（说明在初始化阶段就失败了）
                logger.error(f"❌ chart_id未定义，无法重试")
                return None
    
    def _update_signal_status(self, signal_id: int, status: str, error: Optional[str] = None):
        """更新信号状态"""
        conn = self._get_db_connection()
        cursor = conn.cursor()
        
        try:
            if error:
                cursor.execute("""
                    UPDATE signal_events 
                    SET status = %s, decision_reason = %s
                    WHERE id = %s
                """, (status, error, signal_id))
            else:
                cursor.execute("""
                    UPDATE signal_events 
                    SET status = %s
                    WHERE id = %s
                """, (status, signal_id))
            
            conn.commit()
        finally:
            cursor.close()
            conn.close()
    
    def _update_htf_timeframe(self, signal_id: int, htf_timeframe: str):
        """更新更高时间框架字段"""
        conn = self._get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE signal_events 
                SET htf_timeframe = %s
                WHERE id = %s
            """, (htf_timeframe, signal_id))
            conn.commit()
        finally:
            cursor.close()
            conn.close()
    
    def _save_htf_snapshot(self, signal_id: int, indicator_data: Dict):
        """保存HTF数据快照"""
        conn = self._get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE signal_events 
                SET htf_snapshot_json = %s
                WHERE id = %s
            """, (Json(indicator_data), signal_id))
            conn.commit()
        finally:
            cursor.close()
            conn.close()
    
    def _save_filter_result(self, signal_id: int, decision: str, reason: str, analysis: Dict):
        """保存过滤结果"""
        conn = self._get_db_connection()
        cursor = conn.cursor()
        
        try:
            # 更新signal_events表
            cursor.execute("""
                UPDATE signal_events 
                SET final_decision = %s, 
                    decision_reason = %s
                WHERE id = %s
            """, (decision, reason, signal_id))
            
            # 保存关键指标到signal_metrics表
            for key, value in analysis.get('indicators', {}).items():
                if value is not None:
                    try:
                        numeric_value = float(value)
                        cursor.execute("""
                            INSERT INTO signal_metrics 
                            (signal_id, indicator_name, value, confidence)
                            VALUES (%s, %s, %s, %s)
                        """, (signal_id, key, numeric_value, analysis.get('confidence', 0.0)))
                    except (ValueError, TypeError):
                        logger.warning(f"无法转换指标 {key} 的值为数字: {value}")
            
            conn.commit()
        finally:
            cursor.close()
            conn.close()
    
    async def _send_discord_notification(self, signal_id: int, 
                                        signal_data: Dict, filter_result: Dict):
        """发送Discord通知"""
        try:
            await send_filter_result_to_discord(
                signal_id=signal_id,
                signal_data=signal_data,  # 传递完整的原始信号数据
                decision=filter_result['decision'],
                reason=filter_result['reason'],
                analysis=filter_result['analysis']
            )
            logger.info(f"✅ Discord通知已发送")
        except Exception as e:
            logger.error(f"❌ 发送Discord通知失败: {e}", exc_info=True)


async def main():
    """测试主函数"""
    logging.basicConfig(level=logging.INFO)
    
    # 测试信号处理
    processor = SignalProcessor()
    
    test_signal = {
        'ticker': 'AAPL',
        'exchange': 'NASDAQ',
        'timeframe': '15',
        'direction': 'long',
        'rating': 'strong_buy',
        'user_id': 'test_user'
    }
    
    # 假设signal_id = 1
    await processor.process_signal(1, test_signal)


if __name__ == '__main__':
    asyncio.run(main())
