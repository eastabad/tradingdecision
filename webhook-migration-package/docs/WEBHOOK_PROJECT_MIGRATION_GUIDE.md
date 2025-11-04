# Webhook信号过滤系统 - 独立项目迁移指南

## 📋 项目概述

这是一个从TradingView数据采集系统中剥离出来的**独立Webhook信号过滤系统**。

### 核心功能
1. ✅ 接收TradingView webhook信号
2. ✅ 两阶段智能过滤（ABC评级 + HTF验证）
3. ✅ 自动转发通过的信号
4. ✅ Discord通知
5. ✅ Web管理界面：
   - 过滤规则管理（CRUD）
   - 信号处理列表查看

### 技术栈
- **后端**：FastAPI + uvicorn
- **前端**：Jinja2模板 + 简单HTML/CSS/JS
- **数据库**：PostgreSQL（Neon）
- **数据采集**：Node.js + TradingView scraper
- **部署**：Replit Autoscale（端口5000）

---

## 🚀 快速开始

### 第一步：在Replit创建新项目

1. 访问 https://replit.com
2. 点击 "Create Repl"
3. 选择 **"Python"** 模板
4. 命名为：`webhook-signal-filter` 或您喜欢的名字
5. 点击 "Create Repl"

### 第二步：按照本指南逐步复制文件和配置

---

## 📁 完整文件清单

以下是新项目需要的所有文件。请按顺序创建：

### 1️⃣ 项目配置文件

#### `.replit`
```toml
run = "uvicorn main:app --host 0.0.0.0 --port 5000"
language = "python3"

[nix]
channel = "stable-23_11"

[deployment]
run = ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port 5000"]
deploymentTarget = "autoscale"
```

#### `replit.nix`
```nix
{ pkgs }: {
  deps = [
    pkgs.postgresql
    pkgs.nodejs-18_x
    pkgs.python311
    pkgs.python311Packages.pip
  ];
}
```

#### `pyproject.toml`
```toml
[project]
name = "webhook-signal-filter"
version = "1.0.0"
description = "TradingView Webhook Signal Filter System"
requires-python = ">=3.11"

dependencies = [
    "fastapi>=0.104.1",
    "uvicorn[standard]>=0.24.0",
    "python-multipart>=0.0.6",
    "jinja2>=3.1.2",
    "psycopg2-binary>=2.9.9",
    "requests>=2.31.0",
    "slowapi>=0.1.9",
    "discord.py>=2.3.2",
    "python-dotenv>=1.0.0",
]

[build-system]
requires = ["setuptools>=68.0"]
build-backend = "setuptools.build_meta"
```

#### `package.json`
```json
{
  "name": "webhook-signal-filter",
  "version": "1.0.0",
  "description": "TradingView data collection with Node.js",
  "scripts": {
    "start": "node tradingview_scraper.js"
  },
  "dependencies": {
    "@mathieuc/tradingview": "^2.3.0"
  }
}
```

---

### 2️⃣ 主应用程序

#### `main.py`
**完整代码在下一节** ⬇️

---

### 3️⃣ 核心过滤模块

这些文件从当前项目复制，内容完全相同：

#### 需要复制的Python文件（保持原样）
1. `signal_processor.py` - 信号处理核心
2. `intelligent_filter.py` - 智能过滤器
3. `trend_filter.py` - 趋势过滤器
4. `signal_pre_filter.py` - 预过滤器
5. `signal_filter_rules.py` - 过滤规则（trend_filter依赖）
6. `timeframe_mapper.py` - 时间框架映射
7. `discord_dm_notifier.py` - Discord通知
8. `chart_url_manager.py` - Chart URL管理

#### 需要复制的JavaScript文件
1. `tradingview_scraper.js` - TradingView数据采集脚本

#### 需要复制的配置文件
1. `chart_urls.json` - Chart URL池配置

---

### 4️⃣ Web界面文件

#### 创建目录结构
```bash
mkdir -p templates
mkdir -p static/css
mkdir -p static/js
```

#### `templates/base.html`
**完整代码在下一节** ⬇️

#### `templates/rules.html`
**完整代码在下一节** ⬇️

#### `templates/signals.html`
**完整代码在下一节** ⬇️

#### `static/css/style.css`
**完整代码在下一节** ⬇️

---

### 5️⃣ 数据库迁移

#### `database_schema.sql`
**完整代码在下一节** ⬇️

