"""
TradingView 数据采集调度器
自动执行定时采集任务
支持并发执行多个定时任务
"""
import os
import time
import logging
from datetime import datetime, timedelta
import pytz
import psycopg2
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from concurrent.futures import ThreadPoolExecutor, as_completed
import queue_collector
import batch_comparison_filter
import screener_manager
import asyncio
import discord_webhook_manager

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def get_db_connection():
    """获取数据库连接"""
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        raise Exception("DATABASE_URL not found")
    return psycopg2.connect(database_url)

def cleanup_stale_queue_tasks():
    """
    清理采集队列中的陈旧任务
    将超过2小时仍处于pending或processing状态的任务标记为失败
    每小时自动执行
    """
    try:
        logger.info("开始清理采集队列中的陈旧任务...")
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 计算2小时前的时间
        two_hours_ago = datetime.now() - timedelta(hours=2)
        
        # 查找陈旧任务
        cursor.execute("""
            SELECT COUNT(*)
            FROM collection_queue
            WHERE status IN ('pending', 'processing')
              AND created_at < %s
        """, (two_hours_ago,))
        
        stale_count = cursor.fetchone()[0]
        
        if stale_count > 0:
            logger.info(f"发现 {stale_count} 个陈旧任务（超过2小时的pending/processing任务）")
            
            # 将陈旧任务标记为失败
            cursor.execute("""
                UPDATE collection_queue
                SET status = 'failed',
                    error_message = '任务超时：超过2小时未完成，已自动清理',
                    updated_at = NOW()
                WHERE status IN ('pending', 'processing')
                  AND created_at < %s
            """, (two_hours_ago,))
            
            updated_count = cursor.rowcount
            conn.commit()
            
            logger.info(f"✅ 成功清理 {updated_count} 个陈旧任务")
        else:
            logger.info("✅ 没有需要清理的陈旧任务")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        logger.error(f"清理陈旧任务失败: {str(e)}", exc_info=True)

def cleanup_old_data():
    """
    清理数据库中昨天之前的数据，只保留当天的数据
    每天凌晨自动执行
    """
    try:
        logger.info("开始执行数据库清理任务...")
        
        # 获取纽约时区的今天0点
        ny_tz = pytz.timezone('America/New_York')
        now = datetime.now(ny_tz)
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        
        logger.info(f"纽约时间今天开始: {today_start.strftime('%Y-%m-%d %H:%M:%S %Z')}")
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 删除今天0点之前的数据
        # batch_timestamp是不带时区的时间戳，但实际存储的是纽约时间
        # 所以直接用today_start的时间部分（不带时区）进行比较
        today_start_naive = today_start.replace(tzinfo=None)
        
        cursor.execute("""
            DELETE FROM indicator_readings
            WHERE batch_timestamp < %s
        """, (today_start_naive,))
        
        deleted_count = cursor.rowcount
        conn.commit()
        
        # 获取剩余数据量
        cursor.execute("SELECT COUNT(*) FROM indicator_readings")
        remaining_count = cursor.fetchone()[0]
        
        cursor.close()
        conn.close()
        
        logger.info(f"✅ 数据库清理完成: 删除了 {deleted_count} 条旧数据，剩余 {remaining_count} 条当天数据")
        
    except Exception as e:
        logger.error(f"数据库清理失败: {str(e)}", exc_info=True)

