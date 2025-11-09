# Screener多URL配置指南

## 📋 配置文件位置

**文件**: `screener_config.json`

这是多URL配置的核心文件，定义了所有screener的URL、数据源、方向等参数。

## 🔧 配置文件结构

```json
{
  "screeners": [
    {
      "name": "main_long",              // Screener唯一名称
      "url": "https://...",              // TradingView Screener URL
      "source": "main",                  // 数据源标识（用于数据库存储）
      "direction": "long",               // 方向：long或short
      "enabled": true,                   // 是否启用
      "description": "描述信息"
    }
  ],
  "settings": {
    "retention_days": 10,                // 数据保留天数
    "timeout_ms": 120000,                // 爬取超时（毫秒）
    "auto_clean_old_data": true,         // 自动清理旧数据
    "generate_images": true              // 自动生成表格图片
  }
}
```

## 📝 添加新的Screener

### 步骤1: 编辑配置文件

打开 `screener_config.json`，在 `screeners` 数组中添加新项：

```json
{
  "name": "my_custom_screener",
  "url": "https://www.tradingview.com/screener/?filter=...",
  "source": "custom",
  "direction": "long",
  "enabled": true,
  "description": "我的自定义筛选器"
}
```

### 步骤2: 配置说明

**关键字段**:

| 字段 | 说明 | 示例值 |
|------|------|--------|
| `name` | 唯一标识符（不能重复） | `"tech_stocks_long"` |
| `url` | TradingView Screener完整URL | `"https://www.tradingview.com/screener/?filter=..."` |
| `source` | 数据源标识（用于数据库区分） | `"main"`, `"tdindicator"`, `"short15"` |
| `direction` | 方向 | `"long"` 或 `"short"` |
| `enabled` | 是否启用此screener | `true` 或 `false` |
| `description` | 描述信息（可选） | 任意文本 |

**特殊source值**:
- `tdindicator` 或 `short15`: 表格图片会包含HTF列
- 其他值: 标准格式表格（无HTF列）

### 步骤3: 获取TradingView Screener URL

1. 打开 TradingView Screener: https://www.tradingview.com/screener/
2. 配置您的筛选条件（技术指标、行业、市值等）
3. 复制浏览器地址栏中的完整URL
4. 粘贴到配置文件的 `url` 字段

**示例URL**:
```
https://www.tradingview.com/screener/?filter=above_20sma,below_50sma&exchange=NYSE
```

## 🚀 运行Screeners

### 方法1: 命令行界面（CLI）

#### 列出所有配置的screeners
```bash
python3 screener_batch_runner.py --list
```

#### 运行所有启用的screeners
```bash
python3 screener_batch_runner.py --all
```

#### 运行指定名称的screener
```bash
python3 screener_batch_runner.py --name main_long
```

#### 禁用Discord通知
```bash
python3 screener_batch_runner.py --all --no-discord
```

### 方法2: Python代码调用

```python
import asyncio
from screener_batch_runner import ScreenerBatchRunner

async def run_screeners():
    # 初始化批量运行器
    runner = ScreenerBatchRunner(config_path='screener_config.json')
    
    # 方式A: 运行所有启用的screeners
    results = await runner.run_all_enabled(send_discord=True)
    
    # 方式B: 运行指定名称的screener
    result = await runner.run_by_name('main_long', send_discord=True)
    
    # 方式C: 获取启用的screeners列表
    enabled = runner.get_enabled_screeners()
    print(f"Enabled screeners: {[s['name'] for s in enabled]}")

asyncio.run(run_screeners())
```

## ⏰ 集成到定时任务

### 使用APScheduler

在您的主程序中添加：

```python
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from screener_batch_runner import ScreenerBatchRunner

# 创建调度器
scheduler = AsyncIOScheduler()

# 定时运行所有启用的screeners
async def scheduled_screener_job():
    runner = ScreenerBatchRunner()
    results = await runner.run_all_enabled(send_discord=True)
    print(f"Screener job completed: {len(results)} screeners processed")

# 每天早上9:30（纽约时间）运行
scheduler.add_job(
    scheduled_screener_job,
    trigger='cron',
    hour=9,
    minute=30,
    timezone='America/New_York',
    id='screener_morning_scan'
)

# 每天下午3:00（纽约时间）运行
scheduler.add_job(
    scheduled_screener_job,
    trigger='cron',
    hour=15,
    minute=0,
    timezone='America/New_York',
    id='screener_afternoon_scan'
)

scheduler.start()
```

## 🎯 常见配置示例

### 示例1: 做多和做空分开

```json
{
  "screeners": [
    {
      "name": "strong_buy_long",
      "url": "https://www.tradingview.com/screener/?filter=strong_buy",
      "source": "main",
      "direction": "long",
      "enabled": true,
      "description": "强买入信号做多"
    },
    {
      "name": "strong_sell_short",
      "url": "https://www.tradingview.com/screener/?filter=strong_sell",
      "source": "short",
      "direction": "short",
      "enabled": true,
      "description": "强卖出信号做空"
    }
  ]
}
```

