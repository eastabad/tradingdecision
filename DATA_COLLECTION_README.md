# 📊 数据采集核心模块说明文档

## 📦 打包文件列表

1. **tradingview_service.js** - TradingView微服务（Node.js）
2. **signal_processor.py** - 数据采集编排器（Python）
3. **chart_url_manager.py** - URL池管理器
4. **chart_urls.json** - 图表URL配置
5. **timeframe_mapper.py** - 时间框架映射器

---

## 🏗️ 架构设计

### 分层架构
```
┌─────────────────────────────────────┐
│   应用层 (main.py, webhook等)      │
├─────────────────────────────────────┤
│   编排层 (signal_processor.py)     │
├─────────────────────────────────────┤
│   配置层 (chart_url_manager.py)    │
│          (timeframe_mapper.py)      │
├─────────────────────────────────────┤
│   微服务层 (tradingview_service.js)│
└─────────────────────────────────────┘
```

---

## 📄 文件详解

### 1. tradingview_service.js
**功能**：持久化TradingView数据采集微服务

**关键特性**：
- 常驻进程，session复用（避免重复登录）
- 支持并发采集（最多5个Chart同时运行）
- 自动清理Study/Chart实例（无资源泄漏）
- HTTP接口（端口3001）

**核心API**：
- `GET /health` - 健康检查
- `POST /scrape` - 采集指标数据

**环境变量**：
```bash
TRADINGVIEW_SESSION_ID=你的session_id
TRADINGVIEW_SESSIONID_SIGN=你的sessionid_sign
TRADINGVIEW_COOKIES=完整cookie字符串
DISCORD_WEBHOOK_URL=Discord通知URL（可选）
```

**启动命令**：
```bash
node tradingview_service.js
```

**关键统计**：
```json
{
  "studiesCreated": 38,
  "studiesDeleted": 38,
  "activeStudies": 0,  // 必须保持0，否则有泄漏
  "activeCharts": 0,
  "maxConcurrentCharts": 5
}
```

---

### 2. signal_processor.py
**功能**：数据采集编排器，调用微服务采集数据

**核心方法**：

#### `collect_tradingview_data(symbol, timeframe)`
采集单个时间框架数据
```python
data = await signal_processor.collect_tradingview_data("NASDAQ:AAPL", "15")
# 返回41个指标
```

#### `collect_multi_timeframe_data(symbol, timeframes)`
并发采集多个时间框架
```python
results = await signal_processor.collect_multi_timeframe_data(
    "NASDAQ:COIN",
    ["15", "60", "240"]
)
# 并发采集，速度提升20-40秒
```

**重试机制**：
- 最多3次重试
- 每次重试轮换URL
- 失败后抛出异常

**URL池管理**：
- 全局单例模式
- 线程安全轮询
- 每次采集自动选择下一个URL

---

### 3. chart_url_manager.py
**功能**：管理图表URL池，线程安全轮询

**核心类**：
```python
class ChartURLManager:
    def __init__(self, config_file='chart_urls.json')
    def get_next_url() -> Tuple[str, int]
    def get_all_urls() -> List[str]
```

**使用示例**：
```python
url_manager = ChartURLManager()
url, index = url_manager.get_next_url()
# 返回: ("https://www.tradingview.com/chart/mkVUNRgW/...", 0)
```

**特性**：
- 单例模式（全局共享）
- 线程安全（使用threading.Lock）
- 记录每个URL使用次数

---

### 4. chart_urls.json
**功能**：存储TradingView图表URL配置

**格式**：
```json
{
  "chart_urls": [
    "https://www.tradingview.com/chart/mkVUNRgW/?symbol=NASDAQ:AAPL",
    "https://www.tradingview.com/chart/TGjcIVxo/?symbol=NASDAQ:TSLA",
    "https://www.tradingview.com/chart/Joo0biWO/?symbol=NASDAQ:NVDA",
    "https://www.tradingview.com/chart/VpDgMxod/?symbol=NASDAQ:MSFT",
    "https://www.tradingview.com/chart/DyooFBfn/?symbol=NASDAQ:GOOGL"
  ]
}
```