def execute_screener_task():
    """
    执行Screener爬取任务
    每日自动执行（可配置）
    """
    try:
        logger.info("=" * 60)
        logger.info("🔍 开始执行 Screener 爬取任务...")
        logger.info("=" * 60)
        
        # 获取Discord webhook - 使用'my' webhook
        webhooks = discord_webhook_manager.get_all_webhooks()
        webhook_url = None
        if webhooks:
            # 优先使用名为'my'的webhook
            my_webhook = None
            for w in webhooks:
                if w['webhook_name'] == 'my':
                    my_webhook = w
                    break
            
            if my_webhook:
                webhook_url = my_webhook['webhook_url']
                logger.info(f"使用 Discord Webhook: {my_webhook['webhook_name']}")
            else:
                # 如果没有'my'，使用第一个
                webhook_url = webhooks[0]['webhook_url']
                logger.info(f"使用 Discord Webhook: {webhooks[0]['webhook_name']}")
        else:
            logger.warn("⚠️ 未配置 Discord Webhook，将跳过通知")
        
        # 配置Screener URL列表
        screener_configs = [
            {
                'url': 'https://www.tradingview.com/screener/4smfwlNI/',  # 1H LONG
                'source': 'main',
                'direction': 'long'
            },
            {
                'url': 'https://www.tradingview.com/screener/PZpOMeUm/',  # 1H SHORT
                'source': 'short',
                'direction': 'short'
            },
            # 可以添加更多配置（15M等）
            # {
            #     'url': 'https://www.tradingview.com/screener/...',
            #     'source': 'tdindicator',
            #     'direction': 'long'
            # },
        ]
        
        # 执行每个配置的爬取任务
        for config in screener_configs:
            try:
                logger.info(f"执行 {config['source']} 爬取...")
                asyncio.run(screener_manager.run_full_screener_workflow(
                    screener_url=config['url'],
                    source=config['source'],
                    direction=config['direction'],
                    webhook_url=webhook_url
                ))
                logger.info(f"✅ {config['source']} 爬取完成")
            except Exception as e:
                logger.error(f"❌ {config['source']} 爬取失败: {str(e)}", exc_info=True)
        
        logger.info("=" * 60)
        logger.info("✅ Screener 爬取任务执行完成")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"Screener 任务执行失败: {str(e)}", exc_info=True)

def should_run_at(execution_times, last_run_map=None, timezone_str='America/New_York'):
    """
    检查当前时间是否匹配任何配置的执行时间点（支持精确到分钟）
    
    Args:
        execution_times: 执行时间列表，如 ["09:10", "12:15", "15:30"]
        last_run_map: 每个时间点的最后执行时间映射，如 {"09:10": "2025-10-29T09:10:00", ...}
        timezone_str: 时区字符串
    
    Returns:
        (bool, str or None): (是否应该运行, 匹配的时间点)
    """
    if not execution_times:
        return False, None
    
    tz = pytz.timezone(timezone_str)
    now = datetime.now(tz)
    current_time_str = now.strftime('%H:%M')
    
    if last_run_map is None:
        last_run_map = {}
    
    # 检查每个配置的执行时间点
    for time_point in execution_times:
        # 解析时间点（格式：HH:MM）
        try:
            target_hour, target_minute = map(int, time_point.split(':'))
        except (ValueError, AttributeError):
            logger.warning(f"⚠️ 时间点格式错误: {time_point}")
            continue
        
        # 计算时间差（±1分钟容错，适应5分钟轮询间隔）
        # 使用循环距离算法处理跨午夜情况（如23:59和00:01）
        current_minutes = now.hour * 60 + now.minute
        target_minutes = target_hour * 60 + target_minute
        diff = abs(current_minutes - target_minutes)
        # 循环距离：取两个方向的最小值（适应24小时循环）
        time_diff_minutes = min(diff, 1440 - diff)  # 1440 = 24*60分钟
        
        # 如果当前时间在目标时间的±1分钟内
        if time_diff_minutes <= 1:
            # 检查今天这个时间点是否已经执行过
            last_run_str = last_run_map.get(time_point)
            if last_run_str:
                try:
                    # 解析ISO格式时间
                    last_run_dt = datetime.fromisoformat(last_run_str.replace('Z', '+00:00'))
                    if last_run_dt.tzinfo is None:
                        last_run_dt = pytz.UTC.localize(last_run_dt)
                    last_run_local = last_run_dt.astimezone(tz)
                    
                    # 如果今天已经执行过这个时间点，跳过
                    if last_run_local.date() == now.date():
                        logger.debug(f"时间点 {time_point} 今天已执行过，跳过")
                        continue
                except Exception as e:
                    logger.warning(f"⚠️ 解析last_run_map[{time_point}]失败: {e}")
            
            # 找到匹配的时间点
            logger.info(f"✅ 匹配到执行时间点: {time_point} (当前: {current_time_str})")
            return True, time_point
    
    return False, None

