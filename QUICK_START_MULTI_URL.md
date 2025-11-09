# 🚀 Screener多URL快速开始

## 📍 配置文件位置

**`screener_config.json`** - 这是多URL配置的核心文件

## ⚡ 3步开始使用

### 1️⃣ 查看当前配置

```bash
python3 screener_batch_runner.py --list
```

输出示例：
```
✅ ENABLED  | main_long            | main     | long   | 主要做多筛选器
❌ DISABLED | short_stocks         | short    | short  | 做空筛选器
❌ DISABLED | tdindicator_long     | tdindicator | long | TD Indicator长线筛选器
❌ DISABLED | short15_stocks       | short15  | short  | Short15筛选器
```

### 2️⃣ 添加新的Screener

编辑 `screener_config.json`，添加到 `screeners` 数组：

```json
{
  "name": "my_screener",
  "url": "https://www.tradingview.com/screener/...",
  "source": "custom",
  "direction": "long",
  "enabled": true,
  "description": "我的自定义筛选器"
}
```

**获取URL步骤**:
1. 打开 https://www.tradingview.com/screener/
2. 配置您的筛选条件
3. 复制浏览器地址栏的完整URL
4. 粘贴到配置文件

### 3️⃣ 运行Screener

#### 运行所有启用的screeners
```bash
python3 screener_batch_runner.py --all
```

#### 运行指定名称的screener
```bash
python3 screener_batch_runner.py --name main_long
```

#### 测试模式（不发送Discord）
```bash
python3 screener_batch_runner.py --name main_long --no-discord
```

## 📊 运行结果

每个screener会自动：
1. ✅ **爬取数据** - Puppeteer自动爬取TradingView
2. 💾 **保存到数据库** - 存入stock_records表
3. 🧹 **清理旧数据** - 删除10天前的记录
4. 📈 **频率分析** - 统计Top 10股票
5. 🎨 **生成表格图片** - 保存到/tmp/stock-tables/
6. 📤 **Discord通知**（可选）

## 🔧 常用配置

### 启用/禁用Screener

编辑 `screener_config.json`，修改 `enabled` 字段：

```json
{
  "name": "short_stocks",
  "enabled": true,    // 改为true启用
  ...
}
```

### 调整全局设置

```json
{
  "settings": {
    "retention_days": 10,      // 数据保留天数
    "timeout_ms": 120000,      // 爬取超时（毫秒）
    "auto_clean_old_data": true,  // 自动清理旧数据
    "generate_images": true    // 自动生成图片
  }
}
```

## 📚 完整文档

详细说明请查看：`SCREENER_MULTI_URL_GUIDE.md`

## 🎯 典型使用场景

### 场景1: 多个时间框架

```json
{
  "screeners": [
    {
      "name": "daily_signals",
      "url": "https://www.tradingview.com/screener/?interval=1D",
      "source": "daily",
      "direction": "long",
      "enabled": true
    },
    {
      "name": "weekly_signals",
      "url": "https://www.tradingview.com/screener/?interval=1W",
      "source": "weekly",
      "direction": "long",
      "enabled": true
    }
  ]
}
```

### 场景2: 做多做空分开

```json
{
  "screeners": [
    {
      "name": "long_candidates",
      "url": "https://www.tradingview.com/screener/?filter=strong_buy",
      "source": "main",
      "direction": "long",
      "enabled": true
    },
    {
      "name": "short_candidates",
      "url": "https://www.tradingview.com/screener/?filter=strong_sell",
      "source": "short",
      "direction": "short",
      "enabled": true
    }
  ]
}
```

## ⏰ 定时运行（可选）

在您的scheduler或cron中添加：

```python
from screener_batch_runner import ScreenerBatchRunner

async def daily_screener_job():
    runner = ScreenerBatchRunner()
    results = await runner.run_all_enabled(send_discord=True)
    print(f"Completed: {len(results)} screeners")
```

## 💡 提示

- 先用 `--list` 查看配置
- 新screener先设 `enabled=false` 测试
- 用 `--no-discord` 测试避免发送多余通知
- 不同策略用不同的 `source` 值便于区分

---

**快速命令参考**:

| 命令 | 说明 |
|------|------|
| `--list` | 列出所有screeners |
| `--all` | 运行所有启用的 |
| `--name <名称>` | 运行指定screener |
| `--no-discord` | 禁用Discord通知 |

