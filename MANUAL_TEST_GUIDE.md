# 手动测试评分流程详细说明文档

## 📋 文档概述

本文档详细说明**手动信号测试**功能的完整评分流程，特别是**HTF（高时间框架）验证**的详细规则和逻辑。

---

## 📚 目录

1. [功能概述](#功能概述)
2. [输入参数说明](#输入参数说明)
3. [完整评分流程](#完整评分流程)
4. [第一层：预过滤](#第一层预过滤)
5. [第二层：ABC评分详解](#第二层abc评分详解)
6. [第三层：HTF方向验证详解](#第三层htf方向验证详解)
7. [最终决策逻辑](#最终决策逻辑)
8. [返回结果说明](#返回结果说明)
9. [实战案例分析](#实战案例分析)

---

## 功能概述

### 用途

手动测试功能允许您：
- ✅ 模拟交易信号，无需实际webhook
- ✅ 查看完整的三层过滤流程
- ✅ 验证规则配置是否正确
- ✅ 测试新规则的效果
- ✅ 调试信号被拒绝的原因

### 访问方式

- **页面**：`/manual-test`
- **API**：`POST /api/manual-test`

### 关键特点

- 🚀 **并发数据采集**：当前时间框架和HTF同时采集（20-25秒）
- 📊 **完整流程模拟**：与真实webhook信号完全一致
- 🔍 **详细结果展示**：每一层过滤的详细信息
- ⚡ **不保存数据库**：测试数据不会污染生产数据
- 📤 **不转发信号**：仅模拟，不会实际转发到目标API

---

## 输入参数说明

### 必填参数

| 参数 | 类型 | 说明 | 示例 |
|------|------|------|------|
| **ticker** | String | 股票代码 | `AAPL`, `TSLA`, `UNH` |
| **action** | String | 操作方向 | `long`（做多）或 `short`（做空） |
| **reference_price** | Float | 参考价格 | `225.50` |
| **timeframe** | String | 时间框架（分钟） | `15`, `60`, `240` |

### 可选参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| **indicator_filter** | String | `@TDindicator ABAD` | 指标过滤器 |

### 示例请求

```json
{
  "ticker": "AAPL",
  "action": "long",
  "reference_price": 225.50,
  "timeframe": "15",
  "indicator_filter": "@TDindicator ABAD"
}
```

---

## 完整评分流程

### 流程图

```
用户输入参数
    ↓
[第0步] 构造模拟信号数据
    ↓
[第1层] 预过滤
    ├─ 平仓信号 → 直接PASS（绕过后续）
    └─ 开仓信号 → 进入第2层
        ↓
[数据采集] 并发采集两个时间框架
    ├─ 当前时间框架（如15分钟）
    └─ HTF时间框架（如60分钟）
        ↓
[第2层] ABC评分（当前时间框架）
    ├─ A+/A → STRONGPASS
    ├─ B → PASS
    └─ C → REJECT（结束）
        ↓
[第3层] HTF方向验证
    ├─ STRONGPASS → 继续
    ├─ PASS → 继续
    └─ REJECT → 拒绝（结束）
        ↓
[最终决策] 综合评定
    ├─ STRONGPASS → 转发
    ├─ PASS → 转发
    └─ REJECT → 不转发
```

### 时间消耗

| 阶段 | 耗时 | 说明 |
|------|------|------|
| 预过滤 | <0.1秒 | 快速判断 |
| 并发数据采集 | **20-25秒** | 两个时间框架同时采集 |
| ABC评分计算 | <0.1秒 | 计算评分 |
| HTF规则匹配 | <0.5秒 | 数据库规则查询 |
| **总耗时** | **约20-25秒** | |

---

## 第一层：预过滤

### 目的

快速识别**平仓信号**，避免不必要的数据采集成本。

### 判断逻辑

```python
# 检查signal_data中的字段
sentiment = extras.get('sentiment', '').lower()
action = signal_data.get('action', '').lower()

# 判断是否为平仓信号
is_close_signal = (
    sentiment == 'flat' or 
    'flat' in action or 
    'close' in action
)

if is_close_signal:
    → 直接PASS，绕过所有后续过滤
else:
    → 进入第二层过滤
```

### 决策结果

| 情况 | 决策 | 后续流程 |
|------|------|----------|
| sentiment=`flat` | **PASS** | 直接结束，标记为平仓信号 |
| action包含`flat`或`close` | **PASS** | 直接结束，标记为平仓信号 |
| 其他（开仓信号） | **PASS** | 进入第二层过滤 |

### 示例

**平仓信号**：
```json
{
  "ticker": "AAPL",
  "action": "flat",
  "extras": {
    "sentiment": "flat"
  }
}
```
→ **结果**：预过滤PASS，标记为平仓信号，**不进行ABC评分和HTF验证**

**开仓信号**：
```json
{
  "ticker": "AAPL",
  "action": "long",
  "extras": {
    "sentiment": "bullish"
  }
}
```
→ **结果**：预过滤PASS，进入第二层过滤

---

## 第二层：ABC评分详解

### 目的

评估**当前时间框架**的信号质量，分配A+/A/B/C评级。

### 数据采集

**采集参数**：
- **Symbol**：`NASDAQ:AAPL`（从股票池自动匹配交易所）
- **时间框架**：用户输入的timeframe（如15分钟）
- **采集时长**：20秒
- **超时设置**：90秒
- **指标过滤**：`@TDindicator ABAD`

**采集内容**：
- 46个TradingView指标值
- 最新2根K线的指标数据

**示例采集数据**：
```json
{
  "TSI": 28.51,
  "TSIHA": 1,
  "TSIMASTATUS": 1,
  "RSIHA": 1,
  "Wavematrixtrend": 2,
  "Final_maintrendScore": 5,
  "hull55status": 1,
  "hull20status": 1,
  "Daily_POC": 270.5,
  "Weekly_POC": 267.3,
  "referencePrice": 225.50,
  ...
}
```

### 评分维度

#### 1. 动能一致性检查（4个指标）

**检查指标**：
- TSIHA（1=看涨，-1=看跌）
- TSIMASTATUS（1=看涨，-1=看跌）
- RSIHA（1=看涨，-1=看跌）
- Wavematrixtrend（2=强势上涨，1=上涨，-1=下跌，-2=强势下跌）

**规则**：
- 做多信号：至少**3个指标**看涨（值>0）
- 做空信号：至少**3个指标**看跌（值<0）

**示例**（做多信号）：
```json
{
  "TSIHA": 1,          // ✅ 看涨
  "TSIMASTATUS": 1,    // ✅ 看涨
  "RSIHA": 1,          // ✅ 看涨
  "Wavematrixtrend": 2 // ✅ 强势上涨
}
```
→ **结果**：4/4个指标看涨 → ✅ **动能一致性通过**

---

#### 2. TSI阈值检查

**目的**：避免在超买/超卖区域开仓

**规则**：

| 信号方向 | TSI阈值 | 目的 |
|----------|---------|------|
| 做多（long） | TSI < 40.0 | 避免超买区开仓 |
| 做空（short） | TSI > -38.5 | 避免超卖区开仓 |

**示例**：
```json
{
  "action": "long",
  "TSI": 28.51
}
```
→ 28.51 < 40.0 → ✅ **TSI阈值通过**

---

#### 3. 三维度加权评分

**评分公式**：
```
归一化总分 = 主图趋势分(归一化) × 50% 
            + Wave动能分(归一化) × 40% 
            + 结构位置分(归一化) × 10%
```

**权重配置**：

| 维度 | 权重 | 最大原始分 | 包含指标 |
|------|------|------------|----------|
| 主图趋势 | 50% | 6.0 | Final_maintrendScore（6个趋势指标总分） |
| Wave动能 | 40% | 5.0 | Wavematrixtrend, TSIMASTATUS等 |
| 结构位置 | 10% | 2.0 | Daily_POC, Weekly_POC等 |

**归一化过程**：
```python
# 1. 计算原始分数
main_trend_raw = Final_maintrendScore  # 范围: -6 ~ +6
wave_raw = Wavematrixtrend值 + TSIMASTATUS等  # 范围: -5 ~ +5
structure_raw = POC位置分析  # 范围: -2 ~ +2

# 2. 归一化（转换为-1到+1）
main_trend_normalized = main_trend_raw / 6.0
wave_normalized = wave_raw / 5.0
structure_normalized = structure_raw / 2.0

# 3. 加权求和
normalized_total_score = (
    main_trend_normalized * 0.50 +
    wave_normalized * 0.40 +
    structure_normalized * 0.10
)
```

**示例计算**：
```json
{
  "Final_maintrendScore": 5,
  "Wavematrixtrend": 2,
  "TSIMASTATUS": 1,
  "Daily_POC": 270.5,
  "referencePrice": 225.50
}
```

计算过程：
```
主图趋势归一化 = 5 / 6.0 = 0.833
Wave动能归一化 = (计算后) = 0.85
结构位置归一化 = (计算后) = 0.4

归一化总分 = 0.833 × 0.50 + 0.85 × 0.40 + 0.4 × 0.10
          = 0.4165 + 0.34 + 0.04
          = 0.7965
```

---

### ABC评级标准

**评级规则**：

```python
if 动能一致性通过 AND TSI阈值通过 AND 归一化总分 > 0.55:
    → A+ (优秀+)
elif 动能一致性通过 AND TSI阈值通过:
    → A (优秀)
elif 归一化总分 > 0.4:
    → B (及格)
else:
    → C (不及格)
```

**详细标准表**：

| 评级 | 动能一致性 | TSI阈值 | 归一化总分 | 决策 |
|------|------------|---------|------------|------|
| **A+** | ✅ 通过 | ✅ 通过 | > 0.55 | STRONGPASS |
| **A** | ✅ 通过 | ✅ 通过 | 任意 | STRONGPASS |
| **B** | 任意 | 任意 | > 0.4 | PASS |
| **C** | 任意 | 任意 | ≤ 0.4 | REJECT |

**特殊情况**：
- 如果动能一致性或TSI阈值**未通过**，最高只能得B级
- C级评分直接**REJECT**，不进入HTF验证

### 返回结果示例

```json
{
  "abc_rating": {
    "decision": "STRONGPASS",
    "reason": "归一化总分=0.7965, 动能一致性✓(4/4个指标看涨), TSI阈值✓(TSI=28.51 < 40)",
    "a_count": 2,
    "b_count": 0,
    "c_count": 0,
    "indicator_count": 46,
    "collection_time": 20.71
  }
}
```

---

## 第三层：HTF方向验证详解

### 目的

使用**更高时间框架（HTF）**数据验证信号方向，确保顺势交易。

### HTF时间框架映射

**自动映射规则**：

| 当前时间框架 | HTF时间框架 | 倍数 |
|--------------|-------------|------|
| 1分钟 | 5分钟 | 5倍 |
| 5分钟 | 15分钟 | 3倍 |
| **15分钟** | **60分钟** | **4倍** |
| 30分钟 | 60分钟 | 2倍 |
| **60分钟** | **240分钟（4小时）** | **4倍** |
| **240分钟** | **1440分钟（日线）** | **6倍** |

**示例**：
- 用户输入：15分钟
- 系统自动选择：60分钟作为HTF

### HTF数据采集

**采集参数**：
- **Symbol**：与当前时间框架相同（如`NASDAQ:AAPL`）
- **时间框架**：HTF映射值（如60分钟）
- **采集时长**：20秒
- **超时设置**：90秒
- **指标过滤**：`@TDindicator ABAD`

**并发采集**：
- 当前时间框架和HTF**同时采集**
- 总耗时约20-25秒（取两者最长）

**示例HTF数据**：
```json
{
  "TSI": 15.23,
  "TSIHA": 1,
  "TSIMASTATUS": 1,
  "Wavematrixtrend": 1,
  "Final_maintrendScore": 4,
  "hull55status": 1,
  "hull20status": 1,
  "RSI": 58.2,
  ...
}
```

### HTF规则匹配逻辑

#### 规则来源

- **数据库表**：`filter_rules`
- **激活规则**：`is_active = true`
- **方向过滤**：只检查匹配信号方向的规则

**示例SQL**：
```sql
SELECT * FROM filter_rules 
WHERE is_active = true 
  AND direction = 'long'  -- 做多信号
ORDER BY priority ASC;
```

#### 规则结构

每条规则包含：

| 字段 | 说明 | 示例 |
|------|------|------|
| `rule_name` | 规则名称 | `stronglong-trend-ultra` |
| `direction` | 方向 | `long` 或 `short` |
| `conditions` | 条件列表（AND关系） | `[{field, operator, value}, ...]` |
| `pass_level` | 通过级别 | `strongpass` 或 `pass` |
| `priority` | 优先级 | `10`, `100` 等 |

**示例规则**：
```json
{
  "rule_name": "stronglong-trend-ultra",
  "direction": "long",
  "pass_level": "strongpass",
  "priority": 100,
  "conditions": [
    {"field": "Final_maintrendScore", "operator": ">=", "value": 5},
    {"field": "TSI", "operator": "<", "value": 40},
    {"field": "RSI", "operator": "<", "value": 75}
  ]
}
```

#### 条件评估

**支持的操作符**：

| 操作符 | 含义 | 示例 |
|--------|------|------|
| `>` | 大于 | `TSI > 0` |
| `<` | 小于 | `TSI < 40` |
| `>=` | 大于等于 | `Final_maintrendScore >= 5` |
| `<=` | 小于等于 | `Final_maintrendScore <= -4` |
| `==` | 等于 | `Wavematrixtrend == 2` |

**条件匹配**：
```python
def evaluate_condition(condition, htf_data):
    field = condition['field']
    operator = condition['operator']
    value = condition['value']
    
    actual_value = htf_data.get(field)
    
    if operator == '>':
        return actual_value > value
    elif operator == '<':
        return actual_value < value
    elif operator == '>=':
        return actual_value >= value
    elif operator == '<=':
        return actual_value <= value
    elif operator == '==':
        return actual_value == value
```

#### 规则匹配流程

```python
# 1. 加载所有激活的规则
all_rules = get_all_filter_rules(active_only=True)

# 2. 过滤出匹配方向的规则
direction_rules = [r for r in all_rules if r['direction'] == signal_direction]

# 3. 逐个检查规则（OR逻辑）
for rule in direction_rules:
    conditions = rule['conditions']
    
    # 4. 检查该规则的所有条件（AND逻辑）
    if all(evaluate_condition(c, htf_data) for c in conditions):
        # 5. 规则匹配成功！
        if rule['pass_level'] == 'strongpass':
            return STRONGPASS, f"匹配规则「{rule['rule_name']}」"
        else:
            return PASS, f"匹配规则「{rule['rule_name']}」"

# 6. 没有任何规则匹配
return REJECT, "未匹配任何规则"
```

### HTF决策级别

| HTF决策 | 含义 | 影响 |
|---------|------|------|
| **STRONGPASS** | 强力通过 | 与ABC评级结合产生最终STRONGPASS |
| **PASS** | 普通通过 | 与ABC评级结合产生PASS或STRONGPASS |
| **REJECT** | 拒绝 | 直接拒绝信号，不管ABC评级 |

### 完整示例

**输入**：
- 信号方向：`long`（做多）
- HTF时间框架：60分钟

**HTF数据**：
```json
{
  "Final_maintrendScore": 5,
  "TSI": 28.5,
  "RSI": 68.2,
  "TSIHA": 1,
  "TSIMASTATUS": 1,
  "Wavematrixtrend": 2
}
```

**规则匹配过程**：

**检查规则1**：`stronglong-trend-ultra`
```json
{
  "conditions": [
    {"field": "Final_maintrendScore", "operator": ">=", "value": 5},
    {"field": "TSI", "operator": "<", "value": 40},
    {"field": "RSI", "operator": "<", "value": 75}
  ],
  "pass_level": "strongpass"
}
```

条件评估：
```
Final_maintrendScore >= 5  → 5 >= 5   ✅ 通过
TSI < 40                   → 28.5 < 40 ✅ 通过
RSI < 75                   → 68.2 < 75 ✅ 通过
```

**结果**：✅ **所有条件满足** → **STRONGPASS**

**返回**：
```json
{
  "htf_filter": {
    "decision": "STRONGPASS",
    "reason": "匹配规则「stronglong-trend-ultra」(级别:strongpass, 3个条件)",
    "htf_timeframe": "60",
    "htf_direction": "long",
    "signal_direction": "long",
    "direction_match": true,
    "collection_time": 20.71
  }
}
```

---

## 最终决策逻辑

### 决策矩阵

系统综合**ABC评级**和**HTF决策**得出最终结论：

| ABC评级 | HTF决策 | 最终决策 | 是否转发 |
|---------|---------|----------|----------|
| A+/A | STRONGPASS | **STRONGPASS** | ✅ 是 |
| A+/A | PASS | **STRONGPASS** | ✅ 是 |
| A+/A | REJECT | **REJECT** | ❌ 否 |
| B | STRONGPASS | **PASS** | ✅ 是 |
| B | PASS | **PASS** | ✅ 是 |
| B | REJECT | **REJECT** | ❌ 否 |
| C | 任意 | **REJECT** | ❌ 否 |

### 决策代码

```python
# 最终决策逻辑
if abc_decision == 'REJECT':
    final_decision = 'REJECT'
    will_forward = False

elif htf_decision == 'REJECT':
    final_decision = 'REJECT'
    will_forward = False

elif abc_decision == 'STRONGPASS':  # A+/A
    if htf_decision in ['STRONGPASS', 'PASS']:
        final_decision = 'STRONGPASS'
        will_forward = True
    else:
        final_decision = 'REJECT'
        will_forward = False

elif abc_decision == 'PASS':  # B
    if htf_decision in ['STRONGPASS', 'PASS']:
        final_decision = 'PASS'
        will_forward = True
    else:
        final_decision = 'REJECT'
        will_forward = False
```

### 特殊情况

#### 数据采集失败

| 失败场景 | 最终决策 | 原因 |
|----------|----------|------|
| 当前时间框架采集失败 | **REJECT** | 无法计算ABC评分 |
| HTF采集失败 | **REJECT** | 无法验证HTF方向 |
| 两者都失败 | **REJECT** | 数据完全不足 |

#### 超时处理

- 单次采集超时：90秒
- 自动切换URL重试（最多5个URL）
- 超时后返回REJECT

---

## 返回结果说明

### 完整返回结构

```json
{
  "success": true,
  "data": {
    "symbol": "AAPL",
    "action": "long",
    "reference_price": 225.50,
    "timeframe": "15",
    
    "pre_filter": {
      "decision": "PASS",
      "reason": "开仓信号，继续过滤流程",
      "analysis": {
        "sentiment": "",
        "action": "long",
        "is_close_signal": false
      }
    },
    
    "abc_rating": {
      "decision": "STRONGPASS",
      "reason": "归一化总分=0.7965, 动能一致性✓(4/4个指标看涨), TSI阈值✓(TSI=28.51 < 40)",
      "a_count": 2,
      "b_count": 0,
      "c_count": 0,
      "indicator_count": 46,
      "collection_time": 20.71
    },
    
    "htf_filter": {
      "decision": "STRONGPASS",
      "reason": "匹配规则「stronglong-trend-ultra」(级别:strongpass, 3个条件)",
      "htf_timeframe": "60",
      "htf_direction": "long",
      "signal_direction": "long",
      "direction_match": true,
      "collection_time": 20.71
    },
    
    "final_decision": "STRONGPASS",
    "will_forward": true,
    "total_time": 21.45
  }
}
```

### 字段说明

#### pre_filter（预过滤结果）

| 字段 | 类型 | 说明 |
|------|------|------|
| `decision` | String | PASS / REJECT |
| `reason` | String | 决策原因 |
| `analysis.is_close_signal` | Boolean | 是否为平仓信号 |

#### abc_rating（ABC评分结果）

| 字段 | 类型 | 说明 |
|------|------|------|
| `decision` | String | STRONGPASS / PASS / REJECT |
| `reason` | String | 评级详细原因 |
| `a_count` | Integer | A级指标数量（模拟值） |
| `b_count` | Integer | B级指标数量（模拟值） |
| `c_count` | Integer | C级指标数量（模拟值） |
| `indicator_count` | Integer | 采集到的指标总数 |
| `collection_time` | Float | 数据采集耗时（秒） |

#### htf_filter（HTF验证结果）

| 字段 | 类型 | 说明 |
|------|------|------|
| `decision` | String | STRONGPASS / PASS / REJECT |
| `reason` | String | 匹配的规则名称和原因 |
| `htf_timeframe` | String | HTF时间框架（分钟） |
| `htf_direction` | String | HTF趋势方向（long/short） |
| `signal_direction` | String | 信号方向 |
| `direction_match` | Boolean | 方向是否一致 |
| `collection_time` | Float | HTF数据采集耗时（秒） |

#### 顶层字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `final_decision` | String | STRONGPASS / PASS / REJECT |
| `will_forward` | Boolean | 是否会转发（true/false） |
| `total_time` | Float | 总耗时（秒） |

---

## 实战案例分析

### 案例1：超强势多头信号通过（STRONGPASS）

**输入参数**：
```json
{
  "ticker": "AAPL",
  "action": "long",
  "reference_price": 225.50,
  "timeframe": "15"
}
```

**第一层：预过滤**
```
action = "long" → 开仓信号 → PASS
```

**第二层：ABC评分**

**当前时间框架（15分钟）数据**：
```json
{
  "TSI": 28.51,
  "TSIHA": 1,
  "TSIMASTATUS": 1,
  "RSIHA": 1,
  "Wavematrixtrend": 2,
  "Final_maintrendScore": 5,
  "hull55status": 1,
  "hull20status": 1,
  "Daily_POC": 270.5,
  "referencePrice": 225.50
}
```

**评分过程**：
1. **动能一致性**：
   - TSIHA=1 ✅, TSIMASTATUS=1 ✅, RSIHA=1 ✅, Wavematrixtrend=2 ✅
   - 4/4个指标看涨 → ✅ **通过**

2. **TSI阈值**：
   - TSI=28.51 < 40 → ✅ **通过**

3. **归一化总分**：
   - 主图趋势：5/6 = 0.833
   - Wave动能：计算后≈0.85
   - 结构位置：计算后≈0.4
   - **总分 = 0.7965**

4. **评级判定**：
   - 动能✓ + TSI✓ + 总分0.7965 > 0.55 → **A+**

**ABC决策**：**STRONGPASS**

---

**第三层：HTF验证**

**HTF时间框架（60分钟）数据**：
```json
{
  "Final_maintrendScore": 5,
  "TSI": 28.5,
  "RSI": 68.2,
  "TSIHA": 1,
  "TSIMASTATUS": 1,
  "Wavematrixtrend": 2
}
```

**规则匹配**：
- 检查规则：`stronglong-trend-ultra`
- 条件1：Final_maintrendScore=5 >= 5 ✅
- 条件2：TSI=28.5 < 40 ✅
- 条件3：RSI=68.2 < 75 ✅
- **所有条件满足** → **STRONGPASS**

**HTF决策**：**STRONGPASS**

---

**最终决策**：
- ABC评级：A+ (STRONGPASS)
- HTF验证：STRONGPASS
- **最终结果**：**STRONGPASS** ✅
- **是否转发**：**是** ✅

**返回结果**：
```json
{
  "final_decision": "STRONGPASS",
  "will_forward": true,
  "abc_rating": {
    "decision": "STRONGPASS",
    "reason": "归一化总分=0.7965, 动能一致性✓(4/4个指标看涨), TSI阈值✓(28.51 < 40)"
  },
  "htf_filter": {
    "decision": "STRONGPASS",
    "reason": "匹配规则「stronglong-trend-ultra」(级别:strongpass, 3个条件)"
  }
}
```

---

### 案例2：温和多头信号通过（PASS）

**输入参数**：
```json
{
  "ticker": "TSLA",
  "action": "long",
  "reference_price": 180.50,
  "timeframe": "15"
}
```

**第二层：ABC评分**

**当前时间框架数据**：
```json
{
  "TSI": 18.45,
  "TSIHA": 1,
  "TSIMASTATUS": 1,
  "RSIHA": -1,  // ❌ 与方向不一致
  "Wavematrixtrend": 1,
  "Final_maintrendScore": 2
}
```

**评分过程**：
1. **动能一致性**：3/4个指标看涨 → ✅ **通过**
2. **TSI阈值**：18.45 < 40 → ✅ **通过**
3. **归一化总分**：0.438

4. **评级判定**：
   - 动能✓ + TSI✓，但总分0.438 < 0.55 → **A**

**ABC决策**：**STRONGPASS**

---

**第三层：HTF验证**

**HTF数据**：
```json
{
  "Final_maintrendScore": 2,
  "TSI": 8.5,
  "TSIHA": 1,
  "Wavematrixtrend": 1,
  "RSIHA": 1
}
```

**规则匹配**：
- 检查规则：`long-trend`
- 条件：RSIHA>0 ✅, TSIHA>0 ✅, Final_maintrendScore>=2 ✅
- **规则匹配** → **PASS**

**HTF决策**：**PASS**

---

**最终决策**：
- ABC评级：A (STRONGPASS)
- HTF验证：PASS
- **最终结果**：**STRONGPASS** ✅
- **是否转发**：**是** ✅

---

### 案例3：方向不一致被拒绝（REJECT）

**输入参数**：
```json
{
  "ticker": "META",
  "action": "long",
  "reference_price": 520.50,
  "timeframe": "15"
}
```

**第二层：ABC评分**

**当前时间框架数据**：
```json
{
  "TSI": 32.5,
  "TSIHA": 1,
  "TSIMASTATUS": 1,
  "RSIHA": 1,
  "Wavematrixtrend": 1,
  "Final_maintrendScore": 3
}
```

**ABC决策**：**STRONGPASS**（A级）

---

**第三层：HTF验证**

**HTF数据**：
```json
{
  "Final_maintrendScore": -3,  // ❌ 下跌趋势
  "TSI": -15.2,                // ❌ 看跌动能
  "TSIHA": -1,                 // ❌ 看跌
  "TSIMASTATUS": -1,           // ❌ 看跌
  "Wavematrixtrend": -1        // ❌ 下跌
}
```

**规则匹配**：
- 检查所有13个`long`规则
- 所有规则的条件都不满足（HTF数据全部看跌）
- **无规则匹配** → **REJECT**

**HTF决策**：**REJECT**

**拒绝原因**：`未匹配任何 long 规则 (共13个规则)`

---

**最终决策**：
- ABC评级：A (STRONGPASS)
- HTF验证：REJECT ❌
- **最终结果**：**REJECT** ❌
- **是否转发**：**否** ❌

**返回结果**：
```json
{
  "final_decision": "REJECT",
  "will_forward": false,
  "abc_rating": {
    "decision": "STRONGPASS"
  },
  "htf_filter": {
    "decision": "REJECT",
    "reason": "未匹配任何 long 规则 (共13个规则)",
    "htf_direction": "short",  // HTF趋势向下
    "signal_direction": "long", // 信号做多
    "direction_match": false    // ❌ 方向不一致
  }
}
```

---

### 案例4：ABC评分C级被拒绝（REJECT）

**输入参数**：
```json
{
  "ticker": "NVDA",
  "action": "long",
  "reference_price": 475.50,
  "timeframe": "15"
}
```

**第二层：ABC评分**

**当前时间框架数据**：
```json
{
  "TSI": 8.45,
  "TSIHA": 1,
  "TSIMASTATUS": -1,  // ❌ 看跌
  "RSIHA": -1,         // ❌ 看跌
  "Wavematrixtrend": 0, // 中性
  "Final_maintrendScore": 1
}
```

**评分过程**：
1. **动能一致性**：2/4个指标看涨 → ❌ **不通过**
2. **TSI阈值**：8.45 < 40 → ✅ **通过**
3. **归一化总分**：0.235

4. **评级判定**：
   - 总分0.235 < 0.25 → **C**

**ABC决策**：**REJECT**

---

**流程结束**：
- ABC评级为C，直接REJECT
- **不进行HTF验证**
- **最终结果**：**REJECT** ❌
- **是否转发**：**否** ❌

---

## 总结

### 关键要点

1. **三层防护**：
   - 预过滤：快速识别平仓信号
   - ABC评分：评估当前时间框架信号质量
   - HTF验证：确保顺势交易

2. **并发采集**：
   - 当前时间框架和HTF同时采集
   - 总耗时约20-25秒

3. **数据库驱动**：
   - HTF规则存储在数据库
   - 支持动态调整规则

4. **严格决策**：
   - ABC=C → 直接拒绝
   - HTF方向不一致 → 拒绝
   - 两者都通过 → 才会转发

### 使用建议

1. **测试新规则**：
   - 添加规则后立即使用手动测试验证
   - 检查规则是否按预期工作

2. **调试信号**：
   - 查看ABC评分详情
   - 查看HTF匹配的规则
   - 分析被拒绝的原因

3. **性能优化**：
   - 并发采集已启用，无需额外配置
   - 智能预热已启用，避免冷启动

---

**文档版本**：v1.0  
**最后更新**：2025-11-05  
**功能状态**：生产环境运行中
