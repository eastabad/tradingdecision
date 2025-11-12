#!/usr/bin/env python3
"""
多URL并发采集器 - 将股票列表分配给多个进程，每个进程使用不同的图表URL
Multi-URL Concurrent Collector - Distribute stocks across processes with different chart URLs

使用场景：
- 有N只股票需要采集（如66只）
- 有M个图表URL（如10个）
- 将N只股票均匀分配给M个进程
- 每个进程使用一个URL，并发采集分配的股票
"""

import os
import time
import logging
import psycopg2
import json
from datetime import datetime
from multiprocessing import Pool, cpu_count
from typing import List, Dict, Tuple, Optional
import pytz

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - [%(processName)s] - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 导入URL管理器
try:
    from chart_url_manager import get_chart_urls
    HAS_URL_MANAGER = True
except ImportError:
    HAS_URL_MANAGER = False
    logger.warning("⚠️ chart_url_manager not found, using manual URL input")


def get_db_connection():
    """获取数据库连接"""
    return psycopg2.connect(os.getenv('DATABASE_URL'))


class MultiURLCollector:
    """
    多URL并发采集器
    
    架构：
    ┌─────────────────────────────────────┐
    │   Master (主控制器)                  │
    │   ├─ 66只股票                        │
    │   ├─ 10个URL                        │
    │   ├─ 分配: 每个进程约6-7只股票        │
    │   └─ 启动10个Worker进程              │
    └────────────┬────────────────────────┘
                 │
        ┌────────┴────────┐
        │                 │
    ┌───┴────┐       ┌────┴────┐
    │ Worker1│  ...  │Worker10 │
    │ URL1   │       │ URL10   │
    │ 7 stocks│      │ 6 stocks│
    └────────┘       └─────────┘
    """
    
    def __init__(self, 
                 chart_urls: List[str],
                 num_processes: Optional[int] = None):
        """
        初始化多URL采集器
        
        Args:
            chart_urls: 图表URL列表（如10个不同的URL）
            num_processes: 进程数（默认=len(chart_urls)）
        """
        self.chart_urls = chart_urls
        self.num_processes = num_processes or len(chart_urls)
        
        if self.num_processes > len(chart_urls):
            logger.warning(f"进程数({self.num_processes}) > URL数({len(chart_urls)})，将循环使用URL")
        
        logger.info(f"多URL采集器初始化: {len(chart_urls)}个URL, {self.num_processes}个进程")
    
    def _shard_stocks(self, stocks: List[Dict], num_shards: int) -> List[List[Dict]]:
        """
        将股票列表分片
        
        Args:
            stocks: 股票列表
            num_shards: 分片数量
            
        Returns:
            List[List[Dict]]: 分片后的列表
        """
        shards = [[] for _ in range(num_shards)]
        for i, stock in enumerate(stocks):
            shards[i % num_shards].append(stock)
        return shards
    
    def collect(self,
                stocks: List[Dict],
                indicator_filter: str = '@TDindicator ABAD',
                timeframe: str = '60',
                duration: int = 20,
                batch_timestamp: Optional[str] = None) -> Dict:
        """
        执行多URL并发采集
        
        Args:
            stocks: 股票列表 [{"symbol": "AAPL", "exchange": "NASDAQ"}, ...]
            indicator_filter: 指标过滤器
            timeframe: 时间周期
            duration: 采集时长（秒）
            batch_timestamp: 批次时间戳
            
        Returns:
            Dict: 采集统计信息
        """
        logger.info("=" * 70)
        logger.info("🚀 多URL并发采集开始")
        logger.info("=" * 70)
        logger.info(f"总股票数: {len(stocks)}")
        logger.info(f"URL数: {len(self.chart_urls)}")
        logger.info(f"进程数: {self.num_processes}")
        logger.info(f"指标: {indicator_filter}")
        logger.info(f"时间周期: {timeframe}")
        logger.info("=" * 70)
        
        start_time = time.time()
        
        # 分片股票列表
        shards = self._shard_stocks(stocks, self.num_processes)
        
        logger.info(f"分片分配:")
        for i, shard in enumerate(shards):
            url_index = i % len(self.chart_urls)
            logger.info(f"  进程{i}: {len(shard)}只股票 → URL{url_index}")
        
        # 准备Worker参数
        worker_args = []
        for i, shard in enumerate(shards):
            if not shard:  # 跳过空分片
                continue
            
            url_index = i % len(self.chart_urls)
            chart_url = self.chart_urls[url_index]
            
            worker_args.append((
                i,  # worker_id
                shard,  # 股票列表
                chart_url,  # 图表URL
                indicator_filter,
                timeframe,
                duration,
                batch_timestamp
            ))
        
        # 启动多进程
        with Pool(processes=len(worker_args)) as pool:
            results = pool.starmap(self._run_worker, worker_args)
        
        # 汇总结果
        total_success = sum(r['success'] for r in results)
        total_processed = sum(r['total'] for r in results)
        total_failed = sum(r['failed'] for r in results)
        
        elapsed = time.time() - start_time
        
        logger.info("=" * 70)
        logger.info("✅ 多URL并发采集完成")
        logger.info("=" * 70)
        logger.info(f"总计: {total_processed}只股票")
        logger.info(f"成功: {total_success}")
        logger.info(f"失败: {total_failed}")
        logger.info(f"耗时: {elapsed:.1f}秒")
        logger.info(f"平均: {elapsed/total_processed:.1f}秒/股票")
        
        # 计算加速比（假设串行每股票60秒）
        serial_time = total_processed * 60
        speedup = serial_time / elapsed if elapsed > 0 else 0
        logger.info(f"加速比: ~{speedup:.1f}x")
        logger.info("=" * 70)
        
        return {
            'total': total_processed,
            'success': total_success,
            'failed': total_failed,
            'elapsed': elapsed,
            'speedup': speedup
        }
    
    @staticmethod
    def _run_worker(worker_id: int,
                    stocks: List[Dict],
                    chart_url: str,
                    indicator_filter: str,
                    timeframe: str,
                    duration: int,
                    batch_timestamp: Optional[str]) -> Dict:
        """
        Worker进程：采集分配的股票列表
        
        ⚠️ 关键修复：每次采集完成后必须cleanup，防止Study泄漏
        
        Args:
            worker_id: Worker ID
            stocks: 股票列表
            chart_url: 图表URL（废弃，改用动态创建chart避免URL池冲突）
            indicator_filter: 指标过滤器
            timeframe: 时间周期
            duration: 采集时长
            batch_timestamp: 批次时间戳
            
        Returns:
            Dict: 采集统计
        """
        from tradingview_js_client import TradingViewJSClient
        
        logger.info(f"[Worker{worker_id}] 🚀 开始采集 {len(stocks)}只股票（每次采集后cleanup）")
        logger.info(f"[Worker{worker_id}] ⚠️ 不使用固定chartURL，动态创建chart避免与微服务URL池冲突")
        
        session_id = os.getenv('TRADINGVIEW_SESSION_ID')
        if not session_id:
            logger.error(f"[Worker{worker_id}] 未找到TRADINGVIEW_SESSION_ID")
            return {'success': 0, 'failed': len(stocks), 'total': len(stocks)}
        
        success_count = 0
        failed_count = 0
        
        for idx, stock in enumerate(stocks, 1):
            symbol = stock.get('symbol')
            exchange = stock.get('exchange', '')
            full_symbol = f"{exchange}:{symbol}" if exchange else symbol
            
            # ✅ 关键修复：每只股票使用独立的client，采集完立即cleanup
            client = None
            try:
                logger.info(f"[Worker{worker_id}] [{idx}/{len(stocks)}] 📊 采集 {full_symbol}...")
                
                # 为每只股票创建新的client实例
                client = TradingViewJSClient(session_id=session_id)
                
                # 采集数据（不指定chartURL，让它动态创建新chart）
                data = client.scrape_custom_indicators(
                    chart_url=None,  # ✅ None = 动态创建chart，避免URL池污染
                    symbol=full_symbol,
                    timeframe=timeframe,
                    duration=duration,
                    indicator_filter=indicator_filter
                )
                
                if data and 'studies' in data:
                    studies = data['studies']
                    if studies:
                        # 保存到数据库
                        save_success = MultiURLCollector._save_indicator_data(
                            symbol=symbol,
                            exchange=exchange,
                            timeframe=timeframe,
                            studies=studies,
                            batch_timestamp=batch_timestamp
                        )
                        
                        if save_success:
                            success_count += 1
                            logger.info(f"[Worker{worker_id}] ✅ {full_symbol} 成功")
                        else:
                            failed_count += 1
                            logger.warning(f"[Worker{worker_id}] ⚠️ {full_symbol} 保存失败（跳过）")
                    else:
                        failed_count += 1
                        logger.warning(f"[Worker{worker_id}] ⚠️ {full_symbol} 无指标数据（跳过）")
                else:
                    failed_count += 1
                    logger.warning(f"[Worker{worker_id}] ⚠️ {full_symbol} 采集失败（可能交易所不对，跳过）")
                    
            except Exception as e:
                failed_count += 1
                error_msg = str(e).lower()
                if 'invalid symbol' in error_msg or 'symbol error' in error_msg:
                    logger.warning(f"[Worker{worker_id}] ⚠️ {full_symbol} 交易所错误（跳过）: {str(e)}")
                else:
                    logger.error(f"[Worker{worker_id}] ❌ {full_symbol} 异常（跳过）: {str(e)}")
                # 继续处理下一个股票，不中断
            finally:
                # ✅ 关键：每次采集完成后关闭client释放资源
                # TradingViewJSClient通过subprocess调用tradingview_scraper.js
                # 脚本结束时会自动调用client.end()清理WebSocket连接
                # 此处显式关闭确保资源释放（如果client有close方法）
                if client and hasattr(client, 'close'):
                    try:
                        client.close()
                    except:
                        pass  # 忽略关闭错误
                client = None  # 确保下一次循环创建新实例
        
        logger.info(f"[Worker{worker_id}] ✅ 完成: {success_count}/{len(stocks)} 成功")
        logger.info(f"[Worker{worker_id}] 🧹 每次采集后已自动cleanup，无Study泄漏风险")
        
        return {
            'worker_id': worker_id,
            'success': success_count,
            'failed': failed_count,
            'total': len(stocks)
        }
    
    @staticmethod
    def _save_indicator_data(symbol: str,
                            exchange: str,
                            timeframe: str,
                            studies: List[Dict],
                            batch_timestamp: Optional[str]) -> bool:
        """
        保存指标数据到数据库
        
        Args:
            symbol: 股票代码
            exchange: 交易所
            timeframe: 时间周期
            studies: 指标数据
            batch_timestamp: 批次时间戳
            
        Returns:
            bool: 是否成功
        """
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # 提取ABAD指标字段
            indicator_data = MultiURLCollector._extract_abad_fields(studies)
            
            if not indicator_data:
                conn.close()
                return False
            
            # 准备时间戳
            now = datetime.now(pytz.UTC)
            
            # UPSERT到indicator_readings表
            query = """
                INSERT INTO indicator_readings 
                    (symbol, timeframe, indicator_name, data_timestamp, plot_data, created_at, updated_at, batch_timestamp)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (symbol, timeframe, indicator_name, data_timestamp)
                DO UPDATE SET 
                    plot_data = EXCLUDED.plot_data,
                    updated_at = EXCLUDED.updated_at,
                    batch_timestamp = EXCLUDED.batch_timestamp
            """
            
            cursor.execute(query, (
                symbol,
                timeframe,
                '@TDindicator ABAD',
                now,
                json.dumps(indicator_data),
                now,
                now,
                batch_timestamp
            ))
            
            conn.commit()
            cursor.close()
            conn.close()
            
            return True
            
        except Exception as e:
            logger.error(f"保存数据失败 {symbol}: {str(e)}")
            return False
    
    @staticmethod
    def _extract_abad_fields(studies: List[Dict]) -> Optional[Dict]:
        """提取ABAD指标字段（同时保留原始字段名和映射字段名）"""
        result = {}
        
        for study in studies:
            plots = study.get('plots', [])
            
            for plot in plots:
                plot_name = plot.get('name', '')
                value = plot.get('value')
                
                if value is None:
                    continue
                
                # 存储所有原始字段（用于筛选功能）
                result[plot_name] = value
                
                # 同时创建映射字段（用于Discord通知和兼容性）
                try:
                    if plot_name == 'finaltotalScore':
                        result['total_score'] = float(value)
                    elif plot_name == 'Final_maintrendScore':
                        result['main_trend'] = float(value)
                    elif plot_name == 'Final_WAVEScore':
                        result['wave'] = float(value)
                    elif plot_name == 'Final_HTFScore':
                        result['htf'] = float(value)
                    elif plot_name == 'TSI':
                        result['wavevalue'] = round(float(value), 2)
                    elif plot_name == 'TSIHA':
                        result['wave_aiha'] = int(value)
                    elif plot_name == 'TSIMASTATUS':
                        result['wave_aima'] = int(value)
                except (ValueError, TypeError):
                    pass  # 映射字段转换失败，但原始字段已保存
        
        # 如果至少有一个字段有值，则返回
        if result:
            return result
        return None


