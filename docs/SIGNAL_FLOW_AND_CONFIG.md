# TradingView信号分流与配置文档

## 📊 数据采集配置（已更新）

### ⏱️ 时间配置

| 配置项 | 原值 | 新值 | 说明 |
|-------|------|------|------|
| **数据收集时间** | 15秒 | **20秒** | TradingView实时数据采集等待时间 |
| **脚本全局超时** | 25秒 | **30秒** | Node.js脚本超时（duration + 10秒缓冲） |
| **进程执行超时** | 45秒 | **60秒** | Python subprocess超时时间 |

### 🔄 URL重试机制

#### 配置参数
- **最大重试次数**：3次（使用3个不同的Chart URL）
- **URL池大小**：5个URL（从chart_urls.json加载）
- **轮询方式**：Round-Robin（顺序轮换）
- **线程安全**：ChartURLPool单例模式

#### URL池配置
文件位置：`chart_urls.json`
- 当前配置：5个TradingView图表URL
- 每次数据采集最多尝试3个URL（由max_url_attempts控制）
- 池中有5个URL足够支持3次重试 + 轮换使用

#### 失败场景处理
系统会在以下情况自动切换URL重试：

| 失败类型 | 检测条件 | 重试动作 |
|---------|---------|---------|
| ⏰ **超时** | subprocess.TimeoutExpired (60秒) | 记录Chart ID → 下一个URL |
| ❌ **执行失败** | returncode != 0 | 记录Chart ID → 下一个URL |
| 📭 **无输出** | 空stdout | 记录Chart ID → 下一个URL |
| 🔧 **JSON解析失败** | 无法解析JSON | 记录Chart ID → 下一个URL |
| 📊 **未找到指标** | studies字段为空 | 记录Chart ID → 下一个URL |
| 📉 **指标数量不足** | 指标数 < 10 | 记录Chart ID → 下一个URL |
| ⚠️ **其他异常** | 任何Exception | 记录Chart ID → 下一个URL |

---

## 🚦 信号分流逻辑（完整流程）

### 第一步：信号类型分拣 (Signal Triage)

服务器收到信号后，首先检查：**"是平仓信号吗？"**

#### 判断依据
- JSON字段 `sentiment: "flat"`，或
- `action` 包含 "flat"/"close" 关键字

```javascript
// 平仓信号示例
{
  "ticker": "AAPL",
  "sentiment": "flat",  // ← 平仓信号标识
  "action": "close"
}
```

---

### 第二步：执行路径分流 (Execution Path Forking)

根据信号类型，流程进入两个不同的处理路径：

#### 🔵 **路径 A：平仓信号**（sentiment: "flat"）

```
平仓信号 → 直接转发到TARGET_API → 发送Discord通知 → 完成
```

**特点**：
- ⚡ **直接转发**：绕过所有过滤，无需任何审核
- 🎯 **最高优先级**：立即发送到执行系统
- 📢 **必发通知**：同时发送Discord通知
- ✅ **状态**：completed

**代码位置**：`signal_processor.py` 第456-483行

---

#### 🟢 **路径 B：开仓信号**（非平仓信号）

```
开仓信号 → 两阶段过滤 → 决策判断 → 转发/拒绝 → Discord通知 → 完成
```

##### **阶段1：当前级别ABC评分**

1. **数据采集**（当前时间框架，如15分钟）
   - 从TradingView实时采集指标数据
   - 最多3次URL重试
   - 如果失败 → 只发Discord通知，不转发API ⚠️

2. **ABC评级计算**
   - 检查动能一致性（TSI, TSIHA, RSIHA）
   - 检查TSI阈值（避免超买/超卖）
   - 计算归一化总分
   - 输出评级：A+/A（优秀）、B（良好）、C（一般）

##### **阶段2：HTF方向验证**

1. **时间框架映射**
   - 15分钟 → 60分钟
   - 60分钟 → 240分钟（4小时）
   - 等等...

2. **HTF数据采集**
   - 从TradingView实时采集HTF指标数据
   - 最多3次URL重试
   - 如果失败 → 只发Discord通知，不转发API ⚠️

3. **方向验证（使用数据库规则）**
   - 映射方向：`buy → long`, `sell → short`
   - 查询数据库filter_rules表
   - 匹配规则条件（JSONB格式）
   - 输出决策：`strongpass` > `pass` > `reject`

##### **最终决策**

| 决策结果 | 转发到API? | Discord通知? | 状态 |
|---------|-----------|-------------|------|
| **strongpass** | ✅ 是 | ✅ 是 | completed |
| **pass** | ✅ 是 | ✅ 是 | completed |
| **reject** | ❌ 否 | ✅ 是 | completed |
| **data_collection_failed** | ❌ 否 | ✅ 是（错误通知）| completed |

---

### 第三步：数据采集失败处理（新增）⭐

#### 场景1：阶段1数据采集失败（当前级别）

