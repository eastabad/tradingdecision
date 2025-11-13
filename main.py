"""
Webhook信号过滤系统 - FastAPI主应用
包含：Webhook API + 规则管理 + 信号列表Web界面
"""

import os
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional
import asyncio
import pytz
import httpx

from fastapi import FastAPI, Request, HTTPException, Form
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import psycopg2
from psycopg2.extras import Json, RealDictCursor

from signal_processor import SignalProcessor
from signal_pre_filter import pre_filter_signal, PreFilterDecision
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 创建异步调度器（用于定时任务）
scheduler = AsyncIOScheduler(timezone='America/New_York')
logger.info("✅ APScheduler initialized with timezone: America/New_York")

app = FastAPI(title="Webhook Signal Filter", version="1.0.0")

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

DATABASE_URL = os.getenv('DATABASE_URL')
WEBHOOK_SECRET = os.getenv('WEBHOOK_SECRET', 'your-secret-key')

# ========== 纯异步架构：使用asyncio.Queue替代ThreadPoolExecutor ==========
MAX_CONCURRENT_WORKERS = int(os.getenv('MAX_CONCURRENT_WORKERS', '3'))
signal_queue = asyncio.Queue(maxsize=100)  # 最多缓存100个待处理信号
logger.info(f"✅ 异步队列初始化: 最大worker数 = {MAX_CONCURRENT_WORKERS}, 队列容量 = 100")


# ========== Screener定时任务 ==========
async def scheduled_screener_job():
    """
    定时运行Screener数据收集任务
    在纽约时间 9:00 和 13:00 自动运行
    """
    try:
        logger.info("=" * 70)
        logger.info("⏰ Scheduled Screener Job Started")
        logger.info("=" * 70)
        
        # 动态导入避免启动时依赖
        from screener_batch_runner import ScreenerBatchRunner
        
        # 运行所有启用的screeners
        runner = ScreenerBatchRunner(config_path='screener_config.json')
        results = await runner.run_all_enabled(send_discord=True)
        
        # 统计结果
        successful = sum(1 for r in results if r['success'])
        failed = len(results) - successful
        
        logger.info("=" * 70)
        logger.info(f"✅ Scheduled Screener Job Completed")
        logger.info(f"   Total: {len(results)} screeners")
        logger.info(f"   ✅ Successful: {successful}")
        logger.info(f"   ❌ Failed: {failed}")
        logger.info("=" * 70)
        
    except Exception as e:
        logger.error(f"❌ Scheduled screener job failed: {e}", exc_info=True)


def get_db_connection():
    """获取数据库连接"""
    return psycopg2.connect(DATABASE_URL)


