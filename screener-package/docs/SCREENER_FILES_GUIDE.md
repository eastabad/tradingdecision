# Screener数据爬取与图片表格生成功能文件指南

## 📋 功能概述

Screener功能负责从TradingView网站爬取筛选器数据，分析股票频率，生成可视化表格图片，并发送到Discord频道。整个流程包括：数据爬取 → CSV解析 → 数据库存储 → 频率分析 → 图片生成 → Discord通知。

---

## 📂 核心文件清单（按功能分层）

### 【1. 数据爬取层】

#### ✅ `screener_scraper_puppeteer.js` (10KB)
- **语言：** Node.js
- **依赖：** Puppeteer
- **功能：**
  - 使用无头浏览器访问TradingView Screener页面
  - 注入TradingView Cookies实现自动登录
  - 自动点击"导出CSV"按钮
  - 捕获下载的CSV数据并输出到stdout
- **调用方式：** 由 `screener_scraper.py` 通过subprocess调用
- **关键代码位置：**
  - Cookie注入：第50-60行
  - CSV下载触发：第80-100行
  - 数据输出：第120-130行

#### ✅ `screener_scraper.py` (4.1KB)
- **语言：** Python 3
- **功能：**
  - 封装Node.js Puppeteer脚本的调用逻辑
  - 管理环境变量（`TRADINGVIEW_COOKIES`）
  - 处理Node.js进程的stdout/stderr
  - 验证和返回CSV数据
- **主要类：** `ScreenerScraper`
- **主要方法：**
  - `scrape_screener(screener_url, timeout)` - 爬取单个Screener URL
- **调用方式：** 由 `screener_manager.py` 调用

---

### 【2. 数据管理和协调层】

#### ✅ `screener_manager.py` (38KB) 🎯 **核心文件**
- **语言：** Python 3
- **功能：** 整个Screener工作流的总协调者
- **主要类：** `ScreenerManager`

#### 核心功能模块：

##### 2.1 CSV解析和数据库存储
```python
parse_and_save_stocks(csv_data, source, direction)
```
- 解析CSV数据（股票代码、交易所、行业、评级）
- 保存到 `stock_records` 数据表
- 返回保存的股票数量和数据列表

##### 2.2 旧数据清理
```python
clean_old_records(keep_days=10)
```
- 删除超过N天的旧股票记录
- 默认保留最近10个交易日数据
- 防止数据库膨胀

##### 2.3 频率分析
```python
analyze_stock_frequency(source, direction)
```
- 分析每个股票在最近10天出现的次数
- 计算出现天数（`daysAppeared`）和总次数（`totalAppearances`）
- 按天数和次数排序
- 提取Top 10股票

##### 2.4 图片表格生成 🎨 **图片生成核心**
```python
generate_stock_table_image(analysis, top10_symbols, source, direction)
```
- **依赖库：** Pillow (PIL)
- **图片格式：** PNG
- **保存路径：** `/tmp/stock-tables/stock-table-{source}-{timestamp}.png`
- **表格结构：**
  - 列：Rank | Symbol | Days | Total | HTF (可选) | Industry
  - 行高：45像素
  - 表头高度：50像素
  - 总宽度：1000-1200像素（根据是否有HTF列）