def should_run_now(start_hour, end_hour, last_run_time=None, timezone_str='America/New_York'):
    """
    [已废弃] 检查当前时间是否在配置的运行时间范围内（仅用于向后兼容）
    
    请使用 should_run_at() 替代此函数
    
    Args:
        start_hour: 开始小时
        end_hour: 结束小时
        last_run_time: 上次运行时间
        timezone_str: 时区字符串
    
    Returns:
        bool: 是否应该运行
    """
    tz = pytz.timezone(timezone_str)
    now = datetime.now(tz)
    current_hour = now.hour
    
    # 检查是否在时间范围内
    in_time_range = start_hour <= current_hour <= end_hour
    if not in_time_range:
        return False
    
    # 检查是否在整点的前30分钟内（避免错过整点）
    # 使用30分钟窗口，确保即使Scheduler重启也能执行任务
    is_near_hour_start = now.minute < 30
    if not is_near_hour_start:
        return False
    
    # 如果有上次运行记录，检查是否在同一小时内已经运行过
    if last_run_time:
        # 将 last_run_time 转换为纽约时区
        if last_run_time.tzinfo is None:
            last_run_utc = pytz.UTC.localize(last_run_time)
        else:
            last_run_utc = last_run_time
        last_run_ny = last_run_utc.astimezone(tz)
        
        # 如果上次运行的小时和当前小时相同，跳过
        if last_run_ny.hour == current_hour and last_run_ny.date() == now.date():
            logger.debug(f"当前小时 {current_hour}:00 已经执行过，跳过")
            return False
    
    return True