# 便捷函数
def collect_with_multiple_urls(
    stocks: List[Dict],
    chart_urls: Optional[List[str]] = None,
    indicator_filter: str = '@TDindicator ABAD',
    timeframe: str = '60',
    duration: int = 20,
    num_processes: Optional[int] = None,
    batch_timestamp: Optional[str] = None
) -> Dict:
    """
    使用多个URL并发采集股票指标
    
    Args:
        stocks: 股票列表 [{"symbol": "AAPL", "exchange": "NASDAQ"}, ...]
        chart_urls: 图表URL列表（如10个不同的URL）
                   如果不提供，将自动从配置文件/环境变量读取
        indicator_filter: 指标过滤器
        timeframe: 时间周期
        duration: 采集时长
        num_processes: 进程数（默认=len(chart_urls)）
        batch_timestamp: 批次时间戳
        
    Returns:
        Dict: 采集统计
    """
    # 如果未提供URLs，自动从配置读取
    if chart_urls is None:
        if HAS_URL_MANAGER:
            chart_urls = get_chart_urls()
            logger.info(f"📋 从配置加载 {len(chart_urls)} 个URL")
        else:
            raise ValueError("请提供chart_urls参数，或配置chart_urls.json文件")
    
    collector = MultiURLCollector(
        chart_urls=chart_urls,
        num_processes=num_processes
    )
    
    return collector.collect(
        stocks=stocks,
        indicator_filter=indicator_filter,
        timeframe=timeframe,
        duration=duration,
        batch_timestamp=batch_timestamp
    )


if __name__ == "__main__":
    # 示例用法
    print("=" * 70)
    print("多URL并发采集器")
    print("=" * 70)
    
    # 示例：66只股票，10个URL
    example_stocks = [
        {'symbol': f'STOCK{i}', 'exchange': 'NYSE'}
        for i in range(1, 67)
    ]
    
    example_urls = [
        f'https://www.tradingview.com/chart/URL{i}/'
        for i in range(1, 11)
    ]
    
    print(f"\n示例配置:")
    print(f"  股票数: {len(example_stocks)}")
    print(f"  URL数: {len(example_urls)}")
    print(f"  每个进程约: {len(example_stocks) // len(example_urls)}只股票")
    print(f"\n实际使用时请替换为真实的股票列表和URL")
    print("=" * 70)
