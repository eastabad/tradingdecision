# Screener定时任务配置

## ⏰ 定时运行时间

Screener系统已配置为自动定时运行，无需手动触发：

| 时间 | 说明 | 时区 |
|------|------|------|
| **9:00 AM** | 早盘扫描 | 纽约东部时间 (America/New_York) |
| **1:00 PM** | 午盘扫描 | 纽约东部时间 (America/New_York) |

## 🔧 技术实现

定时任务使用 **APScheduler** 在FastAPI应用内集成实现。

**配置文件**: `main.py`

**关键代码**:
```python
# 创建调度器
scheduler = AsyncIOScheduler(timezone='America/New_York')

# 早盘扫描 - 9:00 AM
scheduler.add_job(
    scheduled_screener_job,
    trigger=CronTrigger(hour=9, minute=0, timezone='America/New_York'),
    id='screener_morning',
    name='Screener Morning Scan (9:00 AM NY)'
)

# 午盘扫描 - 1:00 PM
scheduler.add_job(
    scheduled_screener_job,
    trigger=CronTrigger(hour=13, minute=0, timezone='America/New_York'),
    id='screener_afternoon',
    name='Screener Afternoon Scan (1:00 PM NY)'
)

scheduler.start()
```

## 📊 自动执行流程

每次定时触发时，系统会自动执行：

```
⏰ 到达指定时间 (9:00 或 13:00 NY时间)
    ↓
📋 读取 screener_config.json
    ↓
🔄 运行所有enabled=true的screeners
    ↓
📊 对每个screener:
    1. Puppeteer爬取TradingView数据
    2. 解析CSV并保存到PostgreSQL
    3. 清理10天前的旧数据
    4. 分析股票频率，识别Top 10
    5. 生成表格图片
    6. 发送到2个Discord频道（含免责声明）
    ↓
✅ 完成，等待下次定时
```

## 📤 Discord通知

**每次运行会发送到2个频道**:
- `DISCORD_SCREENER_LONG_WEBHOOK` (Screener频道1)
- `DISCORD_SCREENER_SHORT_WEBHOOK` (Screener频道2)

**消息内容**:
- 📊 表格图片（所有股票及频率统计）
- 📈 Top 10股票列表
- ⏰ 纽约时间时间戳
- 📊 总股票数
- ⚠️ **免责声明**（SP500&NQ100初选提示）

## 🔍 查看定时任务日志

定时任务运行时会输出详细日志：

```bash
# 查看FastAPI Server日志
cat /tmp/logs/FastAPI_Server_*.log | grep "Scheduled Screener"
```

**预期日志**:
```
⏰ Scheduled Screener Job Started
📊 Step 1: Scraping...
✅ Scraped XX bytes
💾 Step 2: Parsing and saving to database...
✅ Saved XX stocks
🧹 Step 3: Cleaning old data...
📈 Step 4: Analyzing stock frequency...
🎨 Step 5: Generating table image...
📤 Sent to Screener频道1
📤 Sent to Screener频道2
✅ Discord notifications sent to 2/2 channels
✅ Scheduled Screener Job Completed
   Total: 2 screeners
   ✅ Successful: 2
   ❌ Failed: 0
```

## ⚙️ 修改运行时间

如需修改定时时间，编辑 `main.py` 中的配置：

```python
# 修改早盘扫描时间（例如改为8:30）
scheduler.add_job(
    scheduled_screener_job,
    trigger=CronTrigger(hour=8, minute=30, timezone='America/New_York'),
    id='screener_morning',
    name='Screener Morning Scan (8:30 AM NY)'
)
```

**重启服务生效**:
修改后需要重启FastAPI Server workflow。

## 📋 控制运行的Screeners

定时任务会自动运行 `screener_config.json` 中所有 `enabled=true` 的screeners。

**当前配置**:
```json
{
  "screeners": [
    {
      "name": "main_long",
      "enabled": true   // ✅ 会自动运行
    },
    {
      "name": "short_stocks",
      "enabled": true   // ✅ 会自动运行
    },
    {
      "name": "tdindicator_long",
      "enabled": false  // ❌ 不会运行
    }
  ]
}
```

**启用/禁用Screener**:
1. 编辑 `screener_config.json`
2. 修改对应screener的 `enabled` 字段
3. 无需重启，下次定时任务会自动读取新配置

## 🛠️ 手动测试定时任务

无需等待到9:00或13:00，可以手动运行测试：

```bash
# 手动运行所有启用的screeners（模拟定时任务）
python3 screener_batch_runner.py --all

# 或运行指定screener
python3 screener_batch_runner.py --name main_long
```

## 🔧 故障排查

### 问题1: 定时任务未运行

**检查**:
1. 确认FastAPI Server workflow正在运行
2. 查看启动日志是否有调度器错误
3. 检查系统时间是否正确（纽约时区）

**验证调度器状态**:
```bash
# 查看启动日志
cat /tmp/logs/FastAPI_Server_*.log | grep "APScheduler"
```

应该看到：
```
✅ APScheduler initialized with timezone: America/New_York
✅ APScheduler已启动，定时任务已激活
```

### 问题2: Discord通知未发送

**检查**:
1. 确认环境变量已配置
   ```bash
   env | grep DISCORD_SCREENER
   ```
2. 查看运行日志是否有错误
3. 验证webhook URL是否有效

### 问题3: 数据未更新

**检查数据库**:
```sql
-- 查看最近的爬取记录
SELECT scrape_date, source, direction, COUNT(*) as stock_count
FROM stock_records
GROUP BY scrape_date, source, direction
ORDER BY scrape_date DESC
LIMIT 10;
```

## 📊 监控建议

1. **每日检查Discord频道**，确认9:00和13:00都收到通知
2. **定期查看数据库**，确认数据正常累积
3. **监控日志**，留意任何错误或警告信息

## 🎯 最佳实践

1. **保持FastAPI Server运行**：定时任务依赖FastAPI Server
2. **合理配置screeners**：避免启用过多screener导致运行时间过长
3. **定期清理数据**：系统会自动清理10天前的数据
4. **备份配置**：定期备份 `screener_config.json`

## 📚 相关文档

- 多URL配置: `SCREENER_MULTI_URL_GUIDE.md`
- Discord配置: `SCREENER_DISCORD_CONFIG.md`
- 快速开始: `QUICK_START_MULTI_URL.md`