- **配色方案：**
  - 表头：深色 (#2F3136)
  - Top 10做多行：桃色 (#FFE5B4)
  - Top 10做空行：紫色 (#D8BFD8)
  - 普通行：交替灰白色 (#F5F5F5 / #FFFFFF)
- **字体设置：**
  - 普通字体：Arial 18px
  - 粗体字体：Arial Bold 20px
  - Top 10股票代码使用粗体

##### 2.5 指标数据采集
```python
collect_top10_indicators(top10_data, chart_url, timeframe, duration)
```
- 采集Top 10股票的60分钟指标数据
- 使用分布式采集框架（4进程 × 10线程 = 40并发）
- 提取 `Final_WAVEScore` 和 `Final_WAVEvalue`
- 返回指标数据字典

##### 2.6 完整工作流
```python
async run_full_screener_workflow(screener_url, source, direction, webhook_url)
```
**执行顺序：**
1. 调用 `screener_scraper.py` 爬取CSV数据
2. 解析CSV并保存到数据库（`parse_and_save_stocks`）
3. 清理旧记录（`clean_old_records`）
4. 分析股票频率（`analyze_stock_frequency`）
5. 采集Top 10指标数据（`collect_top10_indicators`）
6. 生成表格图片（`generate_stock_table_image`）
7. 发送Discord通知（`send_screener_notification`）

---

### 【3. 定时调度层】

#### ✅ `scheduler.py` (30KB)
- **语言：** Python 3
- **依赖：** APScheduler
- **功能：** 管理所有定时任务

#### Screener相关定时任务：
```python
# 每天4次爬取（纽约时间）
- 9:15 AM   → screener_task_0915
- 10:30 AM  → screener_task_1030
- 1:30 PM   → screener_task_1330
- 2:30 PM   → screener_task_1430
```

#### Screener任务配置：
```python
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
    }
]
```

#### 关键函数：
```python
async def execute_screener_task():
    """执行Screener爬取任务"""
    # 1. 获取Discord Webhook配置
    # 2. 遍历screener_configs
    # 3. 调用 screener_manager.run_full_screener_workflow()
    # 4. 处理成功/失败日志
```

---

### 【4. 通知发送层】

#### ✅ `discord_notifier.py` (33KB)
- **语言：** Python 3
- **依赖：** requests
- **功能：** 发送Discord消息和图片

#### Screener相关函数：
```python
send_screener_notification(webhook_url, image_path, top10_symbols, 
                           total_stocks, source, indicators_data)
```
- **发送内容：**
  1. 表格图片（`/tmp/stock-tables/stock-table-xxx.png`）
  2. Embed消息：
     - 标题：TD AI Scanner 1H (long/short)
     - 描述：扫描股票数量、时间
     - 字段1：Top 10股票代码列表
     - 字段2：指标数据（WAVEScore、WAVEvalue）
  3. 时间戳：纽约时间

- **Embed配色：**
  - Long（做多）：金色 (#FFD700)
  - Short（做空）：紫色 (#9B59B6)

---

### 【5. 辅助模块】

#### ✅ `multi_url_collector.py` (17KB)
- **功能：** 多URL并发采集（废弃/备用）
- **说明：** 早期版本使用，现已由分布式框架替代

#### ✅ `distributed_helpers.py` (4.6KB)
- **功能：** 分布式指标采集框架
- **提供函数：**
  - `collect_screener_distributed()` - 并发采集多个股票指标
  - `collect_all_in_pipeline()` - 流水线式批量采集
- **并发配置：**
  - 4进程 × 10线程 = 40并发任务
  - 环境变量控制：`USE_DISTRIBUTED_COLLECTOR=true`

---

## 🔄 完整工作流程

```
┌─────────────────────────────────────────────────────────────────┐
│                        定时触发（Scheduler）                      │
│              每天4次：9:15, 10:30, 13:30, 14:30 NY时间            │
└───────────────────────┬─────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────────┐
│  Step 1: 数据爬取（screener_scraper.py + puppeteer.js）         │
│  • Node.js Puppeteer访问TradingView Screener页面                │
│  • 注入Cookies实现自动登录                                        │
│  • 点击"导出CSV"按钮，捕获CSV数据                                 │
│  • 返回CSV字符串到Python                                         │
└───────────────────────┬─────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────────┐
│  Step 2: 数据解析和存储（screener_manager.py）                   │
│  • 解析CSV数据（Symbol, Exchange, Industry, Rating）            │
│  • 插入到 stock_records 表（带timestamp）                        │
│  • 返回股票数据列表                                               │
└───────────────────────┬─────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────────┐
│  Step 3: 清理旧数据（screener_manager.py）                       │
│  • 删除超过10天的旧记录                                           │
│  • 保持数据库精简                                                 │
└───────────────────────┬─────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────────┐
│  Step 4: 频率分析（screener_manager.py）                        │
│  • 统计每个股票在最近10天出现的天数和总次数                       │
│  • 按天数和次数排序                                               │
│  • 提取Top 10股票                                                │
└───────────────────────┬─────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────────┐
│  Step 5: 指标采集（screener_manager.py + distributed_helpers）   │
│  • 采集Top 10股票的60分钟指标数据                                │
│  • 使用分布式框架：4进程 × 10线程 = 40并发                        │
│  • 提取 WAVEScore 和 WAVEvalue                                   │
└───────────────────────┬─────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────────┐
│  Step 6: 生成表格图片（screener_manager.py）🎨                   │
│  • 使用Pillow创建PNG图片                                         │
│  • 绘制表头和数据行                                               │
│  • Top 10股票高亮显示（桃色/紫色背景）                            │
│  • 保存到 /tmp/stock-tables/stock-table-{source}-{time}.png    │
└───────────────────────┬─────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────────┐
│  Step 7: 发送Discord通知（discord_notifier.py）                 │
│  • 上传表格图片到Discord                                         │
│  • 创建Embed消息（包含Top 10代码和指标数据）                      │
│  • 发送到配置的Webhook URL                                       │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🗄️ 数据库表结构

### `stock_records` 表
```sql
CREATE TABLE stock_records (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,           -- 股票代码
    exchange VARCHAR(50),                  -- 交易所
    industry VARCHAR(100),                 -- 行业
    rating VARCHAR(10),                    -- ABC评级
    source VARCHAR(50) NOT NULL,           -- 数据源（main/short等）
    direction VARCHAR(10) NOT NULL,        -- 方向（long/short）
    created_at TIMESTAMP DEFAULT NOW()     -- 创建时间
);

-- 索引
CREATE INDEX idx_stock_records_symbol ON stock_records(symbol);
CREATE INDEX idx_stock_records_created_at ON stock_records(created_at);
CREATE INDEX idx_stock_records_source_direction ON stock_records(source, direction);
```

---

## 🎯 图片生成详细说明

### 表格尺寸计算
```python
# 列宽设置
col_widths = {
    'rank': 80,       # 排名列
    'symbol': 180,    # 股票代码列
    'days': 120,      # 出现天数列
    'total': 120,     # 总次数列
    'htf': 100,       # HTF计数列（可选）
    'industry': 520   # 行业列（根据总宽度自适应）
}

# 高度设置
header_height = 50   # 表头高度
row_height = 45      # 每行高度

# 总尺寸
width = 1000 (无HTF) / 1100 (有HTF)
height = header_height + (len(analysis) * row_height)
```

### 颜色方案
```python
# 表头
header_bg = '#2F3136'      # 深灰色
header_text = '#FFFFFF'     # 白色

# Top 10行（做多）
top10_long_bg = '#FFE5B4'  # 桃色/杏色

# Top 10行（做空）
top10_short_bg = '#D8BFD8' # 淡紫色

# 普通行
even_row_bg = '#F5F5F5'    # 浅灰色
odd_row_bg = '#FFFFFF'     # 白色

# 文本颜色
top10_text = '#2F3136'     # 深灰色（突出）
normal_text = '#4F5660'    # 中灰色
```

### 字体设置
```python
# 使用系统Arial字体
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18)
font_bold = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)

# 应用规则
- 表头文字：粗体
- Top 10股票代码：粗体
- 其他文字：普通字体
```

---

## 🔧 环境变量配置

### 必需的环境变量
```bash
# TradingView Cookies（JSON格式）
TRADINGVIEW_COOKIES='[{"name":"sessionid","value":"xxx","domain":".tradingview.com"}]'

# 分布式采集配置
USE_DISTRIBUTED_COLLECTOR=true
COLLECTOR_PROCESSES=4
COLLECTOR_THREADS_PER_PROCESS=10
```

### Discord Webhook配置
存储在数据库 `discord_webhooks` 表中：
```sql
SELECT webhook_name, webhook_url, is_active 
FROM discord_webhooks 
WHERE is_active = true;
```

---

## 📊 性能优化

### 1. 并发采集
- 分布式框架：4进程 × 10线程 = 40并发
- Top 10股票指标采集时间：约10-15秒

### 2. 数据库优化
- 索引：`symbol`, `created_at`, `(source, direction)`
- 定期清理：保留10天数据

### 3. 图片生成优化
- 使用Pillow库（高效图像处理）
- 图片压缩：PNG格式，合理尺寸
- 临时文件存储：`/tmp/stock-tables/`（自动清理）

---

## 🐛 常见问题

### Q1: 爬取失败怎么办？
**原因：** Cookies过期或TradingView页面结构变化
**解决：**
1. 更新 `TRADINGVIEW_COOKIES` 环境变量
2. 检查 `screener_scraper_puppeteer.js` 的选择器

### Q2: 图片生成空白或错误？
**原因：** 字体文件缺失或路径错误
**解决：**
1. 确认字体文件存在：`/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf`
2. 检查Pillow库是否正确安装：`pip install Pillow`

### Q3: Discord通知未发送？
**原因：** Webhook URL配置错误或图片文件不存在
**解决：**
1. 检查数据库 `discord_webhooks` 表配置
2. 确认图片文件生成成功：`ls -lh /tmp/stock-tables/`

---

## 📝 代码示例

### 手动执行Screener工作流
```bash
python screener_manager.py \
  'https://www.tradingview.com/screener/4smfwlNI/' \
  'main' \
  'https://discord.com/api/webhooks/xxx'
```

### 生成单张表格图片
```python
from screener_manager import ScreenerManager

manager = ScreenerManager()

# 分析数据
success, analysis, top10 = manager.analyze_stock_frequency('main', 'long')

# 生成图片
if success:
    manager.generate_stock_table_image(analysis, top10, 'main', 'long')
```

---

## 🎉 总结

Screener功能通过**7个核心文件**协同工作，实现了从TradingView数据爬取到Discord通知的完整自动化流程。其中：

- **数据爬取：** `screener_scraper_puppeteer.js` + `screener_scraper.py`
- **核心协调：** `screener_manager.py`（最重要）
- **图片生成：** `screener_manager.py` 的 `generate_stock_table_image()` 方法
- **定时调度：** `scheduler.py`
- **消息通知：** `discord_notifier.py`

整个系统设计精巧，模块化清晰，易于维护和扩展！🚀