def has_unfinished_tasks_in_queue(task_name):
    """
    检查队列中是否已有该任务的未完成任务（不限时间）
    防止Scheduler重启时创建重复任务
    
    注意：此函数按task_name检查，假设每个list_name在scheduled_collections中是唯一的。
    如果将来需要支持多个schedule共享同一list_name，需要添加scheduled_collection_id字段。
    
    Args:
        task_name: 任务名称
    
    Returns:
        (bool, int, int, str): (是否有未完成任务, pending数量, processing数量, 最早batch时间)
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 检查所有未完成任务（不限时间），确保即使长时间运行或Scheduler离线很久也能防重复
        cursor.execute("""
            SELECT 
                COUNT(*) FILTER (WHERE status = 'pending') as pending_count,
                COUNT(*) FILTER (WHERE status = 'processing') as processing_count,
                MIN(batch_timestamp) as earliest_batch
            FROM collection_queue
            WHERE task_name = %s
              AND status IN ('pending', 'processing')
        """, (task_name,))
        
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if result:
            pending_count = result[0] or 0
            processing_count = result[1] or 0
            earliest_batch = result[2]
            has_unfinished = (pending_count + processing_count) > 0
            
            batch_str = earliest_batch.strftime('%Y-%m-%d %H:%M:%S') if earliest_batch else 'N/A'
            return has_unfinished, pending_count, processing_count, batch_str
        
        return False, 0, 0, 'N/A'
        
    except Exception as e:
        logger.error(f"检查未完成任务失败: {str(e)}")
        return False, 0, 0, 'N/A'

def execute_scheduled_task(task_id, list_id, list_name, chart_url, timeframe, indicator_filter, filter_rule_id=None, matched_time=None, duration=20):
    """
    执行单个定时任务
    
    Args:
        task_id: 定时任务ID
        list_id: 列表ID
        list_name: 列表名称
        chart_url: 图表URL
        timeframe: 时间框架
        indicator_filter: 指标过滤器
        filter_rule_id: 筛选规则ID（可选）
        matched_time: 匹配的执行时间点（如"09:10"）
        duration: 单个股票采集时间
    """
    logger.info(f"开始执行定时任务: {list_name} (ID: {task_id}, 时间点: {matched_time})")
    
    # 检查队列中是否已有未完成的任务（防止Scheduler重启导致重复）
    has_unfinished, pending_count, processing_count, earliest_batch = has_unfinished_tasks_in_queue(list_name)
    
    if has_unfinished:
        logger.warning(f"⚠️  任务 '{list_name}' 队列中已有未完成任务 (pending: {pending_count}, processing: {processing_count}, 批次: {earliest_batch})，跳过本次执行以防重复")
        return
    
    try:
        # 1. 获取TradingView Session ID
        session_id = os.getenv('TRADINGVIEW_SESSION_ID')
        if not session_id:
            raise Exception("TRADINGVIEW_SESSION_ID not found")
        
        # 2. 生成批次时间戳（使用纽约时间）
        ny_tz = pytz.timezone('America/New_York')
        batch_timestamp = datetime.now(ny_tz)
        logger.info(f"批次时间戳（纽约时间）: {batch_timestamp.strftime('%Y-%m-%d %H:%M:%S %Z')}")
        
        # 3. 获取股票列表
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT stock_code, company_name, exchange
            FROM collection_list_stocks
            WHERE list_id = %s
        """, (list_id,))
        
        stocks = []
        for row in cursor.fetchall():
            stocks.append({
                'symbol': row[0],
                'exchange': row[2],
                'company_name': row[1] or row[0]
            })
        
        cursor.close()
        conn.close()
        
        logger.info(f"任务 '{list_name}' 共有 {len(stocks)} 只股票")
        
        # 4. 使用多URL并发采集模块
        try:
            from multi_url_collector import collect_with_multiple_urls
            
            logger.info(f"🚀 使用多URL并发采集（10个URL并发）")
            
            # 执行采集（自动从配置文件读取10个URL）
            result = collect_with_multiple_urls(
                stocks=stocks,
                chart_urls=None,  # 自动从chart_urls.json加载10个URL
                indicator_filter=indicator_filter,
                timeframe=timeframe,
                duration=duration,
                num_processes=None,  # 使用默认进程数（=URL数量）
                batch_timestamp=batch_timestamp.strftime('%Y-%m-%d %H:%M:%S')
            )
            
            success_count = result.get('success', 0)
            failed_count = result.get('failed', 0)
            
            logger.info(f"✅ 采集完成: 成功 {success_count}/{len(stocks)}, 失败 {failed_count}, 耗时 {result.get('total_time', 0):.1f}秒")
            
        except Exception as e:
            logger.error(f"❌ 采集失败: {e}", exc_info=True)
            success_count = 0
            failed_count = len(stocks)
        
        # 5. 更新定时任务的运行时间和last_run_map
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 获取当前的last_run_map
        cursor.execute("SELECT last_run_map FROM scheduled_collections WHERE id = %s", (task_id,))
        result = cursor.fetchone()
        last_run_map = result[0] if result else {}
        
        if last_run_map is None:
            last_run_map = {}
        
        # 更新matched_time的执行时间（使用timezone-aware UTC时间戳）
        if matched_time:
            import json
            if isinstance(last_run_map, str):
                last_run_map = json.loads(last_run_map)
            
            # 使用UTC时间戳，确保时区一致性
            utc_now = datetime.now(pytz.UTC)
            last_run_map[matched_time] = utc_now.isoformat()
            
            cursor.execute("""
                UPDATE scheduled_collections
                SET last_run_time = %s, last_run_map = %s, updated_at = NOW()
                WHERE id = %s
            """, (utc_now, json.dumps(last_run_map), task_id))
        else:
            # 向后兼容：如果没有matched_time，只更新last_run_time
            cursor.execute("""
                UPDATE scheduled_collections
                SET last_run_time = %s, updated_at = NOW()
                WHERE id = %s
            """, (datetime.now(), task_id))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"定时任务执行完成: 成功 {success_count}, 失败 {failed_count}")
        
        # 6. 自动筛选和Discord推送（支持多个筛选规则）
        if success_count > 0 and filter_rule_id:
            # filter_rule_id可能是单个ID（旧数据）或数组
            filter_rule_ids = filter_rule_id if isinstance(filter_rule_id, list) else [filter_rule_id]
            
            logger.info(f"开始执行 {len(filter_rule_ids)} 个筛选规则...")
            
            from rule_based_filter import apply_filter_with_discord
            
            for idx, rule_id in enumerate(filter_rule_ids, 1):
                try:
                    logger.info(f"[{idx}/{len(filter_rule_ids)}] 处理筛选规则 ID: {rule_id}")
                    
                    # 从filter_templates表获取规则（数据筛选页面的规则）
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute("""
                        SELECT id, template_name, conditions, description, 
                               is_active, discord_webhook_url, webhook_url_2, send_to_discord
                        FROM filter_templates
                        WHERE id = %s
                    """, (rule_id,))
                    
                    row = cursor.fetchone()
                    cursor.close()
                    conn.close()
                    
                    if not row:
                        logger.warning(f"⚠️  筛选规则 ID {rule_id} 不存在，跳过")
                        continue
                    elif not row[4]:  # is_active
                        logger.warning(f"⚠️  筛选规则 '{row[1]}' 已禁用，跳过")
                        continue
                    
                    # 构建template字典
                    template = {
                        'id': row[0],
                        'template_name': row[1],
                        'conditions': row[2],  # JSONB条件
                        'description': row[3],
                        'is_active': row[4],
                        'discord_webhook_url': row[5],
                        'webhook_url_2': row[6],
                        'send_to_discord': row[7]
                    }
                    
                    logger.info(f"执行筛选规则: {template['template_name']}")
                    
                    # 使用rule_based_filter执行筛选
                    # 注意：batch_timestamp需要转换为字符串格式（与数据库存储格式一致）
                    batch_ts_str = batch_timestamp.strftime('%Y-%m-%d %H:%M:%S') if hasattr(batch_timestamp, 'strftime') else str(batch_timestamp)
                    success, message, filtered_count = apply_filter_with_discord(
                        batch_timestamp=batch_ts_str,
                        template=template
                    )
                    
                    if success:
                        logger.info(f"✅ 筛选规则 '{template['template_name']}' 执行成功: {message}")
                        if filtered_count > 0:
                            logger.info(f"🎯 匹配 {filtered_count} 个符合条件的股票")
                    else:
                        logger.error(f"❌ 筛选规则 '{template['template_name']}' 执行失败: {message}")
                        
                except Exception as e:
                    logger.error(f"执行筛选规则 ID {rule_id} 失败: {str(e)}", exc_info=True)
                    continue
            
            logger.info(f"✅ 所有筛选规则执行完毕")
        elif success_count > 0 and not filter_rule_id:
            logger.info("ℹ️  未指定筛选规则，跳过自动筛选")
        
    except Exception as e:
        logger.error(f"执行定时任务失败: {str(e)}", exc_info=True)