```
采集失败（3次URL重试后）
  ↓
保存失败原因到数据库
  ↓
发送Discord通知（说明数据采集失败）
  ↓
❌ 不转发到TARGET_API
  ↓
标记状态为 completed
```

**决策字段**：`data_collection_failed`  
**原因**：`数据采集失败（3次URL重试后）：无法采集 {symbol} 的 {timeframe} 分钟数据`

#### 场景2：阶段2数据采集失败（HTF级别）

```
阶段1成功（已有ABC评级）
  ↓
采集HTF数据失败（3次URL重试后）
  ↓
保存当前级别数据 + 失败原因到数据库
  ↓
发送Discord通知（包含ABC评级 + HTF采集失败说明）
  ↓
❌ 不转发到TARGET_API
  ↓
标记状态为 completed
```

**决策字段**：`data_collection_failed`  
**原因**：`数据采集失败（3次URL重试后）：无法采集 {symbol} 的 {timeframe} 分钟HTF数据`

**代码位置**：
- `signal_processor.py` 第563-589行（阶段1失败处理）
- `signal_processor.py` 第621-658行（阶段2失败处理）

---

### 第四步：统一Discord通知

**所有信号**（无论哪条路径）都会发送Discord通知：

| 信号类型 | 通知内容 |
|---------|---------|
| **平仓信号** | ticker, action, 价格, "平仓信号，直接转发" |
| **开仓通过** | ticker, action, ABC评级, HTF决策, 匹配规则 |
| **开仓拒绝** | ticker, action, ABC评级, HTF决策="reject" |
| **采集失败** | ticker, action, 失败阶段, 重试次数 |

**代码位置**：`signal_processor.py` 第660行

---

## 📋 信号处理状态

### 数据库状态字段

| 状态 | 说明 | 示例场景 |
|------|------|---------|
| **pending** | 信号已接收，等待处理 | 刚保存到数据库 |
| **processing** | 正在处理中 | 正在采集数据/计算评级 |
| **completed** | 处理完成 | 所有路径的最终状态 |
| **failed** | 处理失败（异常） | 系统错误、代码bug等 |

**注意**：数据采集失败（3次重试后）状态是 **completed**，不是 failed！

### 决策字段 (final_decision)

| 决策值 | 说明 | 转发API? |
|--------|------|---------|
| **forwarded_flat** | 平仓信号，已转发 | ✅ |
| **strongpass** | 开仓信号，强烈通过 | ✅ |
| **pass** | 开仓信号，通过 | ✅ |
| **reject** | 开仓信号，拒绝 | ❌ |
| **reject_prefilter** | 预过滤拒绝 | ❌ |
| **data_collection_failed** | 数据采集失败 | ❌ |

---

## 🔍 完整流程图

```
Webhook信号接收
    |
    ├─── sentiment: "flat"? ─── 是 ──→ 直接转发API ─→ Discord通知 ─→ 完成
    |
    └─── 否 (开仓信号)
           |
           ├─→ 阶段1：采集当前级别数据 (20秒采集, 60秒超时, 最多3次URL重试)
           |      |
           |      ├─→ 成功 ─→ 计算ABC评级
           |      |
           |      └─→ 失败（3次重试后）─→ Discord通知 ─→ ❌不转发 ─→ 完成
           |
           ├─→ 阶段2：采集HTF数据 (20秒采集, 60秒超时, 最多3次URL重试)
           |      |
           |      ├─→ 成功 ─→ HTF方向验证 (数据库规则)
           |      |
           |      └─→ 失败（3次重试后）─→ Discord通知 ─→ ❌不转发 ─→ 完成
           |
           ├─→ 最终决策
           |      |
           |      ├─→ pass/strongpass ─→ ✅转发API ─→ Discord通知 ─→ 完成
           |      |
           |      └─→ reject ─→ ❌不转发 ─→ Discord通知 ─→ 完成
```

---

## 🎯 关键配置文件

| 文件 | 说明 |
|------|------|
| `signal_processor.py` | 主处理逻辑（698行：超时60秒，751行：采集20秒）|
| `chart_urls.json` | URL池配置（10个Chart URLs）|
| `intelligent_filter.py` | ABC评级计算逻辑 |
| `database_schema.sql` | filter_rules表（HTF验证规则）|

---

## 📌 注意事项

1. **平仓信号优先级最高**：绕过所有过滤，直接转发
2. **开仓信号必须两阶段都通过**：ABC评级 + HTF验证
3. **数据采集失败不转发**：3次URL重试都失败后，只发Discord通知
4. **所有信号都发Discord通知**：无论转发与否，必发通知
5. **URL池线程安全**：支持多并发处理信号
6. **状态completed不代表成功**：可能是reject或data_collection_failed

---

**文档版本**: v2.0  
**最后更新**: 2025-11-04  
**配置生效**: FastAPI Server已重启，所有修改已生效
