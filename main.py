"""
Webhook信号过滤系统 - FastAPI主应用
包含：Webhook API + 规则管理 + 信号列表Web界面
"""

import os
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional
from concurrent.futures import ThreadPoolExecutor
import asyncio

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

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Webhook Signal Filter", version="1.0.0")

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

DATABASE_URL = os.getenv('DATABASE_URL')
WEBHOOK_SECRET = os.getenv('WEBHOOK_SECRET', 'your-secret-key')

MAX_CONCURRENT_SIGNALS = int(os.getenv('MAX_CONCURRENT_SIGNALS', '5'))
signal_executor = ThreadPoolExecutor(
    max_workers=MAX_CONCURRENT_SIGNALS,
    thread_name_prefix='SignalWorker'
)
logger.info(f"✅ 线程池初始化: 最大并发数 = {MAX_CONCURRENT_SIGNALS}")


def get_db_connection():
    """获取数据库连接"""
    return psycopg2.connect(DATABASE_URL)


@app.post("/webhook/signal")
@limiter.limit("100/minute")
async def receive_signal(request: Request):
    """
    接收TradingView webhook信号
    """
    try:
        body = await request.body()
        payload = await request.json()
        
        extras = payload.get('extras', {})
        timeframe = payload.get('timeframe') or extras.get('timeframe', '1h')
        indicator = payload.get('indicator') or extras.get('indicator', '')
        price = payload.get('price') or extras.get('referencePrice')
        
        logger.info(f"📥 收到信号: {payload.get('ticker')} {timeframe} {payload.get('action')}")
        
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
            Json(payload),
            'pending'
        ))
        
        signal_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"✅ 信号已保存到数据库: ID={signal_id}, Ticker={payload.get('ticker')}")
        
        loop = asyncio.get_event_loop()
        loop.run_in_executor(
            signal_executor,
            process_signal_sync,
            signal_id
        )
        
        logger.info(f"🚀 信号 {signal_id} 已提交到线程池")
        
        return JSONResponse({
            "status": "success",
            "message": "Signal received and queued for processing",
            "signal_id": signal_id
        })
        
    except Exception as e:
        logger.error(f"❌ 处理webhook请求失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


def process_signal_sync(signal_id: int):
    """
    同步处理信号（在线程池中运行）
    """
    import threading
    thread_id = threading.get_ident()
    logger.info(f"🔵 [线程 {thread_id}] 开始处理信号 {signal_id}")
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        cursor.execute("SELECT * FROM signal_events WHERE id = %s", (signal_id,))
        signal_record = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if not signal_record:
            logger.error(f"❌ 信号 {signal_id} 不存在")
            return
        
        signal_data = dict(signal_record.get('raw_data', {}))
        
        processor = SignalProcessor()
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(processor.process_signal(signal_id, signal_data))
        loop.close()
        
        logger.info(f"✅ [线程 {thread_id}] 信号 {signal_id} 处理完成")
        
    except Exception as e:
        logger.error(f"❌ [线程 {thread_id}] 处理信号 {signal_id} 失败: {e}", exc_info=True)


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
        
        if signal.get('created_at'):
            signal['created_at'] = signal['created_at'].isoformat()
        if signal.get('updated_at'):
            signal['updated_at'] = signal['updated_at'].isoformat()
        
        return JSONResponse(dict(signal))
        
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
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=90,
            cwd=os.getcwd()
        )
        
        elapsed = time.time() - start_time
        
        if result.returncode != 0:
            error_msg = result.stderr.strip() if result.stderr else "未知错误"
            logger.error(f"❌ 数据采集失败: {error_msg}")
            return JSONResponse({
                "success": False,
                "error": f"采集失败: {error_msg}",
                "elapsed": elapsed
            })
        
        try:
            output_lines = result.stdout.strip().split('\n')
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
        
    except subprocess.TimeoutExpired:
        logger.error("❌ 数据采集超时（60秒）")
        return JSONResponse({
            "success": False,
            "error": "采集超时，请检查网络连接或TradingView会话"
        })
    except Exception as e:
        logger.error(f"❌ 测试采集失败: {e}")
        return JSONResponse({
            "success": False,
            "error": str(e)
        })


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


@app.on_event("startup")
async def startup_event():
    """应用启动时执行"""
    logger.info("=" * 80)
    logger.info("🚀 Webhook Signal Filter System 启动")
    logger.info("=" * 80)
    logger.info(f"📊 数据库: {DATABASE_URL[:30]}...")
    logger.info(f"🔧 最大并发: {MAX_CONCURRENT_SIGNALS}")
    logger.info("=" * 80)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)
