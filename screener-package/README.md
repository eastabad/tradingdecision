# Screener数据爬取与图片表格生成 - 打包文件

**打包时间：** 2025-11-09  
**版本：** v1.0  
**项目：** TradingView数据采集器 - Screener模块

---

## 📦 打包内容

### 📂 core-files/ (核心代码文件)

#### 【数据爬取层】
1. **screener_scraper_puppeteer.js** (10KB)
   - Node.js + Puppeteer爬虫脚本
   - 访问TradingView Screener页面并导出CSV

2. **screener_scraper.py** (4.1KB)
   - Python封装，调用Node.js脚本
   - 管理环境变量和进程通信

#### 【核心协调层】
3. **screener_manager.py** (38KB) ⭐ 最重要
   - CSV解析和数据库存储
   - 频率分析和Top 10提取
   - **图片表格生成** (使用Pillow)
   - 指标数据采集
   - 完整工作流协调

#### 【定时调度层】
4. **scheduler.py** (30KB)
   - APScheduler定时任务管理
   - 每天4次爬取（9:15, 10:30, 13:30, 14:30 NY时间）

#### 【通知发送层】
5. **discord_notifier.py** (33KB)
   - 发送Discord消息和图片
   - Embed消息格式化

#### 【辅助模块】
6. **distributed_helpers.py** (4.6KB)
   - 分布式指标采集框架
   - 4进程 × 10线程 = 40并发

7. **multi_url_collector.py** (17KB)
   - 多URL并发采集（备用）

### 📂 docs/ (说明文档)

1. **SCREENER_FILES_GUIDE.md**
   - 完整的技术文档
   - 文件功能详解
   - 图片生成代码解析
   - 工作流程图
   - 数据库结构
   - 配置说明
   - 常见问题

2. **README.md** (本文件)
   - 打包说明

---

## 🚀 快速开始

### 1. 环境要求

**Python依赖：**
```bash
pip install pillow requests psycopg2-binary apscheduler pytz
```

**Node.js依赖：**
```bash
npm install puppeteer
```

### 2. 环境变量配置

```bash
# TradingView Cookies (JSON格式)
export TRADINGVIEW_COOKIES='[{"name":"sessionid","value":"xxx","domain":".tradingview.com"}]'

# 分布式采集配置（可选）
export USE_DISTRIBUTED_COLLECTOR=true
export COLLECTOR_PROCESSES=4
export COLLECTOR_THREADS_PER_PROCESS=10

# 数据库连接
export DATABASE_URL="postgresql://user:password@host:port/dbname"
```

### 3. 数据库表创建

```sql
-- 股票记录表
CREATE TABLE stock_records (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    exchange VARCHAR(50),
    industry VARCHAR(100),
    rating VARCHAR(10),
    source VARCHAR(50) NOT NULL,
    direction VARCHAR(10) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 索引
CREATE INDEX idx_stock_records_symbol ON stock_records(symbol);
CREATE INDEX idx_stock_records_created_at ON stock_records(created_at);
CREATE INDEX idx_stock_records_source_direction ON stock_records(source, direction);

-- Discord Webhook配置表
CREATE TABLE discord_webhooks (
    id SERIAL PRIMARY KEY,
    webhook_name VARCHAR(100) NOT NULL,
    webhook_url TEXT NOT NULL,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### 4. 手动执行

```bash
# 执行单次Screener爬取
python screener_manager.py \
  'https://www.tradingview.com/screener/4smfwlNI/' \
  'main' \
  'https://discord.com/api/webhooks/xxx'

# 启动定时调度器
python scheduler.py
```

---

## 📊 核心功能

### 🎯 图片表格生成

**代码位置：** `screener_manager.py` → `generate_stock_table_image()`

**生成内容：**
- 排名 | 股票代码 | 出现天数 | 总次数 | HTF过滤 | 行业
- Top 10股票高亮显示（桃色/紫色背景）
- PNG格式，保存到 `/tmp/stock-tables/`

**配色方案：**
- 表头：深灰色 (#2F3136)
- Top 10做多：桃色 (#FFE5B4)
- Top 10做空：紫色 (#D8BFD8)

### 🔄 工作流程

```
定时触发 → 数据爬取 → CSV解析 → 数据库存储 → 清理旧数据 
→ 频率分析 → 指标采集 → 生成图片 → Discord通知
```

---

## 📖 详细文档

请查看 **`docs/SCREENER_FILES_GUIDE.md`** 获取完整的技术文档，包括：
- 每个文件的详细功能说明
- 图片生成的完整代码解析
- 数据库表结构
- 性能优化建议
- 常见问题解答

---

## 🔧 技术栈

- **后端：** Python 3
- **爬虫：** Node.js + Puppeteer
- **图像处理：** Pillow (PIL)
- **定时任务：** APScheduler
- **数据库：** PostgreSQL
- **通知：** Discord Webhooks

---

## 📝 文件清单

```
screener-package/
├── README.md (本文件)
├── core-files/
│   ├── screener_scraper_puppeteer.js  (10KB)
│   ├── screener_scraper.py            (4.1KB)
│   ├── screener_manager.py            (38KB) ⭐
│   ├── scheduler.py                   (30KB)
│   ├── discord_notifier.py            (33KB)
│   ├── distributed_helpers.py         (4.6KB)
│   └── multi_url_collector.py         (17KB)
└── docs/
    └── SCREENER_FILES_GUIDE.md        (详细技术文档)
```

**总大小：** 约150KB (代码) + 文档

---

## ⚠️ 注意事项

1. **环境变量：** 必须配置 `TRADINGVIEW_COOKIES` 才能正常爬取
2. **字体文件：** Pillow需要系统字体，确保 `/usr/share/fonts/truetype/dejavu/` 存在
3. **数据库：** 需要先创建数据库表结构
4. **权限：** `/tmp/stock-tables/` 目录需要写入权限

---

## 📧 联系方式

如有问题，请查看 `docs/SCREENER_FILES_GUIDE.md` 中的"常见问题"章节。

---

**版权所有 © 2025 TradingView数据采集器项目**