def clean_nan_values(obj):
    """
    递归清理JSON中的NaN、Infinity等非法值
    将它们替换为null，确保可以正确序列化到PostgreSQL
    """
    import math
    
    if isinstance(obj, dict):
        return {k: clean_nan_values(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_nan_values(item) for item in obj]
    elif isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return None
    return obj


def convert_db_record_to_json(record):
    """
    将数据库记录转换为可JSON序列化的字典
    处理Decimal、datetime等PostgreSQL特殊类型
    """
    from decimal import Decimal
    from datetime import datetime, date
    
    if record is None:
        return None
    
    result = dict(record)
    
    for key, value in result.items():
        # 转换Decimal为float
        if isinstance(value, Decimal):
            result[key] = float(value)
        # 转换datetime为ISO格式字符串
        elif isinstance(value, (datetime, date)):
            result[key] = value.isoformat()
    
    return result


@app.post("/webhook/signal")
@limiter.limit("100/minute")
async def receive_signal(request: Request):
    """
    接收TradingView webhook信号（纯异步架构）
    """
    body_bytes = None
    try:
        # 先获取原始body用于调试
        body_bytes = await request.body()
        body_str = body_bytes.decode('utf-8')
        
        # 记录原始请求（前200字符）
        logger.info(f"📥 收到webhook请求 (前200字符): {body_str[:200]}")
        
        # 🔒 关键修复：清理JavaScript特有的非法JSON值（NaN, Infinity, -Infinity）
        # TradingView可能发送这些JavaScript特有的值，但JSON标准不支持
        import re
        
        # 🔧 Step 1: 修复 TradingView Alert Message 中的 price{number} 格式
        # 例如: "stopPrice": price436 → "stopPrice": 436
        # 例如: "limitPrice": price373 → "limitPrice": 373
        body_str_cleaned = re.sub(r':\s*price(\d+)', r': \1', body_str)
        
        # 🔧 Step 2: 清理JavaScript特有的非法JSON值
        # 使用正则表达式全面清理所有变体（包括有无空格的情况）
        body_str_cleaned = re.sub(r':\s*NaN\b', ': null', body_str_cleaned)  # : NaN 或 :NaN
        body_str_cleaned = re.sub(r':\s*Infinity\b', ': null', body_str_cleaned)  # : Infinity
        body_str_cleaned = re.sub(r':\s*-Infinity\b', ': null', body_str_cleaned)  # : -Infinity
        
        # 清理数组中的情况：[NaN] 或 [NaN, 123]
        body_str_cleaned = re.sub(r',\s*NaN\b', ', null', body_str_cleaned)
        body_str_cleaned = re.sub(r',\s*Infinity\b', ', null', body_str_cleaned)
        body_str_cleaned = re.sub(r',\s*-Infinity\b', ', null', body_str_cleaned)
        body_str_cleaned = re.sub(r'\[\s*NaN\b', '[null', body_str_cleaned)
        body_str_cleaned = re.sub(r'\[\s*Infinity\b', '[null', body_str_cleaned)
        body_str_cleaned = re.sub(r'\[\s*-Infinity\b', '[null', body_str_cleaned)
        
        # 尝试解析JSON
        try:
            payload = json.loads(body_str_cleaned)
            # 再次清理可能遗漏的NaN值
            payload = clean_nan_values(payload)
        except json.JSONDecodeError as json_err:
            # JSON解析失败，记录详细错误
            logger.error(f"❌ JSON解析失败: {json_err}")
            logger.error(f"❌ 错误位置: line {json_err.lineno}, column {json_err.colno}")
            logger.error(f"❌ 原始body (前500字符): {body_str[:500]}")
            logger.error(f"❌ 错误附近内容: ...{body_str[max(0, json_err.pos-50):json_err.pos+50]}...")
            
            return JSONResponse({
                "status": "error",
                "message": f"Invalid JSON format: {str(json_err)}",
                "error_position": f"line {json_err.lineno}, column {json_err.colno}",
                "body_preview": body_str[:200]
            }, status_code=400)
        
        extras = payload.get('extras', {})
        timeframe = payload.get('timeframe') or extras.get('timeframe', '1h')
        indicator = payload.get('indicator') or extras.get('indicator', '')
        price = payload.get('price') or extras.get('referencePrice')
        
        logger.info(f"📥 收到信号: {payload.get('ticker')} {timeframe} {payload.get('action')}")
        
        # 再次确保payload完全清理（用于存储到PostgreSQL JSONB）
        # 因为JSONB不接受NaN值
        payload_for_db = clean_nan_values(payload)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO signal_events (
                ticker, action, timeframe, price, indicator, timestamp, raw_data, status
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        """, (
            payload.get('ticker'),
            payload.get('action'),
            timeframe,
            price,
            indicator,
            payload.get('timestamp', datetime.now().isoformat()),
            Json(payload_for_db),  # 使用清理后的payload
            'pending'
        ))
        
        signal_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"✅ 信号已保存到数据库: ID={signal_id}, Ticker={payload.get('ticker')}")
        
        # ========== 使用异步队列替代线程池 ==========
        await signal_queue.put(signal_id)
        queue_size = signal_queue.qsize()
        logger.info(f"🚀 信号 {signal_id} 已加入异步队列 (当前队列长度: {queue_size})")
        
        return JSONResponse({
            "status": "success",
            "message": "Signal received and queued for processing",
            "signal_id": signal_id,
            "queue_size": queue_size
        })
        
    except Exception as e:
        logger.error(f"❌ 处理webhook请求失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


async def signal_worker(worker_id: int):
    """
    异步信号处理worker（在主event loop中运行，无需ThreadPoolExecutor）
    
    Args:
        worker_id: Worker编号（用于日志标识）
    """
    logger.info(f"🟢 [Worker-{worker_id}] 启动")
    
    while True:
        try:
            # 从队列获取信号ID
            signal_id = await signal_queue.get()
            logger.info(f"🟢 [Worker-{worker_id}] 开始处理信号 {signal_id}")
            
            try:
                # 从数据库读取信号数据
                conn = get_db_connection()
                cursor = conn.cursor(cursor_factory=RealDictCursor)
                
                cursor.execute("SELECT * FROM signal_events WHERE id = %s", (signal_id,))
                signal_record = cursor.fetchone()
                
                cursor.close()
                conn.close()
                
                if not signal_record:
                    logger.error(f"❌ [Worker-{worker_id}] 信号 {signal_id} 不存在")
                    continue
                
                signal_data = dict(signal_record.get('raw_data', {}))
                
                # 直接在主event loop中异步处理（不创建新loop！）
                processor = SignalProcessor()
                await processor.process_signal(signal_id, signal_data)
                
                logger.info(f"✅ [Worker-{worker_id}] 信号 {signal_id} 处理完成")
                
            except Exception as e:
                logger.error(f"❌ [Worker-{worker_id}] 处理信号 {signal_id} 失败: {e}", exc_info=True)
            
            finally:
                # 标记任务完成
                signal_queue.task_done()
                
        except Exception as e:
            logger.error(f"❌ [Worker-{worker_id}] Worker异常: {e}", exc_info=True)
            await asyncio.sleep(1)  # 避免错误循环


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """首页 - 重定向到信号列表"""
    return templates.TemplateResponse("signals.html", {"request": request})


@app.get("/rating-rules", response_class=HTMLResponse)
async def rating_rules_page(request: Request):
    """ABC评级规则说明页面"""
    return templates.TemplateResponse("rating_rules.html", {"request": request})


@app.get("/rules", response_class=HTMLResponse)
async def rules_page(request: Request):
    """HTF过滤规则管理页面"""
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    cursor.execute("""
        SELECT * FROM filter_rules 
        ORDER BY priority ASC, created_at DESC
    """)
    rules = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return templates.TemplateResponse("rules.html", {
        "request": request,
        "rules": rules
    })


@app.post("/rules/add")
async def add_rule(
    name: str = Form(...),
    description: str = Form(""),
    direction: str = Form(...),
    conditions: str = Form(...),
    priority: int = Form(100),
    result: str = Form(...),
    is_active: bool = Form(True)
):
    """添加新规则"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        conditions_data = json.loads(conditions)
        
        cursor.execute("""
            INSERT INTO filter_rules (name, description, direction, conditions, priority, result, is_active)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        """, (name, description, direction, Json(conditions_data), priority, result, is_active))
        
        rule_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"✅ 新规则已创建: ID={rule_id}, Name={name}")
        
        return JSONResponse({"status": "success", "rule_id": rule_id})
        
    except Exception as e:
        logger.error(f"❌ 创建规则失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/rules/{rule_id}/toggle")
async def toggle_rule(rule_id: int):
    """启用/禁用规则"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE filter_rules 
            SET is_active = NOT is_active 
            WHERE id = %s
            RETURNING is_active
        """, (rule_id,))
        
        is_active = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        conn.close()
        
        return JSONResponse({"status": "success", "is_active": is_active})
        
    except Exception as e:
        logger.error(f"❌ 切换规则状态失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/rules/{rule_id}")
async def get_rule_detail(rule_id: int):
    """获取规则详情（API）"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        cursor.execute("SELECT * FROM filter_rules WHERE id = %s", (rule_id,))
        rule = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if not rule:
            raise HTTPException(status_code=404, detail="Rule not found")
        
        if rule.get('created_at'):
            rule['created_at'] = rule['created_at'].isoformat()
        if rule.get('updated_at') and rule['updated_at']:
            rule['updated_at'] = rule['updated_at'].isoformat()
        
        return JSONResponse(dict(rule))
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ 获取规则详情失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/rules/{rule_id}")
async def update_rule(
    rule_id: int,
    name: str = Form(...),
    description: str = Form(""),
    direction: str = Form(...),
    conditions: str = Form(...),
    priority: int = Form(100),
    result: str = Form(...),
    is_active: bool = Form(True)
):
    """更新规则"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        conditions_data = json.loads(conditions)
        
        cursor.execute("""
            UPDATE filter_rules 
            SET name = %s, description = %s, direction = %s, 
                conditions = %s, priority = %s, result = %s, is_active = %s
            WHERE id = %s
            RETURNING id
        """, (name, description, direction, Json(conditions_data), priority, result, is_active, rule_id))
        
        updated_id = cursor.fetchone()
        if not updated_id:
            raise HTTPException(status_code=404, detail="Rule not found")
            
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"✅ 规则已更新: ID={rule_id}, Name={name}")
        
        return JSONResponse({"status": "success", "rule_id": rule_id})
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ 更新规则失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/rules/{rule_id}")
async def delete_rule(rule_id: int):
    """删除规则"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM filter_rules WHERE id = %s", (rule_id,))
        conn.commit()
        cursor.close()
        conn.close()
        
        return JSONResponse({"status": "success"})
        
    except Exception as e:
        logger.error(f"❌ 删除规则失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/webhook-logs", response_class=HTMLResponse)
async def webhook_logs_page(request: Request, limit: int = 50):
    """Webhook实时日志查看页面 - 显示最近收到的信号和Discord发送状态"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        # 获取最近的信号（包含原始payload和处理状态）
        cursor.execute("""
            SELECT 
                id,
                ticker,
                action,
                timeframe,
                price,
                indicator,
                status,
                final_decision,
                decision_reason,
                raw_data,
                created_at,
                updated_at,
                TO_CHAR(created_at, 'MM-DD HH24:MI:SS') as created_time
            FROM signal_events
            ORDER BY created_at DESC
            LIMIT %s
        """, (limit,))
        
        signals = cursor.fetchall()
        
        # 获取Discord webhook配置数量
        cursor.execute("SELECT COUNT(*) FROM discord_dm_targets WHERE is_active = true")
        webhook_count = cursor.fetchone()['count']
        
        cursor.close()
        conn.close()
        
        return templates.TemplateResponse("webhook_logs.html", {
            "request": request,
            "signals": signals,
            "webhook_count": webhook_count,
            "limit": limit
        })
        
    except Exception as e:
        logger.error(f"❌ 获取webhook日志失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/discord-logs", response_class=HTMLResponse)
