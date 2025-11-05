# TradingView信号三层智能过滤系统说明文档

## 📋 目录
- [系统架构概览](#系统架构概览)
- [第一层：信号预过滤](#第一层信号预过滤)
- [第二层：ABC评分系统](#第二层abc评分系统)
- [第三层：HTF方向验证](#第三层htf方向验证)
- [最终决策逻辑](#最终决策逻辑)
- [数据采集说明](#数据采集说明)

---

## 系统架构概览

本系统采用**三层智能过滤架构**，对TradingView webhook信号进行多维度验证：

```
TradingView信号 
    ↓
[第一层] 信号预过滤
    ↓
[第二层] ABC评分系统（当前时间框架）
    ↓
[第三层] HTF方向验证（更高时间框架）
    ↓
最终决策：PASS / STRONGPASS / REJECT
```

### 核心特点

- ✅ **平仓信号免过滤**：直接转发，确保及时平仓
- ✅ **并发数据采集**：两个时间框架同时采集，耗时约20-25秒
- ✅ **智能预热机制**：交易时段每13分钟预热，避免冷启动
- ✅ **三层防护**：确保只有高质量信号被转发

---

## 第一层：信号预过滤

### 目标
快速识别平仓信号，避免不必要的数据采集成本。

### 规则逻辑

```python
if sentiment == "flat" or "flat" in action or "close" in action:
    → 直接转发，绕过所有过滤
else:
    → 进入第二层过滤
```

### 判断标准

| 字段 | 值 | 决策 |
|------|-----|------|
| `extras.sentiment` | `"flat"` | ✅ 平仓信号 → 直接转发 |
| `action` | 包含 `"flat"` 或 `"close"` | ✅ 平仓信号 → 直接转发 |
| 其他 | - | ⏭️ 开仓信号 → 进入第二层 |

### 示例

**✅ 平仓信号（直接转发）**
```json
{
  "ticker": "AAPL",
  "action": "flat",
  "extras": {
    "sentiment": "flat"
  }
}
```

**⏭️ 开仓信号（进入过滤）**
```json
{
  "ticker": "AAPL",
  "action": "long",
  "extras": {
    "sentiment": "bullish"
  }
}
```

---

## 第二层：ABC评分系统

### 目标
评估**当前时间框架**信号质量，分配A/B/C评级。

### 评分维度

系统基于**三大维度**进行加权评分：

| 维度 | 权重 | 最大值 | 说明 |
|------|------|--------|------|
| 主图趋势 (Main Trend) | 50% | 6.0 | hull55status, hull20status等 |
| Wave动能 (Wave Momentum) | 40% | 5.0 | Wavematrixtrend, TSIMASTATUS等 |
| 结构位置 (Structure) | 10% | 2.0 | Daily_POC, Weekly_POC等 |

### 核心指标

#### 1. 动能一致性检查（4个指标）

```
TSIHA, TSIMASTATUS, RSIHA, Wavematrixtrend
```

**规则**：至少**3个指标**与信号方向一致

**做多信号 (long)**：
- TSIHA, TSIMASTATUS, RSIHA > 0
- Wavematrixtrend >= 1

**做空信号 (short)**：
- TSIHA, TSIMASTATUS, RSIHA < 0
- Wavematrixtrend <= -1

#### 2. TSI阈值检查

避免超买/超卖区域开仓：

| 信号方向 | TSI阈值 | 目的 |
|----------|---------|------|
| 做多 (long) | TSI < 40.0 | 避免超买区开仓 |
| 做空 (short) | TSI > -35.0 | 避免超卖区开仓 |

#### 3. 评分计算公式

**归一化总分** = 主图趋势分(归一化) × 50% + Wave动能分(归一化) × 40% + 结构位置分(归一化) × 10%

### ABC评级标准

基于**归一化总分**和**检查通过情况**：

```python
if 动能一致性通过 AND TSI阈值通过 AND 总分 > 0.55:
    → A+ (优秀)
elif 动能一致性通过 AND TSI阈值通过:
    → A (良好)
elif 总分 > 0.4:
    → B (及格)
else:
    → C (不及格)
```

| 评级 | 条件 | 转发策略 |
|------|------|----------|
| A+ | 动能✓ + TSI✓ + 总分>0.55 | STRONGPASS |
| A | 动能✓ + TSI✓ | STRONGPASS |
| B | 总分>0.4 | PASS |
| C | 其他 | REJECT |

### 示例计算

**输入数据**：
```json
{
  "TSI": 24.51,
  "TSIHA": -1,
  "TSIMASTATUS": -1,
  "RSIHA": -1,
  "Wavematrixtrend": 2,
  "Daily_POC": 270,
  "Weekly_POC": 267,
  "referencePrice": 180.5
}
```

**评分过程**：
1. 动能一致性：1/4个指标看涨 → ❌ 不通过
2. TSI阈值：24.51 < 40.0 → ✅ 通过
3. 归一化总分：0.0507

**最终评级**：C（动能一致性不通过）

---

## 第三层：HTF方向验证

### 目标
使用**更高时间框架（HTF）**数据验证信号方向，确保顺势交易。

### 时间框架映射

| 当前时间框架 | HTF时间框架 |
|--------------|-------------|
| 15分钟 | 60分钟 |
| 30分钟 | 60分钟 |
| 60分钟 | 240分钟（4小时） |
| 240分钟 | 1440分钟（日线） |

### 规则系统

HTF验证采用**数据库驱动的规则引擎**，支持灵活配置。

#### 规则结构

每条规则包含：
- **方向**：long（做多）或 short（做空）
- **条件列表**：多个条件之间为 AND 关系
- **通过级别**：`pass` 或 `strong_pass`

#### 条件类型

| 字段 | 操作符 | 值 | 示例 |
|------|--------|-----|------|
| TSI | `>`, `<`, `>=`, `<=` | 数值 | `TSI > 0` |
| Wavematrixtrend | `>`, `<`, `>=`, `<=` | 数值 | `Wavematrixtrend >= 1` |
| hull55status | `==` | 1, -1, 0 | `hull55status == 1` |
| MAlongtermtrend | `==` | 字符串 | `MAlongtermtrend == 'uptrend'` |

#### 规则匹配逻辑

```python
# OR逻辑：任意一个规则匹配即可放行
for rule in direction_rules:
    # AND逻辑：规则内所有条件必须全部满足
    if all_conditions_met(rule.conditions):
        if rule.pass_level == 'strong_pass':
            return STRONG_PASS
        else:
            return PASS

# 如果没有任何规则匹配
return REJECT
```

### 示例规则

**规则1：做多强趋势规则**
```json
{
  "rule_name": "多头强趋势",
  "direction": "long",
  "pass_level": "strong_pass",
  "conditions": [
    {"field": "TSI", "operator": ">", "value": 0},
    {"field": "Wavematrixtrend", "operator": ">=", "value": 1},
    {"field": "hull55status", "operator": "==", "value": 1}
  ]
}
```

**规则2：做空强趋势规则**
```json
{
  "rule_name": "空头强趋势",
  "direction": "short",
  "pass_level": "strong_pass",
  "conditions": [
    {"field": "TSI", "operator": "<", "value": 0},
    {"field": "Wavematrixtrend", "operator": "<=", "value": -1},
    {"field": "hull55status", "operator": "==", "value": -1}
  ]
}
```

### HTF评估流程

```
1. 采集HTF数据（如15分钟信号 → 采集60分钟数据）
2. 从数据库加载匹配方向的激活规则
3. 逐个检查规则条件（OR逻辑）
4. 找到匹配规则 → 返回对应通过级别
5. 没有匹配 → REJECT
```

---

## 最终决策逻辑

系统根据三层过滤结果综合决策：

### 决策矩阵

| 第一层 | 第二层 | 第三层 | 最终决策 | 是否转发 |
|--------|--------|--------|----------|----------|
| 平仓信号 | - | - | **FORWARDED_FLAT** | ✅ 是 |
| 开仓 | C | - | **REJECT** | ❌ 否 |
| 开仓 | A/A+ | REJECT | **REJECT** | ❌ 否 |
| 开仓 | A/A+ | STRONG_PASS | **STRONGPASS** | ✅ 是 |
| 开仓 | A/A+ | PASS | **STRONGPASS** | ✅ 是 |
| 开仓 | B | PASS | **PASS** | ✅ 是 |
| 开仓 | B | STRONG_PASS | **PASS** | ✅ 是 |

### 特殊情况处理

#### 数据采集失败

| 失败场景 | 处理策略 |
|----------|----------|
| 当前时间框架采集失败 | REJECT（无法评级） |
| HTF采集失败 | REJECT（无法验证方向） |
| 两者都失败 | REJECT（数据不足） |

#### 超时保护

- 单次采集超时：90秒（应对冷启动）
- 总处理超时：约90秒（并发模式）
- 超时后自动切换URL重试（最多3次）

---

## 数据采集说明

### 采集方式

**并发采集模式**（默认启用）：
- 当前时间框架和HTF同时采集
- 使用 `asyncio.gather()` 并发执行
- 总耗时：约20-25秒（取两者最长）

**采集参数**：
- 数据范围：最近2根K线
- 采集时长：20秒
- 超时设置：90秒
- 默认指标：`@TDindicator ABAD`

### 股票池交易所匹配

系统按优先级匹配交易所：

1. **股票池数据库**（最高优先级）
2. Webhook提供的`exchange`字段
3. 默认`NASDAQ`

示例：
```python
# AAPL在股票池中 → NASDAQ:AAPL
# TSLA不在股票池 → 使用webhook的exchange或默认NASDAQ
```

### 智能预热机制

**目的**：避免冷启动导致首次采集超时

**策略**：
- **交易时段** (8:30-17:30 ET)：每13分钟预热
- **非交易时段**：每60分钟预热
- **预热对象**：NASDAQ:AAPL 15分钟数据

**效果**：
- 保持TradingView连接活跃
- 避免首次信号超时
- 不保存数据库，仅预热

---

## 完整示例

### 示例1：做多信号通过

**输入信号**：
```json
{
  "ticker": "AAPL",
  "action": "long",
  "timeframe": "15",
  "price": 225.50
}
```

**过滤流程**：

**第一层：预过滤**
```
action = "long" → 开仓信号 → 进入第二层
```

**第二层：ABC评分**
```
采集AAPL 15分钟数据：
- TSI = 28.5
- TSIHA = 1, TSIMASTATUS = 1, RSIHA = 1
- Wavematrixtrend = 2

动能一致性：4/4个指标看涨 → ✅ 通过
TSI阈值：28.5 < 40.0 → ✅ 通过
归一化总分：0.68

评级：A+ (STRONGPASS)
```

**第三层：HTF验证**
```
采集AAPL 60分钟数据：
- TSI = 15.2
- Wavematrixtrend = 1
- hull55status = 1

匹配规则：「多头强趋势」→ STRONG_PASS
```

**最终决策**：**STRONGPASS** ✅ **转发到目标API**

---

### 示例2：做多信号被拒绝

**输入信号**：
```json
{
  "ticker": "TSLA",
  "action": "long",
  "timeframe": "15",
  "price": 180.50
}
```

**过滤流程**：

**第一层：预过滤**
```
action = "long" → 开仓信号 → 进入第二层
```

**第二层：ABC评分**
```
采集TSLA 15分钟数据：
- TSI = 8.45
- TSIHA = 1, TSIMASTATUS = 1, RSIHA = -1
- Wavematrixtrend = 2

动能一致性：3/4个指标看涨 → ✅ 通过
TSI阈值：8.45 < 40.0 → ✅ 通过
归一化总分：0.438

评级：B (PASS)
```

**第三层：HTF验证**
```
采集TSLA 60分钟数据：
- TSI = -0.45
- Wavematrixtrend = -1
- hull55status = -1

检查规则：
- 多头规则 → TSI < 0 → ❌ 不匹配
- 没有其他规则匹配

HTF决策：REJECT（未匹配任何long规则）
```

**最终决策**：**REJECT** ❌ **不转发**

---

## 系统配置

### 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `ENABLE_PARALLEL_COLLECTION` | `true` | 启用并发采集 |
| `MAX_CONCURRENT_SIGNALS` | `5` | 线程池最大并发数 |
| `TARGET_API_URL` | - | 目标API转发地址 |

### 数据库表

- `signal_events`：信号记录
- `filter_results`：过滤结果
- `filter_rules`：HTF规则配置
- `pre_filter_config`：预过滤配置

---

## 监控与日志

### 关键日志标识

- `🔥 [预热]`：预热任务运行
- `🔍 第一层过滤`：预过滤阶段
- `⭐ 第二层：ABC评分`：当前时间框架评分
- `🔍 第三层：HTF方向验证`：更高时间框架验证
- `✅ 信号转发成功`：最终转发成功
- `❌ 拒绝信号`：过滤拒绝

### 性能指标

- 预热采集：约20秒
- 单次信号处理（并发）：约20-25秒
- 单次信号处理（顺序）：约40-45秒
- 冷启动首次采集：45-70秒

---

## 总结

**三层过滤系统**确保：
1. ✅ 平仓信号**及时执行**
2. ✅ 开仓信号经过**严格验证**
3. ✅ 只有**高质量信号**被转发
4. ✅ **智能预热**避免超时
5. ✅ **并发采集**提升性能

**设计理念**：宁可错过机会，不可冒险开仓。
