# TradingView Screener 数据收集系统

## 🎯 功能概述

完整的Screener数据收集和分析系统，使用Puppeteer实现TradingView自动化爬取：

1. **自动爬取** - Puppeteer (Headless Chrome) 爬取TradingView screener数据
2. **CSV解析** - 解析股票评级、行业、技术指标等信息
3. **数据库存储** - PostgreSQL `stock_records` 表存储历史数据
4. **频率分析** - 统计10个交易日内股票出现频率
5. **图片生成** - Pillow生成表格图片（支持HTF列）
6. **Discord通知** - 自动发送分析结果到Discord

## 📁 核心文件

```
screener_scraper_puppeteer.js  # Node.js Puppeteer爬虫脚本
screener_scraper.py            # Python异步封装
screener_manager.py            # 核心协调器（CSV→DB→分析→图片）
discord_screener_notifier.py   # Discord通知模块
```

## 🗄️ 数据库Schema

**表名**: `stock_records`

| 字段 | 类型 | 说明 |
|------|------|------|
| symbol | VARCHAR(20) | 股票代码（主键之一）|
| exchange | VARCHAR(20) | 交易所 |
| industry | VARCHAR(100) | 行业 |
| rating | VARCHAR(50) | 技术评级（Strong buy, Sell等）|
| source | VARCHAR(20) | 数据源（主键之一）|
| direction | VARCHAR(10) | 方向（long/short，主键之一）|
| scrape_date | DATE | 爬取日期（主键之一）|
| raw_data | JSONB | 完整的原始数据 |

**索引**（已优化查询性能）:
- `idx_stock_records_frequency` - 复合索引（source, direction, scrape_date, symbol）
- `idx_stock_records_scrape_date` - scrape_date索引（加速清理操作）

## 🔐 环境变量配置

**必需**:
```bash
TRADINGVIEW_COOKIES='[{"name":"sessionid","value":"YOUR_SESSION_ID","domain":".tradingview.com"}]'
DATABASE_URL='postgresql://...'
```

**可选**:
```bash
USE_DISTRIBUTED_COLLECTOR=true  # 启用分布式采集（未来功能）
COLLECTOR_PROCESSES=4           # 进程数
COLLECTOR_THREADS_PER_PROCESS=10  # 每进程线程数
```

## 🚀 使用示例

### 1. 基础爬取和分析

```python
import asyncio
from screener_scraper import ScreenerScraper
from screener_manager import ScreenerManager

async def run_screener():
    # Step 1: 爬取数据
    scraper = ScreenerScraper()
    success, csv_data, error = await scraper.scrape_screener(
        url='https://www.tradingview.com/screener/',
        timeout=120000  # 120秒超时
    )
    
    if not success:
        print(f"爬取失败: {error}")
        return
    
    # Step 2: 解析并保存到数据库
    manager = ScreenerManager()
    success, count, stocks = manager.parse_and_save_stocks(
        csv_data=csv_data,
        source='main',
        direction='long'
    )
    
    print(f"保存了 {count} 条记录")
    
    # Step 3: 清理10天前的旧数据
    success, deleted = manager.clean_old_records(
        source='main',
        direction='long',
        days=10
    )
    
    # Step 4: 频率分析（最近10天）
    success, analysis, top10 = manager.analyze_stock_frequency(
        current_stocks=stocks,
        source='main',
        direction='long',
        days=10
    )
    
    print(f"Top 10 股票: {top10}")
    
    # Step 5: 生成表格图片
    img_success, image_path = manager.generate_stock_table_image(
        analysis=analysis,
        top10_symbols=top10,
        source='main',
        direction='long'
    )
    
    print(f"图片路径: {image_path}")

asyncio.run(run_screener())
```

### 2. Discord通知

```python
from discord_screener_notifier import DiscordScreenerNotifier

async def send_to_discord():
    notifier = DiscordScreenerNotifier()
    
    await notifier.send_screener_result(
        image_path='/tmp/stock-tables/stock-table-main-2025-11-09.png',
        top10_symbols=['AAPL', 'MSFT', 'GOOGL', ...],
        source='main',
        direction='long',
        total_stocks=50
    )
```

## 🎨 生成的表格图片格式

**标准格式**（无HTF列）:
```
Rank | Symbol | Days | Total | Industry
-----|--------|------|-------|----------
1    | AAPL   | 10   | 15    | Technology
...
```

**HTF格式**（tdindicator/short15源）:
```
Rank | Symbol | Days | Total | HTF | Industry
-----|--------|------|-------|-----|----------
1    | AAPL   | 10   | 15    | Up  | Technology
...
```

## 📊 测试结果

✅ **测试日期**: 2025-11-09  
✅ **爬取股票数**: 24条  
✅ **数据库保存**: 100%成功  
✅ **频率分析**: 正常  
✅ **图片生成**: 79.7 KB  

**性能指标**:
- Puppeteer爬取: ~15-30秒
- CSV解析+DB存储: <1秒
- 频率分析: <1秒
- 图片生成: <2秒

## ⚙️ 技术架构

```
TradingView Screener
    ↓ (Puppeteer Headless Chrome)
CSV Data (Symbol, Rating, Industry...)
    ↓ (Python Wrapper)
PostgreSQL stock_records
    ↓ (Frequency Analysis)
Top 10 Stocks + Full Analysis
    ↓ (Pillow Image Generator)
PNG Table Image
    ↓ (Discord Bot)
Discord Channel
```

## 🔧 部署检查清单

生产环境部署前确认：

- [ ] **Chromium**: Nix环境已安装chromium包
- [ ] **Cookie**: TRADINGVIEW_COOKIES secret已配置（JSON格式）
- [ ] **数据库**: stock_records表已创建，索引已添加
- [ ] **字体**: 系统有可用字体文件（或Pillow默认字体）
- [ ] **Discord**: DISCORD_WEBHOOK_URL已配置
- [ ] **定时任务**: APScheduler配置screener定时采集
- [ ] **日志**: 配置logger级别和输出路径

## 🐛 故障排查

**问题1**: Cookie格式错误
```bash
# 检查cookie格式（必须是JSON数组）
echo $TRADINGVIEW_COOKIES | python3 -m json.tool
```

**问题2**: Puppeteer超时
```python
# 增加timeout参数（默认90秒）
await scraper.scrape_screener(url, timeout=180000)  # 180秒
```

**问题3**: 数据库字段长度
```sql
-- rating字段已扩展到VARCHAR(50)
ALTER TABLE stock_records ALTER COLUMN rating TYPE VARCHAR(50);
```

**问题4**: 图片生成失败
```python
# 检查/tmp/stock-tables目录权限
mkdir -p /tmp/stock-tables
chmod 755 /tmp/stock-tables
```

## 📝 未来优化建议

1. **CSV Header标准化**: 添加header映射表容忍TradingView schema变化
2. **字体Fallback**: 生产环境字体文件缺失时自动降级到Pillow默认字体
3. **分布式采集**: 启用multi_url_collector支持多URL并发爬取
4. **缓存机制**: 同一天重复爬取时返回缓存数据
5. **监控告警**: Screener失败时自动Discord告警