async def discord_logs_page(request: Request, limit: int = 100):
    """Discord发送日志查看页面 - 显示Discord通知发送历史"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        # 获取最近的Discord发送日志（关联信号信息）
        cursor.execute("""
            SELECT 
                l.id,
                l.signal_id,
                s.ticker,
                s.action,
                s.timeframe,
                s.final_decision,
                l.webhook_name,
                l.status_code,
                l.success,
                l.error_message,
                l.payload,
                l.created_at,
                TO_CHAR(l.created_at, 'MM-DD HH24:MI:SS') as created_time
            FROM discord_notification_logs l
            LEFT JOIN signal_events s ON l.signal_id = s.id
            ORDER BY l.created_at DESC
            LIMIT %s
        """, (limit,))
        
        logs = cursor.fetchall()
        
        # 统计信息
        cursor.execute("""
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN success THEN 1 ELSE 0 END) as success_count,
                SUM(CASE WHEN NOT success THEN 1 ELSE 0 END) as failure_count
            FROM discord_notification_logs
            WHERE created_at > NOW() - INTERVAL '24 hours'
        """)
        stats = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        # 转换为可JSON序列化的格式
        logs_list = []
        for log in logs:
            log_dict = convert_db_record_to_json(log)
            logs_list.append(log_dict)
        
        stats_dict = convert_db_record_to_json(stats) if stats else {'total': 0, 'success_count': 0, 'failure_count': 0}
        
        return templates.TemplateResponse("discord_logs.html", {
            "request": request,
            "logs": logs_list,
            "stats": stats_dict,
            "limit": limit
        })
        
    except Exception as e:
        logger.error(f"❌ 获取Discord日志失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/signals", response_class=HTMLResponse)
async def signals_page(request: Request, page: int = 1, status: str = None):
    """信号处理列表页面"""
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    per_page = 50
    offset = (page - 1) * per_page
    
    where_clause = ""
    params = []
    if status:
        where_clause = "WHERE status = %s"
        params.append(status)
    
    cursor.execute(f"SELECT COUNT(*) as total FROM signal_events {where_clause}", params)
    total = cursor.fetchone()['total']
    
    cursor.execute(f"""
        SELECT * FROM signal_events 
        {where_clause}
        ORDER BY created_at DESC 
        LIMIT %s OFFSET %s
    """, params + [per_page, offset])
    
    signals = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    total_pages = (total + per_page - 1) // per_page
    
    return templates.TemplateResponse("signals.html", {
        "request": request,
        "signals": signals,
        "page": page,
        "total_pages": total_pages,
        "total": total,
        "status_filter": status
    })


@app.get("/api/signals/{signal_id}")
async def get_signal_detail(signal_id: int):
    """获取信号详情（API）"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        cursor.execute("SELECT * FROM signal_events WHERE id = %s", (signal_id,))
        signal = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if not signal:
            raise HTTPException(status_code=404, detail="Signal not found")
        
        # 使用通用转换函数处理所有特殊类型
        signal_dict = convert_db_record_to_json(signal)
        
        return JSONResponse(signal_dict)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ 获取信号详情失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/test-collection", response_class=HTMLResponse)
async def test_collection_page(request: Request):
    """数据采集测试页面"""
    with open('chart_urls.json', 'r') as f:
        chart_config = json.load(f)
    
    return templates.TemplateResponse("test_collection.html", {
        "request": request,
        "chart_urls": chart_config.get('urls', [])
    })


@app.post("/api/test-collection")
async def test_collection_api(request: Request):
    """
    测试TradingView数据采集
    用于验证会话和Chart URL是否可用
    """
    import subprocess
    import time
    
    try:
        payload = await request.json()
        symbol = payload.get('symbol', '').strip()
        timeframe = payload.get('timeframe', '15')
        chart_url = payload.get('chart_url', '').strip()
        indicator_filter = payload.get('indicator_filter', '').strip()
        
        if not symbol or not chart_url:
            return JSONResponse({
                "success": False,
                "error": "股票代码和Chart URL不能为空"
            })
        
        logger.info(f"🧪 测试数据采集: {symbol} @ {timeframe}分钟, URL: {chart_url}, 指标过滤: {indicator_filter or '(所有指标)'}")
        
        session_id = os.getenv('TRADINGVIEW_SESSION_ID', '')
        sessionid_sign = os.getenv('TRADINGVIEW_SESSIONID_SIGN', '')
        
        if not session_id or not sessionid_sign:
            return JSONResponse({
                "success": False,
                "error": "TradingView会话凭证未配置，请检查环境变量 TRADINGVIEW_SESSION_ID 和 TRADINGVIEW_SESSIONID_SIGN"
            })
        
        chart_id = chart_url.split('/')[-2] if '/' in chart_url else chart_url
        
        start_time = time.time()
        
        cmd = [
            'node',
            'tradingview_scraper.js',
            session_id,
            symbol,
            str(timeframe),
            chart_id,
            '15',
            indicator_filter
        ]
        
        logger.info(f"📡 执行采集命令: node tradingview_scraper.js {symbol} {timeframe} {chart_id} (过滤: {indicator_filter or '无'})")
        
        # ========== 使用异步subprocess避免阻塞event loop ==========
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=os.getcwd()
            )
            
            stdout_bytes, stderr_bytes = await asyncio.wait_for(
                process.communicate(),
                timeout=90
            )
            
            returncode = process.returncode
            stdout_str = stdout_bytes.decode('utf-8')
            stderr_str = stderr_bytes.decode('utf-8')
            
        except asyncio.TimeoutError:
            logger.error("❌ 数据采集超时（90秒）")
            return JSONResponse({
                "success": False,
                "error": "采集超时，请检查网络连接或TradingView会话"
            })
        
        elapsed = time.time() - start_time
        
        if returncode != 0:
            error_msg = stderr_str.strip() if stderr_str else "未知错误"
            logger.error(f"❌ 数据采集失败: {error_msg}")
            return JSONResponse({
                "success": False,
                "error": f"采集失败: {error_msg}",
                "elapsed": elapsed
            })
        
        try:
            output_lines = stdout_str.strip().split('\n')
            last_line = output_lines[-1] if output_lines else '{}'
            data = json.loads(last_line)
            
            # 计算总plot数量
            total_plots = 0
            if 'studies' in data:
                for study in data['studies']:
                    if 'plots' in study:
                        total_plots += len(study['plots'])
            
            logger.info(f"✅ 数据采集成功: {len(data.get('studies', []))} 个指标, {total_plots} 个plot, 耗时 {elapsed:.2f}秒")
            
            return JSONResponse({
                "success": True,
                "data": data,
                "elapsed": elapsed,
                "indicator_count": len(data.get('studies', [])),
                "plot_count": total_plots
            })
            
        except json.JSONDecodeError as e:
            logger.error(f"❌ 解析采集结果失败: {e}")
            return JSONResponse({
                "success": False,
                "error": f"数据解析失败: {str(e)}",
                "elapsed": elapsed
            })
        
    except Exception as e:
        logger.error(f"❌ 测试采集失败: {e}")
        return JSONResponse({
            "success": False,
            "error": str(e)
        })