#### `export_data.py` - 在**旧项目**中运行
**完整代码在下一节** ⬇️

#### `import_data.py` - 在**新项目**中运行
**完整代码在下一节** ⬇️

---

## 📄 详细文件内容

### `main.py` - FastAPI主应用

```python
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

# 导入信号处理器
from signal_processor import SignalProcessor

# 初始化日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 初始化FastAPI
app = FastAPI(title="Webhook Signal Filter", version="1.0.0")

# 挂载静态文件
app.mount("/static", StaticFiles(directory="static"), name="static")

# 初始化模板
templates = Jinja2Templates(directory="templates")

# 初始化Rate Limiter
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# 环境变量
DATABASE_URL = os.getenv('DATABASE_URL')
WEBHOOK_SECRET = os.getenv('WEBHOOK_SECRET', 'your-secret-key')

# 初始化线程池（用于异步信号处理）
MAX_CONCURRENT_SIGNALS = int(os.getenv('MAX_CONCURRENT_SIGNALS', '5'))
signal_executor = ThreadPoolExecutor(
    max_workers=MAX_CONCURRENT_SIGNALS,
    thread_name_prefix='SignalWorker'
)
logger.info(f"✅ 线程池初始化: 最大并发数 = {MAX_CONCURRENT_SIGNALS}")


def get_db_connection():
    """获取数据库连接"""
    return psycopg2.connect(DATABASE_URL)


# ============================================================================
# Webhook API - 接收TradingView信号
# ============================================================================

@app.post("/webhook/signal")
@limiter.limit("100/minute")
async def receive_signal(request: Request):
    """
    接收TradingView webhook信号
    """
    try:
        # 解析请求体
        body = await request.body()
        payload = await request.json()
        
        logger.info(f"📥 收到开仓信号: {payload.get('ticker')} {payload.get('timeframe')} {payload.get('action')}")
        
        # 保存信号到数据库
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
            payload.get('timeframe'),
            payload.get('price'),
            payload.get('indicator', ''),
            payload.get('timestamp', datetime.now().isoformat()),
            Json(payload),
            'pending'
        ))
        
        signal_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"✅ 信号已保存到数据库: ID={signal_id}, Ticker={payload.get('ticker')}")
        
        # 提交到线程池异步处理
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
        # 创建信号处理器实例
        processor = SignalProcessor()
        
        # 异步处理信号
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(processor.process_signal(signal_id))
        loop.close()
        
        logger.info(f"✅ [线程 {thread_id}] 信号 {signal_id} 处理完成")
        
    except Exception as e:
        logger.error(f"❌ [线程 {thread_id}] 处理信号 {signal_id} 失败: {e}", exc_info=True)


# ============================================================================
# Web界面 - 规则管理
# ============================================================================

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """首页 - 重定向到信号列表"""
    return templates.TemplateResponse("signals.html", {"request": request})


@app.get("/rules", response_class=HTMLResponse)
async def rules_page(request: Request):
    """过滤规则管理页面"""
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    # 获取所有规则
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
        
        # 解析conditions JSON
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


# ============================================================================
# Web界面 - 信号列表
# ============================================================================

@app.get("/signals", response_class=HTMLResponse)
async def signals_page(request: Request, page: int = 1, status: str = None):
    """信号处理列表页面"""
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    # 分页配置
    per_page = 50
    offset = (page - 1) * per_page
    
    # 构建查询
    where_clause = ""
    params = []
    if status:
        where_clause = "WHERE status = %s"
        params.append(status)
    
    # 获取总数
    cursor.execute(f"SELECT COUNT(*) as total FROM signal_events {where_clause}", params)
    total = cursor.fetchone()['total']
    
    # 获取信号列表
    cursor.execute(f"""
        SELECT * FROM signal_events 
        {where_clause}
        ORDER BY created_at DESC 
        LIMIT %s OFFSET %s
    """, params + [per_page, offset])
    
    signals = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    # 计算分页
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
        
        # 转换datetime为字符串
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


# ============================================================================
# 健康检查
# ============================================================================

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


# ============================================================================
# 启动事件
# ============================================================================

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
```

---

## ⏭️ 下一节：模板文件

由于文档太长，我将分几个部分提供。现在先创建此文件，然后我会继续添加：
1. HTML模板文件
2. CSS样式文件
3. 数据库脚本
4. 数据导出/导入脚本
5. 部署步骤

请确认是否继续？