def get_previous_batch_timestamp(current_batch):
    """
    获取前一个批次时间戳
    
    Args:
        current_batch: 当前批次时间戳
    
    Returns:
        前一个批次时间戳，如果没有则返回None
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT DISTINCT batch_timestamp
            FROM indicator_readings
            WHERE batch_timestamp < %s
            ORDER BY batch_timestamp DESC
            LIMIT 1
        """, (current_batch,))
        
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if result:
            return result[0]
        return None
        
    except Exception as e:
        logger.error(f"获取前一个批次失败: {str(e)}")
        return None

def check_and_run_scheduled_tasks():
    """
    检查并运行所有应该执行的定时任务
    支持精确时间点调度（如9:10, 12:15）
    每5分钟运行一次
    """
    logger.info("检查定时任务...")
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 获取所有活跃的定时任务（使用新的execution_times和last_run_map）
        cursor.execute("""
            SELECT id, list_id, list_name, chart_url, timeframe, indicator_filter,
                   execution_times, last_run_map, timezone,
                   COALESCE(filter_rule_ids, ARRAY[filter_rule_id]::INTEGER[]) as filter_rule_ids
            FROM scheduled_collections
            WHERE is_active = true
              AND execution_times IS NOT NULL
        """)
        
        tasks = cursor.fetchall()
        cursor.close()
        conn.close()
        
        if not tasks:
            logger.info("没有活跃的定时任务")
            return
        
        logger.info(f"找到 {len(tasks)} 个活跃的定时任务")
        
        # 收集需要执行的任务
        tasks_to_run = []
        for task in tasks:
            task_id, list_id, list_name, chart_url, timeframe, indicator_filter, execution_times, last_run_map, timezone_str, filter_rule_ids = task
            
            # 将JSONB转换为Python对象
            import json
            if isinstance(execution_times, str):
                execution_times = json.loads(execution_times)
            if isinstance(last_run_map, str):
                last_run_map = json.loads(last_run_map)
            elif last_run_map is None:
                last_run_map = {}
            
            # 检查是否应该运行（使用精确时间点匹配）
            should_run, matched_time = should_run_at(execution_times, last_run_map, timezone_str)
            if should_run:
                logger.info(f"准备执行任务: {list_name} (时间点: {matched_time})")
                tasks_to_run.append({
                    'task_id': task_id,
                    'list_id': list_id,
                    'list_name': list_name,
                    'chart_url': chart_url,
                    'timeframe': timeframe,
                    'indicator_filter': indicator_filter,
                    'filter_rule_id': filter_rule_ids,
                    'matched_time': matched_time
                })
            else:
                logger.debug(f"任务 {list_name} 暂不执行")
        
        # 如果没有需要执行的任务，直接返回
        if not tasks_to_run:
            logger.info("当前没有需要执行的定时任务")
            return
        
        # 串行执行所有任务（避免并发冲突导致TradingView连接过载）
        logger.info(f"🚀 开始串行执行 {len(tasks_to_run)} 个定时任务...")
        
        with ThreadPoolExecutor(max_workers=1) as executor:
            # 提交所有任务
            future_to_task = {
                executor.submit(
                    execute_scheduled_task,
                    task_id=task['task_id'],
                    list_id=task['list_id'],
                    list_name=task['list_name'],
                    chart_url=task['chart_url'],
                    timeframe=task['timeframe'],
                    indicator_filter=task['indicator_filter'],
                    filter_rule_id=task['filter_rule_id'],
                    matched_time=task['matched_time']
                ): task for task in tasks_to_run
            }
            
            # 等待所有任务完成
            completed_count = 0
            failed_count = 0
            
            for future in as_completed(future_to_task):
                task = future_to_task[future]
                try:
                    future.result()  # 获取结果，如果有异常会抛出
                    completed_count += 1
                    logger.info(f"✅ 任务 '{task['list_name']}' 执行完成 ({completed_count}/{len(tasks_to_run)})")
                except Exception as e:
                    failed_count += 1
                    logger.error(f"❌ 任务 '{task['list_name']}' 执行失败: {str(e)}", exc_info=True)
            
            logger.info(f"🎉 所有定时任务执行完毕: 成功 {completed_count}, 失败 {failed_count}")
    
    except Exception as e:
        logger.error(f"检查定时任务时出错: {str(e)}", exc_info=True)