@app.get("/manual-test", response_class=HTMLResponse)
async def manual_test_page(request: Request):
    """手动信号模拟测试页面"""
    return templates.TemplateResponse("manual_test.html", {
        "request": request
    })


@app.post("/api/manual-test")
async def manual_test_api(request: Request):
    """
    手动信号模拟测试API
    模拟完整的信号过滤流程并返回结果
    """
    import time
    
    try:
        payload = await request.json()
        ticker = payload.get('ticker', '').strip().upper()
        action = payload.get('action', 'long').lower()
        reference_price = payload.get('reference_price', 0)
        timeframe = payload.get('timeframe', '15')
        indicator_filter = payload.get('indicator_filter', '@TDindicator ABAD').strip()
        
        if not ticker or not reference_price:
            return JSONResponse({
                "success": False,
                "error": "股票代码和参考价格不能为空"
            })
        
        logger.info(f"🎯 手动测试信号: {ticker} {action} @ ${reference_price}, 时间框架: {timeframe}分钟")
        
        # 构造模拟信号数据
        signal_data = {
            'ticker': ticker,
            'action': action,
            'direction': action,
            'timeframe': timeframe,
            'price': reference_price,
            'referencePrice': reference_price,
            'indicator': '@TDindicator ABAD',
            'timestamp': datetime.now().isoformat()
        }
        
        start_time = time.time()
        
        # 使用SignalProcessor处理信号（但不保存到数据库，不转发）
        processor = SignalProcessor()
        
        result_data = {
            'symbol': ticker,
            'action': action,
            'reference_price': reference_price,
            'timeframe': timeframe,
            'final_decision': 'UNKNOWN',
            'will_forward': False,
            'total_time': 0
        }
        
        # 第一层：预过滤
        logger.info("🔍 第一层：预过滤")
        pre_filter_decision, pre_filter_reason, pre_filter_analysis = pre_filter_signal(signal_data)
        
        result_data['pre_filter'] = {
            'decision': pre_filter_decision.name,
            'reason': pre_filter_reason,
            'analysis': pre_filter_analysis
        }
        
        if pre_filter_decision == PreFilterDecision.REJECT:
            result_data['final_decision'] = 'REJECT'
            result_data['will_forward'] = False
            result_data['total_time'] = round(time.time() - start_time, 2)
            
            return JSONResponse({
                "success": True,
                "data": result_data
            })
        
        # 第二层：ABC评分（当前级别）
        logger.info("⭐ 第二层：ABC评分")
        
        # 从股票池获取交易所
        pool_exchange = processor._get_exchange_from_pool(ticker)
        webhook_exchange = signal_data.get('exchange', '')
        
        if ':' in ticker:
            full_symbol = ticker
        elif pool_exchange:
            full_symbol = f"{pool_exchange}:{ticker}"
        elif webhook_exchange:
            full_symbol = f"{webhook_exchange}:{ticker}"
        else:
            full_symbol = f"NASDAQ:{ticker}"
        
        logger.info(f"📊 使用symbol: {full_symbol}")
        
        # 获取HTF时间框架
        higher_timeframe = processor.timeframe_mapper.get_higher_timeframe(timeframe)
        
        # ========== 并发采集两个时间框架数据 ==========
        logger.info("🚀 开始并发采集两个时间框架数据")
        logger.info(f"📊 当前级别: {timeframe} 分钟 | HTF: {higher_timeframe} 分钟")
        logger.info("⏱️ 预计耗时: 20-25秒（并发模式）")
        
        collection_start = time.time()
        
        # 创建两个并发任务
        current_task = asyncio.create_task(
            processor._collect_htf_data(full_symbol, timeframe),
            name=f"current_tf_manual"
        )
        htf_task = asyncio.create_task(
            processor._collect_htf_data(full_symbol, higher_timeframe),
            name=f"htf_manual"
        )
        
        # 等待两个都完成（或失败）
        results = await asyncio.gather(
            current_task,
            htf_task,
            return_exceptions=True
        )
        
        collection_time = round(time.time() - collection_start, 2)
        logger.info(f"⏱️ 并发采集总耗时: {collection_time}秒")
        
        # 提取结果并处理异常
        source_data_raw = results[0]
        htf_data_raw = results[1]
        
        # 检查是否为异常并转换为None
        current_is_exception = isinstance(source_data_raw, Exception)
        htf_is_exception = isinstance(htf_data_raw, Exception)
        
        # 清理数据：如果是异常则转为None
        source_data = None if current_is_exception else source_data_raw
        htf_data = None if htf_is_exception else htf_data_raw
        
        # 检查是否成功（非None且非异常）- 空字典{}也是有效数据
        current_success = (source_data is not None) and not current_is_exception
        htf_success = (htf_data is not None) and not htf_is_exception
        
        # 记录详细结果
        logger.info(f"📊 采集结果汇总:")
        logger.info(f"   当前级别({timeframe}分钟): {'✅成功' if current_success else '❌失败'}")
        if current_is_exception:
            logger.error(f"   当前级别异常: {source_data_raw}")
        logger.info(f"   HTF({higher_timeframe}分钟): {'✅成功' if htf_success else '❌失败'}")
        if htf_is_exception:
            logger.error(f"   HTF异常: {htf_data_raw}")
        
        # 如果当前级别采集失败，直接返回
        if not current_success:
            result_data['abc_rating'] = {
                'decision': 'ERROR',
                'reason': '当前级别数据采集失败',
                'collection_time': collection_time
            }
            result_data['final_decision'] = 'REJECT'
            result_data['will_forward'] = False
            result_data['total_time'] = round(time.time() - start_time, 2)
            
            return JSONResponse({
                "success": True,
                "data": result_data
            })
        
        # 评估ABC评分
        logger.info("⭐ 评估ABC评分")
        intelligent_filter = processor.intelligent_filter
        is_passed, abc_grade, abc_reason = intelligent_filter.filter_signal(
            direction=action,
            indicator_data=source_data,
            reference_price=reference_price
        )
        
        # 解析评级和决策
        if abc_grade in ['A+', 'A']:
            abc_decision = 'STRONGPASS'
            a_count = 2
            b_count = 0
            c_count = 0
        elif abc_grade == 'B':
            abc_decision = 'PASS'
            a_count = 0
            b_count = 2
            c_count = 0
        else:  # C
            abc_decision = 'REJECT'
            a_count = 0
            b_count = 0
            c_count = 2
        
        abc_analysis = {
            'a_count': a_count,
            'b_count': b_count,
            'c_count': c_count
        }
        
        result_data['abc_rating'] = {
            'decision': abc_decision,
            'reason': abc_reason,
            'a_count': abc_analysis.get('a_count', 0),
            'b_count': abc_analysis.get('b_count', 0),
            'c_count': abc_analysis.get('c_count', 0),
            'indicator_count': len(source_data) if source_data else 0,
            'plot_count': len(source_data) if source_data else 0,
            'collection_time': collection_time
        }
        
        if abc_decision == 'REJECT':
            result_data['final_decision'] = 'REJECT'
            result_data['will_forward'] = False
            result_data['total_time'] = round(time.time() - start_time, 2)
            
            return JSONResponse({
                "success": True,
                "data": result_data
            })
        
        # 第三层：HTF方向验证（使用并发采集的结果）
        logger.info("🔍 第三层：HTF方向验证（使用并发采集的结果）")
        
        if not htf_success:
            result_data['htf_filter'] = {
                'decision': 'ERROR',
                'reason': 'HTF数据采集失败',
                'htf_timeframe': higher_timeframe,
                'collection_time': collection_time
            }
            result_data['final_decision'] = 'REJECT'
            result_data['will_forward'] = False
            result_data['total_time'] = round(time.time() - start_time, 2)
            
            return JSONResponse({
                "success": True,
                "data": result_data
            })
        
        # 评估HTF方向（确保htf_data不是None）
        from trend_filter import filter_signal as evaluate_htf
        htf_result = evaluate_htf(action, htf_data if htf_data else {})
        
        # 提取结果
        htf_decision = htf_result['decision']
        htf_reason = htf_result['reason']
        htf_matched_rule = htf_result.get('matched_rule')  # 匹配的规则名称
        
        # 简单的HTF方向判断逻辑
        htf_direction = 'unknown'
        if htf_data and isinstance(htf_data, dict):
            tsi = htf_data.get('TSI', 0)
            if tsi > 0:
                htf_direction = 'long'
            elif tsi < 0:
                htf_direction = 'short'
        
        direction_match = (htf_direction == action)
        
        htf_analysis = {
            'htf_direction': htf_direction,
            'direction_match': direction_match
        }
        
        result_data['htf_filter'] = {
            'decision': htf_decision,
            'reason': htf_reason,
            'matched_rule': htf_matched_rule,  # 匹配的规则名称
            'htf_timeframe': higher_timeframe,
            'htf_direction': htf_analysis.get('htf_direction', 'unknown'),
            'signal_direction': action,
            'direction_match': htf_analysis.get('direction_match', False),
            'collection_time': collection_time
        }
        
        # ========== 最终决策（与Webhook逻辑100%一致） ==========
        # 三条核心规则：
        # 1. HTF通过（PASS/STRONGPASS） → 转发
        #    - HTF=STRONGPASS且ABC=A+ → 最终决策=STRONGPASS
        #    - HTF=STRONGPASS但ABC≠A+ → 最终决策=PASS
        #    - HTF=PASS → 最终决策=PASS
        # 
        # 2. HTF拒绝 + A/A+级 → ✅仍然转发（标记HTF不一致）
        #    - A/A+级信号质量高，即使HTF方向不一致也转发
        #    - 最终决策=PASS_WITH_HTF_MISMATCH
        # 
        # 3. HTF拒绝 + B/C级 → ❌拒绝不转发
        #    - B级：信号质量一般，HTF拒绝则放弃
        #    - C级：信号质量较差，HTF拒绝则拒绝
        #    - 最终决策=REJECT
        # ========================================================
        should_forward = False
        htf_mismatch = False
        
        # 标准化HTF决策为大写（支持大小写不敏感比较）
        htf_decision_upper = htf_decision.upper() if htf_decision else 'REJECT'
        
        if htf_decision_upper in ['PASS', 'STRONGPASS']:
            # 规则1: HTF通过，正常转发
            should_forward = True
            # HTF决策直接决定最终结果（HTF已综合考虑所有因素）
            result_data['final_decision'] = htf_decision_upper
        elif abc_grade in ['A', 'A+'] and htf_decision_upper == 'REJECT':
            # 规则2: A/A+级信号，即使HTF reject也转发，但标记HTF不一致
            should_forward = True
            htf_mismatch = True
            result_data['final_decision'] = 'PASS_WITH_HTF_MISMATCH'
            result_data['htf_filter']['htf_mismatch'] = True
            logger.info(f"⚠️ A/A+级信号HTF方向不一致，但仍转发")
            logger.info(f"📊 当前级别评级: {abc_grade}, HTF决策: {htf_decision_upper}")
        else:
            # 规则3: 其他情况（B/C级+HTF拒绝）→ 拒绝不转发
            result_data['final_decision'] = 'REJECT'
            should_forward = False
            logger.info(f"❌ {abc_grade}级信号HTF方向不一致，拒绝转发")
        
        result_data['will_forward'] = should_forward
        
        result_data['total_time'] = round(time.time() - start_time, 2)
        
        logger.info(f"✅ 测试完成: {result_data['final_decision']}, 耗时: {result_data['total_time']}s")
        
        return JSONResponse({
            "success": True,
            "data": result_data
        })
        
    except Exception as e:
        logger.error(f"❌ 手动测试失败: {e}", exc_info=True)
        return JSONResponse({
            "success": False,
            "error": f"测试失败: {str(e)}"
        })