### 示例2: 不同行业分类

```json
{
  "screeners": [
    {
      "name": "tech_stocks",
      "url": "https://www.tradingview.com/screener/?filter=tech",
      "source": "tech",
      "direction": "long",
      "enabled": true,
      "description": "科技股"
    },
    {
      "name": "finance_stocks",
      "url": "https://www.tradingview.com/screener/?filter=finance",
      "source": "finance",
      "direction": "long",
      "enabled": true,
      "description": "金融股"
    }
  ]
}
```

### 示例3: 不同时间框架

```json
{
  "screeners": [
    {
      "name": "daily_signals",
      "url": "https://www.tradingview.com/screener/?interval=1D",
      "source": "daily",
      "direction": "long",
      "enabled": true,
      "description": "日线信号"
    },
    {
      "name": "weekly_signals",
      "url": "https://www.tradingview.com/screener/?interval=1W",
      "source": "weekly",
      "direction": "long",
      "enabled": false,
      "description": "周线信号"
    }
  ]
}
```

## 📊 输出结果

每个screener运行后会生成：

1. **数据库记录**: 保存在 `stock_records` 表
   - 复合主键：(symbol, scrape_date, source, direction)
   - 自动去重同一天的重复数据

2. **表格图片**: 保存在 `/tmp/stock-tables/`
   - 文件名格式：`stock-table-{source}-{timestamp}.png`
   - 自动包含Top 10高亮和频率统计

3. **Discord通知**: 自动发送到配置的webhook
   - 包含表格图片
   - Top 10股票列表
   - 总股票数统计

## 🔍 调试和监控

### 查看运行日志

```bash
# 运行时会输出详细日志
python3 screener_batch_runner.py --all

# 日志包括：
# ✅ 成功步骤
# ❌ 失败错误
# 📊 统计信息
# ⏱️ 运行时间
```

### 检查配置是否正确

```bash
# 列出所有screeners及其状态
python3 screener_batch_runner.py --list

# 输出示例：
# ✅ ENABLED  | main_long            | main            | long   | 主要做多筛选器
# ❌ DISABLED | short_stocks         | short           | short  | 做空筛选器
```

### 测试单个screener

```bash
# 先禁用Discord通知测试
python3 screener_batch_runner.py --name main_long --no-discord

# 确认无误后启用Discord
python3 screener_batch_runner.py --name main_long
```

## ⚙️ 高级配置

### 自定义settings

```json
{
  "settings": {
    "retention_days": 20,              // 保留20天数据
    "timeout_ms": 180000,              // 3分钟超时（慢速网络）
    "auto_clean_old_data": false,      // 手动清理数据
    "generate_images": false           // 不生成图片（仅存储数据）
  }
}
```

### 环境变量覆盖

可以通过环境变量覆盖配置：

```bash
# 覆盖保留天数
export SCREENER_RETENTION_DAYS=15

# 覆盖超时时间
export SCREENER_TIMEOUT_MS=150000
```

## 🛠️ 故障排查

**问题1**: "No enabled screeners found"
```bash
# 检查配置文件
cat screener_config.json

# 确保至少有一个screener的enabled=true
```

**问题2**: "Configuration file not found"
```bash
# 确认配置文件存在
ls -l screener_config.json

# 或指定完整路径
python3 screener_batch_runner.py --config /path/to/screener_config.json --all
```

**问题3**: 爬取失败
```bash
# 检查TRADINGVIEW_COOKIES是否正确配置
echo $TRADINGVIEW_COOKIES | python3 -m json.tool

# 手动测试单个screener
python3 screener_batch_runner.py --name main_long --no-discord
```

## 📚 完整工作流程

```
1. 编辑screener_config.json
   ├── 添加新的screener配置
   ├── 设置URL、source、direction
   └── enabled=true启用

2. 测试配置
   └── python3 screener_batch_runner.py --list

3. 运行screener
   ├── 单个测试：--name main_long --no-discord
   └── 批量运行：--all

4. 查看结果
   ├── 数据库：SELECT * FROM stock_records WHERE source='main'
   ├── 图片：ls /tmp/stock-tables/
   └── Discord：检查通知频道

5. 集成定时任务（可选）
   └── 添加到APScheduler
```

## 🎯 最佳实践

1. **先测试后启用**: 新screener先设置`enabled=false`，测试无误后再启用
2. **合理命名**: 使用描述性的name，如`tech_strong_buy_long`而非`screener1`
3. **source区分**: 不同策略用不同source值，便于数据分析
4. **分时段运行**: 避免同时爬取太多URL导致TradingView限流
5. **监控日志**: 定期检查运行日志，及时发现问题

