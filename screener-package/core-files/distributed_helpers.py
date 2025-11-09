"""
便捷函数 - 简化分布式采集调用
Helper functions for simplified distributed collection
"""

from typing import Dict, List, Optional
from distributed_collector_framework import CollectionMaster, CollectionTask, TaskType, create_batch_id


def collect_indicators_distributed(
    symbols: List[Dict[str, str]],
    num_processes: int = 4,
    threads_per_process: int = 10,
    **config
) -> tuple[Dict[str, Dict], int, int]:
    """
    分布式采集ABAD指标数据
    
    Args:
        symbols: 股票列表 [{"symbol": "AAPL", "exchange": "NASDAQ"}, ...]
        num_processes: 进程数（默认4）
        threads_per_process: 每进程线程数（默认10）
        **config: 其他配置
        
    Returns:
        tuple: (indicators_data, success_count, total_count)
            - indicators_data: {"AAPL": {...}, "MSFT": {...}}
            - success_count: 成功采集的数量
            - total_count: 总数量
    """
    from distributed_indicator_worker import IndicatorWorker
    
    # 创建任务
    task = CollectionTask(
        task_type=TaskType.INDICATOR,
        symbols=symbols,
        config={
            'chart_url': config.get('chart_url', 'https://www.tradingview.com/chart/H9T0AnUL/'),
            'timeframe': config.get('timeframe', '60'),
            'duration': config.get('duration', 60),
            'indicator_filter': config.get('indicator_filter', '@TDindicator ABAD'),
            **config
        },
        batch_id=create_batch_id('indicator')
    )
    
    # 创建Master并执行
    master = CollectionMaster(
        worker_class=IndicatorWorker,
        num_processes=num_processes,
        threads_per_process=threads_per_process
    )
    
    result = master.execute(task)
    
    return result['data'], result['success'], result['total']


def collect_screener_distributed(
    screener_type: str = 'SP500',
    num_processes: int = 1,
    **config
) -> Dict:
    """
    分布式爬取Screener页面
    
    Args:
        screener_type: SP500 or NQ100
        num_processes: 进程数（默认1）
        **config: 其他配置
        
    Returns:
        Dict: {"stocks": [...], "metadata": {...}}
    """
    from distributed_screener_worker import scrape_screener_distributed
    
    return scrape_screener_distributed(
        screener_type=screener_type,
        num_processes=num_processes,
        **config
    )


def collect_all_in_pipeline(
    screener_type: str = 'SP500',
    top_n: int = 10,
    num_processes: int = 4,
    threads_per_process: int = 10
) -> Dict:
    """
    完整的采集流水线：Screener → 指标采集
    
    Args:
        screener_type: SP500 or NQ100
        top_n: 取前N只股票
        num_processes: 指标采集进程数
        threads_per_process: 每进程线程数
        
    Returns:
        Dict: {
            "screener_results": {...},
            "indicator_results": {...},
            "summary": {...}
        }
    """
    import logging
    logger = logging.getLogger(__name__)
    
    logger.info(f"🚀 Starting collection pipeline: {screener_type} → Top{top_n} → Indicators")
    
    # 步骤1: 爬取Screener
    logger.info(f"Step 1: Scraping {screener_type} screener...")
    screener_data = collect_screener_distributed(screener_type)
    
    if not screener_data or 'stocks' not in screener_data:
        logger.error("Screener scraping failed")
        return {
            'screener_results': {},
            'indicator_results': {},
            'summary': {'status': 'failed', 'error': 'Screener scraping failed'}
        }
    
    stocks = screener_data['stocks'][:top_n]
    logger.info(f"✅ Screener found {len(screener_data['stocks'])} stocks, taking top {len(stocks)}")
    
    # 步骤2: 采集指标
    logger.info(f"Step 2: Collecting indicators for {len(stocks)} stocks...")
    
    # 转换为symbols格式
    symbols = [
        {'symbol': s['symbol'], 'exchange': s.get('exchange', 'NYSE')}
        for s in stocks
    ]
    
    indicators_data, success, total = collect_indicators_distributed(
        symbols=symbols,
        num_processes=num_processes,
        threads_per_process=threads_per_process
    )
    
    logger.info(f"✅ Indicator collection: {success}/{total} success")
    
    # 汇总结果
    summary = {
        'status': 'success',
        'screener_type': screener_type,
        'screener_total': len(screener_data['stocks']),
        'selected_stocks': len(stocks),
        'indicator_success': success,
        'indicator_total': total
    }
    
    return {
        'screener_results': screener_data,
        'indicator_results': indicators_data,
        'summary': summary
    }