@app.post("/api/multi-timeframe-test")
async def multi_timeframe_test_api(request: Request):
    """
    多级别综合分析API
    一次性采集5个时间框架(5min,15min,1h,4h,D)的数据
    每个级别进行ABC自我评级
    除日线外，其余4个级别进行HTF验证
    """
    import time
    
    try:
        payload = await request.json()
        ticker = payload.get('ticker', '').strip().upper()
        action = payload.get('action', 'long').lower()
        reference_price = payload.get('reference_price', 0)
        
        if not ticker or not reference_price:
            return JSONResponse({
                "success": False,
                "error": "股票代码和参考价格不能为空"
            })
        
        logger.info("=" * 80)
        logger.info(f"🎯 多级别分析: {ticker} {action} @ ${reference_price}")
        logger.info("=" * 80)
        
        # 定义5个时间框架及其HTF对应关系
        timeframes = [
            {'current': '5', 'htf': '15', 'name': '5分钟'},
            {'current': '15', 'htf': '60', 'name': '15分钟'},
            {'current': '60', 'htf': '240', 'name': '1小时'},
            {'current': '240', 'htf': 'D', 'name': '4小时'},
            {'current': 'D', 'htf': None, 'name': '日线'}
        ]
        
        processor = SignalProcessor()
        
        # 获取完整symbol
        pool_exchange = processor._get_exchange_from_pool(ticker)
        if ':' in ticker:
            full_symbol = ticker
        elif pool_exchange:
            full_symbol = f"{pool_exchange}:{ticker}"
        else:
            full_symbol = f"NASDAQ:{ticker}"
        
        logger.info(f"📊 使用symbol: {full_symbol}")
        
        # 步骤1：并发采集5个时间框架数据（HTF直接复用）
        logger.info("=" * 80)
        logger.info("🚀 步骤1/3: 并发采集5个时间框架（HTF数据复用，避免重复采集）")
        logger.info("=" * 80)
        
        collection_start = time.time()
        
        # 只采集5个current时间框架（HTF将直接复用）
        tasks = []
        timeframe_list = ['5', '15', '60', '240', 'D']
        
        for tf in timeframe_list:
            task = asyncio.create_task(
                processor._collect_htf_data(full_symbol, tf),
                name=f"current_{tf}"
            )
            tasks.append(task)
        
        logger.info(f"📊 启动 {len(tasks)} 个并发采集任务（5个时间框架）...")
        logger.info("⏱️ 预计耗时: 12-15秒（并发模式，无重复采集）")
        
        # 等待所有任务完成
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        collection_time = round(time.time() - collection_start, 2)
        logger.info(f"✅ 数据采集完成，耗时: {collection_time}秒")
        
        # 整理采集结果到data_cache
        data_cache = {}
        for idx, result in enumerate(results):
            tf = timeframe_list[idx]
            key = f"current_{tf}"
            
            if isinstance(result, Exception):
                logger.error(f"❌ {key} 采集失败: {result}")
                data_cache[key] = None
            else:
                data_cache[key] = result
                indicator_count = len(result) if result else 0
                logger.info(f"   ✅ {key}: {indicator_count}个指标")
        
        # HTF数据复用映射（5分钟用15分钟，15分钟用1小时，...）
        htf_mapping = {
            '5': '15',    # 5分钟的HTF是15分钟
            '15': '60',   # 15分钟的HTF是1小时
            '60': '240',  # 1小时的HTF是4小时
            '240': 'D',   # 4小时的HTF是日线
        }
        
        # 复用已采集的数据作为HTF数据
        for current_tf, htf_tf in htf_mapping.items():
            htf_key = f"htf_{htf_tf}"
            current_key = f"current_{htf_tf}"
            
            if current_key in data_cache:
                data_cache[htf_key] = data_cache[current_key]
                logger.info(f"   🔄 HTF复用: {current_tf}分钟的HTF使用{htf_tf}时间框架数据")
        
        # 步骤2：对每个级别进行ABC评分和HTF验证
        logger.info("=" * 80)
        logger.info("⭐ 步骤2/3: 各级别ABC评分 + HTF验证")
        logger.info("=" * 80)
        
        analysis_results = []
        intelligent_filter = processor.intelligent_filter
        
        for tf_config in timeframes:
            current_tf = tf_config['current']
            htf_tf = tf_config['htf']
            tf_name = tf_config['name']
            
            logger.info(f"\n📊 分析 {tf_name} 级别...")
            
            result = {
                'timeframe': current_tf,
                'timeframe_name': tf_name,
                'htf_timeframe': htf_tf,
                'abc_rating': None,
                'htf_filter': None,
                'final_decision': 'ERROR',
                'error': None
            }
            
            # 获取当前级别数据
            current_data = data_cache.get(f"current_{current_tf}")
            
            if not current_data:
                result['error'] = f"{tf_name}数据采集失败"
                result['final_decision'] = 'ERROR'
                analysis_results.append(result)
                logger.error(f"   ❌ {result['error']}")
                continue
            
            # ABC评分
            is_passed, abc_grade, abc_reason = intelligent_filter.filter_signal(
                direction=action,
                indicator_data=current_data,
                reference_price=reference_price
            )
            
            result['abc_rating'] = {
                'grade': abc_grade,
                'reason': abc_reason,
                'indicator_count': len(current_data)
            }
            
            logger.info(f"   ⭐ ABC评级: {abc_grade}")
            
            # HTF验证（除了日线）
            if htf_tf:
                htf_data = data_cache.get(f"htf_{htf_tf}")
                
                if not htf_data:
                    result['htf_filter'] = {
                        'decision': 'ERROR',
                        'reason': f'HTF({htf_tf})数据采集失败'
                    }
                    result['final_decision'] = 'REJECT'
                    logger.error(f"   ❌ HTF数据采集失败")
                else:
                    # 使用trend_filter进行HTF验证
                    from trend_filter import filter_signal as evaluate_htf
                    htf_result = evaluate_htf(action, htf_data)
                    
                    result['htf_filter'] = {
                        'decision': htf_result['decision'],
                        'reason': htf_result['reason'],
                        'matched_rule': htf_result.get('matched_rule'),  # 匹配的规则名称
                        'htf_timeframe_name': f"{htf_tf}分钟" if htf_tf != 'D' else '日线'
                    }
                    
                    logger.info(f"   🔍 HTF验证: {htf_result['decision']}")
                    
                    # 最终决策
                    if htf_result['decision'] == 'REJECT':
                        result['final_decision'] = 'REJECT'
                    elif abc_grade in ['A+', 'A']:
                        result['final_decision'] = 'STRONGPASS'
                    else:
                        result['final_decision'] = 'PASS'
            else:
                # 日线没有HTF验证
                result['htf_filter'] = {
                    'decision': 'N/A',
                    'reason': '日线级别无需HTF验证'
                }
                
                if abc_grade in ['A+', 'A']:
                    result['final_decision'] = 'STRONGPASS'
                elif abc_grade == 'B':
                    result['final_decision'] = 'PASS'
                else:
                    result['final_decision'] = 'REJECT'
            
            analysis_results.append(result)
            logger.info(f"   ✅ 最终决策: {result['final_decision']}")
        
        # 步骤3：汇总统计
        logger.info("=" * 80)
        logger.info("📊 步骤3/3: 结果汇总")
        logger.info("=" * 80)
        
        total_time = round(time.time() - collection_start, 2)
        
        # 统计各类决策（PASS_WITH_HTF_MISMATCH算作pass_count）
        summary = {
            'total_timeframes': 5,
            'strongpass_count': sum(1 for r in analysis_results if r['final_decision'] == 'STRONGPASS'),
            'pass_count': sum(1 for r in analysis_results if r['final_decision'] in ['PASS', 'PASS_WITH_HTF_MISMATCH']),
            'reject_count': sum(1 for r in analysis_results if r['final_decision'] == 'REJECT'),
            'error_count': sum(1 for r in analysis_results if r['final_decision'] == 'ERROR')
        }
        
        logger.info(f"✅ 强力通过: {summary['strongpass_count']}/{summary['total_timeframes']}")
        logger.info(f"✅ 通过: {summary['pass_count']}/{summary['total_timeframes']}")
        logger.info(f"❌ 拒绝: {summary['reject_count']}/{summary['total_timeframes']}")
        logger.info(f"⚠️ 错误: {summary['error_count']}/{summary['total_timeframes']}")
        logger.info(f"⏱️ 总耗时: {total_time}秒")
        logger.info("=" * 80)
        
        return JSONResponse({
            "success": True,
            "data": {
                'symbol': full_symbol,
                'ticker': ticker,
                'action': action,
                'reference_price': reference_price,
                'collection_time': collection_time,
                'total_time': total_time,
                'summary': summary,
                'timeframe_results': analysis_results
            }
        })
        
    except Exception as e:
        logger.error(f"❌ 多级别测试失败: {e}", exc_info=True)
        return JSONResponse({
            "success": False,
            "error": f"测试失败: {str(e)}"
        })