def main():
    """主函数：启动调度器"""
    logger.info("=" * 60)
    logger.info("TradingView 定时采集调度器启动")
    logger.info("=" * 60)
    
    # 创建调度器
    scheduler = BackgroundScheduler(timezone=pytz.UTC)
    
    # 每5分钟检查一次定时任务
    scheduler.add_job(
        check_and_run_scheduled_tasks,
        CronTrigger(minute='*/5'),  # 每5分钟执行一次
        id='check_scheduled_tasks',
        name='检查定时任务',
        replace_existing=True
    )
    
    # 每小时清理陈旧的队列任务（UTC时间）
    scheduler.add_job(
        cleanup_stale_queue_tasks,
        CronTrigger(minute=0),  # 每小时整点执行
        id='cleanup_stale_queue',
        name='清理陈旧队列任务',
        replace_existing=True
    )
    
    # 每天凌晨1点清理旧数据（纽约时间）
    scheduler.add_job(
        cleanup_old_data,
        CronTrigger(hour=1, minute=0, timezone=pytz.timezone('America/New_York')),
        id='cleanup_old_data',
        name='清理旧数据',
        replace_existing=True
    )
    
    # Screener爬取任务：避开整点采集，使用非整点时间（纽约时间）
    # 9:15
    scheduler.add_job(
        execute_screener_task,
        CronTrigger(hour=9, minute=15, timezone=pytz.timezone('America/New_York')),
        id='screener_task_0915',
        name='Screener爬取_0915',
        replace_existing=True
    )
    # 10:30
    scheduler.add_job(
        execute_screener_task,
        CronTrigger(hour=10, minute=30, timezone=pytz.timezone('America/New_York')),
        id='screener_task_1030',
        name='Screener爬取_1030',
        replace_existing=True
    )
    # 13:30
    scheduler.add_job(
        execute_screener_task,
        CronTrigger(hour=13, minute=30, timezone=pytz.timezone('America/New_York')),
        id='screener_task_1330',
        name='Screener爬取_1330',
        replace_existing=True
    )
    # 14:30
    scheduler.add_job(
        execute_screener_task,
        CronTrigger(hour=14, minute=30, timezone=pytz.timezone('America/New_York')),
        id='screener_task_1430',
        name='Screener爬取_1430',
        replace_existing=True
    )
    
    # 启动调度器
    scheduler.start()
    logger.info("调度器已启动，每5分钟检查一次定时任务")
    logger.info("队列清理任务已配置，每小时整点执行（清理超过2小时的陈旧任务）")
    logger.info("数据清理任务已配置，每天凌晨1点（纽约时间）执行")
    logger.info("Screener爬取任务已配置，每天9:15、10:30、13:30、14:30（纽约时间）执行")
    
    # 立即执行一次检查
    check_and_run_scheduled_tasks()
    
    try:
        # 保持程序运行
        while True:
            time.sleep(60)
            # 每分钟输出一次心跳日志
            logger.debug("调度器运行中...")
    except (KeyboardInterrupt, SystemExit):
        logger.info("收到停止信号，关闭调度器...")
        scheduler.shutdown()
        logger.info("调度器已关闭")

if __name__ == '__main__':
    main()