**注意事项**：
- 每个URL对应一个TradingView图表
- 必须包含指标"@TDindicator ABAD"
- 建议至少配置5个URL（支持最大并发）
- URL必须可访问且指标已加载

---

### 5. timeframe_mapper.py
**功能**：将当前时间框架映射到更高时间框架（HTF）

**映射规则**：
```python
TIMEFRAME_MAPPING = {
    5: 15,      # 5分钟 → 15分钟
    15: 60,     # 15分钟 → 1小时
    30: 120,    # 30分钟 → 2小时
    60: 240,    # 1小时 → 4小时
    240: 'D',   # 4小时 → 日线
    'D': None   # 日线无更高级别
}
```

**使用示例**：
```python
from timeframe_mapper import get_higher_timeframe

htf = get_higher_timeframe(15)
# 返回: 60
```

---

## 🔄 数据采集完整流程

### 场景1：单个时间框架采集
```
1. 应用调用 signal_processor.collect_tradingview_data()
2. signal_processor 从 chart_url_manager 获取URL
3. signal_processor 向 tradingview_service.js 发送HTTP请求
4. 微服务创建Chart → 创建Study → 采集数据
5. 微服务删除Study → 删除Chart
6. 返回41个指标数据给应用
```

### 场景2：多时间框架并发采集
```
1. 应用调用 signal_processor.collect_multi_timeframe_data()
2. 计算需要的时间框架（如：15min, 60min, 240min）
3. 为每个时间框架分配一个URL
4. 使用 asyncio.gather() 并发发送HTTP请求
5. 微服务同时处理3个请求（3个Chart并发运行）
6. 返回3个时间框架的数据（耗时约1-3秒）
```

---

## ⚡ 性能优化

### 并发采集优势
- **顺序采集**：3个时间框架 × 15秒/个 = **45秒**
- **并发采集**：3个时间框架同时进行 = **20秒**
- **性能提升**：**节约25秒（56%）**

### 资源管理
- **Study创建 = Study删除**（无泄漏）
- **Chart创建 = Chart删除**（无泄漏）
- **最大并发Chart数**：5个（受chart_urls.json限制）

---

## 🛠️ 部署要求

### Node.js依赖
```json
{
  "@mathieuc/tradingview": "latest",
  "express": "latest",
  "cors": "latest"
}
```

### Python依赖
```txt
httpx
asyncio
```

### 环境变量（必需）
```bash
TRADINGVIEW_SESSION_ID
TRADINGVIEW_SESSIONID_SIGN
TRADINGVIEW_COOKIES
```

---

## 📊 监控指标

### 健康检查
```bash
curl http://localhost:3001/health
```

### 关键指标
- `activeStudies` - 必须保持0
- `activeCharts` - 必须保持0
- `successRate` - 应该接近100%
- `maxConcurrentCharts` - 正常值1-5

---

## 🐛 故障排查

### 问题1：Study泄漏
**症状**：`activeStudies > 0`
**原因**：Study未正确删除
**解决**：检查cleanup逻辑，确保`study.remove()`被调用

### 问题2：并发采集失败
**症状**：多个时间框架采集返回相同数据
**原因**：URL池不足
**解决**：增加chart_urls.json中的URL数量

### 问题3：微服务断连
**症状**：请求返回500错误
**原因**：TradingView session过期
**解决**：更新环境变量中的session credentials

---

## 📝 开发建议

1. **URL池配置**：建议至少5个URL（支持最大并发）
2. **错误处理**：始终使用try-catch包裹采集调用
3. **资源清理**：确保Study和Chart都被删除
4. **性能监控**：定期检查activeStudies/activeCharts
5. **日志追踪**：保留微服务日志用于调试

---

## 📞 技术支持

如有问题，请检查：
1. TradingView微服务日志
2. /health端点返回的统计数据
3. Python应用日志中的采集错误

---

**版本**: 1.0  
**最后更新**: 2025-11-10  
**兼容性**: Python 3.8+, Node.js 16+