@app.get("/admin/sync-stock-pool")
async def sync_stock_pool_admin():
    """
    【管理员】同步stock_pool数据到生产数据库
    
    一次性执行脚本，用于将531个股票代码同步到生产环境
    部署到生产后访问此端点即可完成同步
    """
    try:
        from sync_production_stock_pool import sync_stock_pool
        
        logger.info("🔄 开始同步stock_pool数据到生产环境...")
        success = sync_stock_pool()
        
        if success:
            return JSONResponse({
                "success": True,
                "message": "✅ stock_pool数据同步成功！",
                "info": "已同步531个股票代码到生产数据库",
                "next_step": "现在可以重新测试TSM、BA等信号，应该会使用正确的交易所"
            })
        else:
            return JSONResponse(
                status_code=500,
                content={
                    "success": False,
                    "error": "同步失败，请查看日志"
                }
            )
            
    except Exception as e:
        logger.error(f"❌ stock_pool同步失败: {e}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e)
            }
        )


@app.get("/logs")
async def logs_viewer_page(request: Request):
    """日志查看器页面"""
    return templates.TemplateResponse("logs_viewer.html", {"request": request})


@app.get("/api/logs/files")
async def get_log_files():
    """
    获取所有日志文件列表
    生产环境返回内存日志，开发环境返回文件列表
    """
    import glob
    
    # 检测是否在生产环境
    is_production = os.getenv('REPL_DEPLOYMENT', '') != ''
    
    if is_production:
        # 生产环境：返回两个服务的内存日志选项
        from log_collector import get_log_stats
        stats = get_log_stats()
        
        # 获取TradingView Service的日志统计
        microservice_url = os.getenv('TRADINGVIEW_SERVICE_URL', 'http://localhost:3001')
        tv_log_count = 0
        try:
            async with httpx.AsyncClient(timeout=2.0) as client:
                resp = await client.get(f"{microservice_url}/logs?lines=1")
                if resp.status_code == 200:
                    tv_stats = resp.json()
                    tv_log_count = tv_stats.get('total', 0)
        except:
            pass
        
        return {
            "files": [
                {
                    "name": "FastAPI Server - 生产日志",
                    "path": "memory:fastapi",
                    "size": f"~{stats['total']} 条日志",
                    "modified": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                },
                {
                    "name": "TradingView Service - 生产日志",
                    "path": "memory:tradingview",
                    "size": f"~{tv_log_count} 条日志",
                    "modified": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
            ],
            "environment": "production"
        }
    else:
        # 开发环境：返回文件列表
        log_files = []
        log_dir = "/tmp/logs/"
        
        if os.path.exists(log_dir):
            for filepath in sorted(glob.glob(f"{log_dir}*.log"), reverse=True):
                stat = os.stat(filepath)
                size_kb = stat.st_size / 1024
                
                log_files.append({
                    "name": os.path.basename(filepath),
                    "path": filepath,
                    "size": f"{size_kb:.1f} KB",
                    "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                })
        
        return {
            "files": log_files,
            "environment": "development"
        }


@app.get("/api/logs/content")
async def get_log_content(
    file: str = "",
    level: str = "ALL",
    search: str = "",
    lines: int = 500
):
    """
    获取日志文件内容
    自动检测环境：
    - 生产环境：从内存缓冲区读取stdout日志
    - 开发环境：从/tmp/logs/文件读取
    
    参数:
    - file: 日志文件路径（开发环境使用）
    - level: 过滤级别 (ALL/ERROR/WARNING/INFO)
    - search: 搜索关键词
    - lines: 返回最后N行
    """
    try:
        # 检测是否在生产环境
        is_production = os.getenv('REPL_DEPLOYMENT', '') != ''
        
        if is_production:
            # 生产环境：根据file参数选择日志源
            if file == "memory:tradingview":
                # 从TradingView Service获取日志
                microservice_url = os.getenv('TRADINGVIEW_SERVICE_URL', 'http://localhost:3001')
                try:
                    async with httpx.AsyncClient(timeout=10.0) as client:
                        resp = await client.get(
                            f"{microservice_url}/logs",
                            params={"level": level, "search": search, "lines": lines}
                        )
                        if resp.status_code == 200:
                            tv_data = resp.json()
                            logs = tv_data.get('logs', [])
                            
                            # 转换格式为统一的日志格式
                            formatted_logs = []
                            for log in logs:
                                formatted_logs.append(f"{log['timestamp']} - {log['level']} - {log['message']}")
                            
                            # 计算错误和警告数量
                            errors = sum(1 for log in logs if log['level'] == 'ERROR')
                            warnings = sum(1 for log in logs if log['level'] == 'WARN')
                            
                            return {
                                "logs": formatted_logs,
                                "stats": {
                                    "total": tv_data.get('total', 0),
                                    "errors": errors,
                                    "warnings": warnings,
                                    "file_size": "N/A (内存)",
                                    "source": "TradingView Service (生产环境)"
                                }
                            }
                except Exception as e:
                    logger.error(f"无法获取TradingView Service日志: {e}")
                    return {
                        "logs": [f"❌ 无法获取TradingView Service日志: {str(e)}"],
                        "stats": {
                            "total": 0,
                            "errors": 0,
                            "warnings": 0,
                            "file_size": "N/A",
                            "source": "TradingView Service (错误)"
                        }
                    }
            else:
                # 默认从FastAPI Server内存读取
                from log_collector import get_logs, get_log_stats
                
                logs = get_logs(level=level, search=search, lines=lines)
                stats = get_log_stats()
                
                return {
                    "logs": [log['raw'] for log in logs],
                    "stats": {
                        "total": stats['total'],
                        "errors": stats['errors'],
                        "warnings": stats['warnings'],
                        "file_size": "N/A (内存)",
                        "source": "FastAPI Server (生产环境)"
                    }
                }
        else:
            # 开发环境：从文件读取
            if not file or not os.path.exists(file):
                return {
                    "logs": [],
                    "stats": {
                        "total": 0,
                        "errors": 0,
                        "warnings": 0,
                        "file_size": "0 KB",
                        "source": "开发环境 (文件)"
                    }
                }
            
            # 读取文件
            with open(file, 'r', encoding='utf-8') as f:
                all_lines = f.readlines()
            
            # 获取最后N行
            recent_lines = all_lines[-lines:] if len(all_lines) > lines else all_lines
            
            # 过滤级别
            if level != "ALL":
                recent_lines = [line for line in recent_lines if level in line]
            
            # 搜索关键词
            if search:
                recent_lines = [line for line in recent_lines if search.lower() in line.lower()]
            
            # 统计
            error_count = sum(1 for line in recent_lines if 'ERROR' in line)
            warning_count = sum(1 for line in recent_lines if 'WARNING' in line)
            
            file_size_kb = os.path.getsize(file) / 1024
            
            return {
                "logs": [line.rstrip() for line in recent_lines],
                "stats": {
                    "total": len(recent_lines),
                    "errors": error_count,
                    "warnings": warning_count,
                    "file_size": f"{file_size_kb:.1f} KB",
                    "source": "开发环境 (文件)"
                }
            }
        
    except Exception as e:
        logger.error(f"读取日志失败: {e}")
        return {
            "logs": [],
            "stats": {
                "total": 0,
                "errors": 0,
                "warnings": 0,
                "file_size": "0 KB",
                "source": "错误"
            }
        }


@app.get("/api/logs/download")
async def download_log_file(file: str):
    """下载日志文件"""
    from fastapi.responses import FileResponse
    
    if not os.path.exists(file):
        raise HTTPException(status_code=404, detail="日志文件不存在")
    
    return FileResponse(
        path=file,
        filename=os.path.basename(file),
        media_type='text/plain'
    )


@app.get("/health")
async def health_check():
    """健康检查"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        cursor.close()
        conn.close()
        
        return {
            "status": "healthy",
            "database": "connected",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "database": "disconnected",
                "error": str(e)
            }
        )


@app.get("/api/microservice/health")
async def microservice_health_check():
    """
    检查TradingView微服务健康状态
    返回微服务的运行状态和统计信息
    """
    try:
        microservice_url = os.getenv('TRADINGVIEW_SERVICE_URL', 'http://localhost:3001')
        
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f'{microservice_url}/health')
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "status": "online",
                    "microservice": data
                }
            else:
                return {
                    "status": "error",
                    "error": f"HTTP {response.status_code}"
                }
                
    except httpx.TimeoutException:
        return {
            "status": "offline",
            "error": "连接超时（5秒）"
        }
    except httpx.ConnectError:
        return {
            "status": "offline",
            "error": "无法连接到微服务"
        }
    except Exception as e:
        logger.error(f"微服务健康检查失败: {e}")
        return {
            "status": "error",
            "error": str(e)
        }


async def warmup_data_collection():
    """
    智能预热机制 - 定期采集数据保持系统温暖，避免冷启动
    
    策略：
    - 纽约交易时段 (8:30-17:30 ET): 每13分钟预热一次
    - 非交易时段: 每小时预热一次
    - 使用AAPL 15分钟级别数据
    """
    ny_tz = pytz.timezone('America/New_York')
    
    while True:
        try:
            # 获取纽约当前时间
            now_ny = datetime.now(ny_tz)
            current_hour = now_ny.hour
            current_minute = now_ny.minute
            
            # 判断是否在交易时段 (8:30-17:30)
            is_trading_hours = (
                (current_hour == 8 and current_minute >= 30) or
                (9 <= current_hour < 17) or
                (current_hour == 17 and current_minute < 30)
            )
            
            # 确定下次预热间隔
            if is_trading_hours:
                interval_minutes = 13  # 交易时段：每13分钟
                interval_seconds = interval_minutes * 60
                logger.info(f"🔥 [预热] 交易时段，下次预热间隔: {interval_minutes}分钟")
            else:
                interval_minutes = 60  # 非交易时段：每小时
                interval_seconds = interval_minutes * 60
                logger.info(f"🔥 [预热] 非交易时段，下次预热间隔: {interval_minutes}分钟")
            
            # 执行预热采集
            logger.info(f"🔥 [预热] 开始预热采集 (AAPL 15分钟) - 纽约时间 {now_ny.strftime('%Y-%m-%d %H:%M:%S %Z')}")
            
            try:
                processor = SignalProcessor()
                # 采集AAPL 15分钟数据
                data = await processor._collect_htf_data("NASDAQ:AAPL", "15")
                
                if data:
                    logger.info(f"✅ [预热] 预热成功，采集到 {len(data)} 个指标")
                else:
                    logger.warning(f"⚠️ [预热] 预热采集返回空数据")
                    
            except Exception as e:
                logger.error(f"❌ [预热] 预热采集失败: {e}")
            
            # 等待下次预热
            await asyncio.sleep(interval_seconds)
            
        except Exception as e:
            logger.error(f"❌ [预热] 预热任务异常: {e}")
            # 出错后等待1分钟再重试
            await asyncio.sleep(60)


@app.on_event("startup")
async def startup_event():
    """应用启动时执行"""
    logger.info("=" * 80)
    logger.info("🚀 Webhook Signal Filter System 启动（纯异步架构）")
    logger.info("=" * 80)
    logger.info(f"📊 数据库: {DATABASE_URL[:30]}...")
    logger.info(f"🔧 异步Worker数量: {MAX_CONCURRENT_WORKERS}")
    logger.info(f"📦 信号队列容量: {signal_queue.maxsize}")
    logger.info("=" * 80)
    
    # 启动异步workers
    logger.info(f"🟢 启动 {MAX_CONCURRENT_WORKERS} 个异步workers...")
    for i in range(MAX_CONCURRENT_WORKERS):
        asyncio.create_task(signal_worker(i + 1))
    logger.info(f"✅ {MAX_CONCURRENT_WORKERS} 个异步workers已启动")
    
    # 启动预热任务
    # ⚠️ 已禁用：怀疑定时采集导致Study泄漏
    # logger.info("🔥 启动智能预热任务（交易时段13分钟/次，非交易时段60分钟/次）")
    # asyncio.create_task(warmup_data_collection())
    logger.info("⚠️ AAPL预热任务已禁用（排查Study泄漏）")
    
    # 配置Screener定时任务
    logger.info("⏰ 配置Screener定时任务...")
    
    # 在纽约时间 9:00 运行
    scheduler.add_job(
        scheduled_screener_job,
        trigger=CronTrigger(hour=9, minute=0, timezone='America/New_York'),
        id='screener_morning',
        name='Screener Morning Scan (9:00 AM NY)',
        replace_existing=True
    )
    logger.info("   ✅ 已配置: 每天 9:00 AM (纽约时间)")
    
    # 在纽约时间 13:00 运行
    scheduler.add_job(
        scheduled_screener_job,
        trigger=CronTrigger(hour=13, minute=0, timezone='America/New_York'),
        id='screener_afternoon',
        name='Screener Afternoon Scan (1:00 PM NY)',
        replace_existing=True
    )
    logger.info("   ✅ 已配置: 每天 1:00 PM (纽约时间)")
    
    # 启动调度器
    scheduler.start()
    logger.info("✅ APScheduler已启动，定时任务已激活")
    logger.info("=" * 80)


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时执行"""
    logger.info("🛑 Shutting down Screener scheduler...")
    scheduler.shutdown(wait=False)
    logger.info("✅ Scheduler stopped")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)
