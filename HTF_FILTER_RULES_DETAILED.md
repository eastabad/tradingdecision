# HTF（高时间框架）过滤规则详细说明文档

## 📋 文档说明

本文档详细说明了所有**HTF（Higher Timeframe）过滤规则**的配置细节、触发条件和应用场景。

- **总规则数**：26个激活规则（2个已禁用）
- **做多规则**：13个（7个STRONGPASS + 6个PASS）
- **做空规则**：13个（7个STRONGPASS + 6个PASS）
- **规则对称性**：完全对称配置

---

## 📚 目录

1. [规则概览](#规则概览)
2. [关键指标说明](#关键指标说明)
3. [做多规则详解](#做多规则详解)
4. [做空规则详解](#做空规则详解)
5. [规则优先级](#规则优先级)
6. [规则匹配逻辑](#规则匹配逻辑)

---

## 规则概览

### 规则统计

| 类型 | STRONGPASS | PASS | 总计 |
|------|------------|------|------|
| 做多 | 7个 | 6个 | 13个 |
| 做空 | 7个 | 6个 | 13个 |
| **总计** | **14个** | **12个** | **26个** |

**规则对称性**：做多和做空规则完全对称配置（各7个STRONGPASS + 6个PASS）

### 通过级别说明

| 级别 | 含义 | 与ABC评级结合 |
|------|------|---------------|
| **STRONGPASS** | 强力通过 | ABC=A/A+ → STRONGPASS<br>ABC=B → PASS |
| **PASS** | 普通通过 | ABC=A/A+ → STRONGPASS<br>ABC=B → PASS |

---

## 关键指标说明

### 核心指标定义

| 指标名称 | 含义 | 值域 | 说明 |
|----------|------|------|------|
| **Final_maintrendScore** | 主图趋势综合评分 | -6 ~ +6 | 6个主图趋势指标的总分<br>≥4=强势上涨, ≤-4=强势下跌 |
| **Wavematrixtrend** | Wave矩阵趋势 | -2, -1, 0, 1, 2 | 2=强势上涨, -2=强势下跌 |
| **TSIHA** | TSI HA方向 | -1, 0, 1 | 1=看涨, -1=看跌 |
| **TSIMASTATUS** | TSI MA状态 | -1, 0, 1 | 1=看涨, -1=看跌 |
| **RSIHA** | RSI HA方向 | -1, 0, 1 | 1=看涨, -1=看跌 |
| **TSI** | 真实强度指数 | -100 ~ +100 | >0=看涨动能, <0=看跌动能<br>做多避免>40, 做空避免<-38.5 |
| **RSI** | 相对强弱指数 | 0 ~ 100 | >70=超买, <30=超卖 |

### Final_maintrendScore 详解

主图趋势综合评分由6个指标组成：

```
Final_maintrendScore = hull55status + hull20status + HTFMAtrend + 
                       maDir_ShortTerm + CenterTrend_State + MAlongtermtrend
```

**评分标准**：
- **≥5**：超强势上涨（6个指标几乎全部看涨）
- **≥4**：强势上涨
- **≥2**：温和上涨
- **-2~+2**：盘整/不明显
- **≤-2**：温和下跌
- **≤-4**：强势下跌
- **≤-5**：超强势下跌

---

## 做多规则详解

### 🏆 STRONGPASS 级别规则（7个）

#### 规则1: stronglong-trend-ultra（优先级100）
**描述**：主图趋势超强势上涨，TSI和RSI双重安全检查

**触发条件**：
```
Final_maintrendScore >= 5  （超强势上涨）
AND TSI < 40               （避免超买）
AND RSI < 75               （避免极度超买）
```

**应用场景**：
- 6个主图趋势指标几乎全部看涨
- TSI和RSI都在安全区域
- 最强势的做多信号

**示例**：
```json
{
  "Final_maintrendScore": 5,
  "TSI": 28.5,
  "RSI": 68.2
}
```
✅ **STRONGPASS** - 超强势多头趋势且指标安全

---

#### 规则2: stronglong-trend（优先级30）
**描述**：主图趋势强势上涨且TSIHA看涨

**触发条件**：
```
Final_maintrendScore >= 4  （强势上涨）
AND TSIHA > 0              （TSI看涨）
```

**应用场景**：
- 至少4个主图趋势指标看涨
- TSI动能确认看涨
- 基础强势做多信号

**示例**：
```json
{
  "Final_maintrendScore": 4,
  "TSIHA": 1
}
```
✅ **STRONGPASS** - 主图趋势和动能双确认

---

#### 规则3: stronglong-trend-tsima（优先级100）
**描述**：主图趋势强势上涨且TSIMASTATUS看涨

**触发条件**：
```
Final_maintrendScore >= 4  （强势上涨）
AND TSIMASTATUS > 0        （TSI MA看涨）
```

**应用场景**：
- 与规则2类似，使用TSIMASTATUS替代TSIHA
- 适合TSI MA交叉确认的场景

---

#### 规则4: stronglong-trend-wave（优先级100）
**描述**：主图趋势强势上涨且Wavematrixtrend强势上涨

**触发条件**：
```
Final_maintrendScore >= 4  （强势上涨）
AND Wavematrixtrend == 2   （Wave强势上涨）
```

**应用场景**：
- 主图趋势和Wave动能都处于最强状态
- Wave指标达到最高级别（2）

**示例**：
```json
{
  "Final_maintrendScore": 5,
  "Wavematrixtrend": 2
}
```
✅ **STRONGPASS** - 双强势信号

---

#### 规则5: strongLong-wave-TSIHA（优先级100）
**描述**：Wavematrixtrend强势上涨且TSIHA看涨

**触发条件**：
```
Wavematrixtrend == 2   （Wave强势上涨）
AND TSIHA > 0          （TSI看涨）
AND TSI < 40           （避免超买）
```

**应用场景**：
- Wave达到最强级别
- TSI动能确认且安全

---

#### 规则6: strongLong-wave-TSIMASTATUS（优先级100）
**描述**：Wavematrixtrend强势上涨且TSIMASTATUS看涨

**触发条件**：
```
Wavematrixtrend == 2   （Wave强势上涨）
AND TSIMASTATUS > 0    （TSI MA看涨）
AND TSI < 40           （避免超买）
```

**应用场景**：
- 与规则5类似，使用TSIMASTATUS

---

#### 规则7: strongLong-wavematrix（优先级70）
**描述**：三个Wave动能指标全部看涨

**触发条件**：
```
TSIHA > 0              （TSI看涨）
AND TSIMASTATUS > 0    （TSI MA看涨）
AND Wavematrixtrend > 0（Wave看涨）
AND TSI < 40           （避免超买）
```

**应用场景**：
- Wave系统全面看涨
- 动能指标一致性最强

**示例**：
```json
{
  "TSIHA": 1,
  "TSIMASTATUS": 1,
  "Wavematrixtrend": 1,
  "TSI": 32.5
}
```
✅ **STRONGPASS** - 三重动能确认

---

### ✅ PASS 级别规则（6个）

#### 规则8: long-trend（优先级40）
**描述**：主图趋势和动能指标基本看涨

**触发条件**：
```
RSIHA > 0                  （RSI看涨）
AND TSIHA > 0              （TSI看涨）
AND Final_maintrendScore >= 2  （温和上涨）
```

**应用场景**：
- 基础做多信号
- 趋势和动能初步确认

---

#### 规则9: long-wavematrix（优先级50）
**描述**：TSIHA和TSIMASTATUS同时看涨

**触发条件**：
```
TSIHA > 0           （TSI看涨）
AND TSIMASTATUS > 0 （TSI MA看涨）
AND TSI < 40        （避免超买）
```

**应用场景**：
- TSI系统双重确认
- 最基础的Wave过滤

---

#### 规则10: long-wavematrix-option2（优先级100）
**描述**：TSIHA和Wavematrixtrend同时看涨

**触发条件**：
```
TSIHA > 0              （TSI看涨）
AND Wavematrixtrend > 0（Wave看涨）
AND TSI < 40           （避免超买）
```

---

#### 规则11: long-wavematrix-option3（优先级100）
**描述**：TSIMASTATUS和Wavematrixtrend同时看涨

**触发条件**：
```
TSIMASTATUS > 0        （TSI MA看涨）
AND Wavematrixtrend > 0（Wave看涨）
AND TSI < 40           （避免超买）
```

---

#### 规则12: long-trend-wave-TSIHA（优先级100）
**描述**：TSIHA看涨且Wavematrixtrend上涨，主图趋势温和上涨

**触发条件**：
```
TSIHA > 0                      （TSI看涨）
AND Wavematrixtrend >= 1       （Wave上涨）
AND Final_maintrendScore >= 2  （温和上涨）
```

**应用场景**：
- 三维度确认：主图+TSIHA+Wave
- Wavematrixtrend至少达到1级

---

#### 规则13: long-trend-wave-TSIMA（优先级100）
**描述**：TSIMASTATUS看涨且Wavematrixtrend上涨，主图趋势温和上涨

**触发条件**：
```
TSIMASTATUS > 0                （TSI MA看涨）
AND Wavematrixtrend >= 1       （Wave上涨）
AND Final_maintrendScore >= 2  （温和上涨）
```

---

## 做空规则详解

### 🏆 STRONGPASS 级别规则（7个）

#### 规则1: strongshort-trend-ultra（优先级100）
**描述**：主图趋势超强势下跌，TSI和RSI双重安全检查

**触发条件**：
```
Final_maintrendScore <= -5  （超强势下跌）
AND TSI > -38.5             （避免超卖）
AND RSI > 30                （避免极度超卖）
```

**应用场景**：
- 6个主图趋势指标几乎全部看跌
- TSI和RSI都在安全区域
- 最强势的做空信号

**示例**：
```json
{
  "Final_maintrendScore": -5,
  "TSI": -22.5,
  "RSI": 38.2
}
```
✅ **STRONGPASS** - 超强势空头趋势且指标安全

---

#### 规则2: strongshort-trend（优先级10）
**描述**：主图趋势强势下跌且TSIHA看跌，RSI安全

**触发条件**：
```
Final_maintrendScore <= -4  （强势下跌）
AND TSIHA < 0               （TSI看跌）
AND RSI > 33.5              （避免过度超卖）
```

**应用场景**：
- 至少4个主图趋势指标看跌
- TSI动能确认看跌
- RSI不在极度超卖区

---

#### 规则3: strongshort-trend-tsima（优先级100）
**描述**：主图趋势强势下跌且TSIMASTATUS看跌

**触发条件**：
```
Final_maintrendScore <= -4  （强势下跌）
AND TSIMASTATUS < 0         （TSI MA看跌）
AND RSI > 33.5              （避免过度超卖）
```

---

#### 规则4: strongshort-trend-wave（优先级100）
**描述**：主图趋势强势下跌且Wavematrixtrend强势下跌

**触发条件**：
```
Final_maintrendScore <= -4  （强势下跌）
AND Wavematrixtrend == -2   （Wave强势下跌）
AND RSI > 33.5              （避免过度超卖）
```

**应用场景**：
- 主图趋势和Wave动能都处于最弱状态
- Wave指标达到最低级别（-2）

---

#### 规则5: strongShort-wave-TSIHA（优先级100）
**描述**：Wavematrixtrend强势下跌且TSIHA看跌

**触发条件**：
```
Wavematrixtrend == -2   （Wave强势下跌）
AND TSIHA < 0           （TSI看跌）
AND TSI > -38.5         （避免超卖）
```

---

#### 规则6: strongShort-wave-TSIMASTATUS（优先级100）
**描述**：Wavematrixtrend强势下跌且TSIMASTATUS看跌

**触发条件**：
```
Wavematrixtrend == -2   （Wave强势下跌）
AND TSIMASTATUS < 0     （TSI MA看跌）
AND TSI > -38.5         （避免超卖）
```

---

#### 规则7: strongshort-wavematrix（优先级20）
**描述**：三个Wave动能指标全部看跌

**触发条件**：
```
TSIHA < 0              （TSI看跌）
AND TSIMASTATUS < 0    （TSI MA看跌）
AND Wavematrixtrend < 0（Wave看跌）
AND TSI > -38.5        （避免超卖）
```

**应用场景**：
- Wave系统全面看跌
- 动能指标一致性最强

**示例**：
```json
{
  "TSIHA": -1,
  "TSIMASTATUS": -1,
  "Wavematrixtrend": -1,
  "TSI": -22.5
}
```
✅ **STRONGPASS** - 三重动能确认

---

### ✅ PASS 级别规则（6个）

#### 规则8: short-trend（优先级80）
**描述**：主图趋势和动能指标基本看跌

**触发条件**：
```
TSIHA < 0                       （TSI看跌）
AND Final_maintrendScore < -2   （温和下跌）
AND RSIHA < 0                   （RSI看跌）
```

---

#### 规则9: Short-wavematrix（优先级60）
**描述**：TSIHA和TSIMASTATUS同时看跌

**触发条件**：
```
TSIHA < 0           （TSI看跌）
AND TSIMASTATUS < 0 （TSI MA看跌）
AND TSI > -38.5     （避免超卖）
```

---

#### 规则10: Short-wavematrix-option2（优先级100）
**描述**：TSIHA和Wavematrixtrend同时看跌

**触发条件**：
```
TSIHA < 0               （TSI看跌）
AND Wavematrixtrend < 0 （Wave看跌）
AND TSI > -38.5         （避免超卖）
```

---

#### 规则11: Short-wavematrix-option3（优先级100）
**描述**：TSIMASTATUS和Wavematrixtrend同时看跌

**触发条件**：
```
TSIMASTATUS < 0         （TSI MA看跌）
AND Wavematrixtrend < 0 （Wave看跌）
AND TSI > -38.5         （避免超卖）
```

---

#### 规则12: short-trend-wave-TSIHA（优先级100）
**描述**：TSIHA看跌且Wavematrixtrend下跌，主图趋势温和下跌

**触发条件**：
```
TSIHA < 0                       （TSI看跌）
AND Wavematrixtrend <= -1       （Wave下跌）
AND Final_maintrendScore <= -2  （温和下跌）
```

---

#### 规则13: short-trend-wave-TSIMA（优先级100）
**描述**：TSIMASTATUS看跌且Wavematrixtrend下跌，主图趋势温和下跌

**触发条件**：
```
TSIMASTATUS < 0                 （TSI MA看跌）
AND Wavematrixtrend <= -1       （Wave下跌）
AND Final_maintrendScore <= -2  （温和下跌）
```

---

## 规则优先级

### 优先级说明

规则按照优先级从低到高检查（数值越小越优先）：

| 优先级 | 规则名称 | 级别 | 说明 |
|--------|----------|------|------|
| 10 | strongshort-trend | STRONGPASS | 最优先检查的空头强趋势 |
| 20 | strongshort-wavematrix | STRONGPASS | Wave系统全面看跌 |
| 30 | stronglong-trend | STRONGPASS | 基础多头强趋势 |
| 40 | long-trend | PASS | 基础多头信号 |
| 50 | long-wavematrix | PASS | 基础Wave多头 |
| 60 | Short-wavematrix | PASS | 基础Wave空头 |
| 70 | strongLong-wavematrix | STRONGPASS | Wave系统全面看涨 |
| 80 | short-trend | PASS | 基础空头信号 |
| 100 | 其他规则（19个） | 混合 | 详细规则 |

**注意**：优先级主要用于显示顺序，规则匹配采用**OR逻辑**（任意一个匹配即可通过）。

---

## 规则匹配逻辑

### 匹配流程

```python
# 伪代码
def match_htf_rules(signal_direction, htf_data):
    # 1. 加载所有激活的规则
    rules = load_active_rules()
    
    # 2. 过滤出匹配方向的规则
    direction_rules = filter_by_direction(rules, signal_direction)
    
    # 3. 按优先级排序
    sorted_rules = sort_by_priority(direction_rules)
    
    # 4. OR逻辑：逐个检查规则
    for rule in sorted_rules:
        # 5. AND逻辑：规则内所有条件必须全部满足
        if all_conditions_met(rule.conditions, htf_data):
            # 6. 找到匹配规则，返回结果
            return (rule.pass_level, rule.name)
    
    # 7. 没有任何规则匹配
    return REJECT
```

### 条件评估

每个条件包含三个元素：

```json
{
  "field": "TSI",      // 指标字段
  "operator": ">",     // 操作符
  "value": 0           // 阈值
}
```

**支持的操作符**：
- `>` 大于
- `<` 小于
- `>=` 大于等于
- `<=` 小于等于
- `==` 等于

### 示例匹配过程

**输入信号**：做多（long）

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

**匹配过程**：

1. **检查规则1**（stronglong-trend-ultra，优先级100）
   ```
   Final_maintrendScore >= 5  ✅ (5 >= 5)
   TSI < 40                   ✅ (28.5 < 40)
   RSI < 75                   ✅ (68.2 < 75)
   ```
   **结果**：✅ **匹配成功** → **STRONGPASS**

匹配到第一个规则后立即返回，不再检查后续规则。

---

## 实战案例

### 案例1：超强势多头（STRONGPASS）

**场景**：AAPL 15分钟信号，要求采集60分钟HTF数据验证

**HTF数据**：
```json
{
  "Final_maintrendScore": 5,
  "TSI": 35.2,
  "RSI": 71.5,
  "TSIHA": 1,
  "TSIMASTATUS": 1,
  "Wavematrixtrend": 2,
  "hull55status": 1,
  "hull20status": 1
}
```

**匹配规则**：`stronglong-trend-ultra`
- Final_maintrendScore = 5 ≥ 5 ✅
- TSI = 35.2 < 40 ✅
- RSI = 71.5 < 75 ✅

**HTF决策**：**STRONGPASS** ✅

**最终决策**：
- ABC评级 = A+
- HTF验证 = STRONGPASS
- **最终结果**：**STRONGPASS** → 转发信号

---

### 案例2：温和多头（PASS）

**HTF数据**：
```json
{
  "Final_maintrendScore": 2,
  "TSI": 18.5,
  "RSI": 58.2,
  "TSIHA": 1,
  "TSIMASTATUS": 1,
  "Wavematrixtrend": 1,
  "RSIHA": 1
}
```

**匹配规则**：`long-trend`
- RSIHA > 0 ✅ (1 > 0)
- TSIHA > 0 ✅ (1 > 0)
- Final_maintrendScore >= 2 ✅ (2 >= 2)

**HTF决策**：**PASS** ✅

**最终决策**：
- ABC评级 = B
- HTF验证 = PASS
- **最终结果**：**PASS** → 转发信号

---

### 案例3：方向不一致（REJECT）

**信号方向**：做多（long）

**HTF数据**：
```json
{
  "Final_maintrendScore": -3,
  "TSI": -15.2,
  "RSI": 42.5,
  "TSIHA": -1,
  "TSIMASTATUS": -1,
  "Wavematrixtrend": -1
}
```

**匹配过程**：
- 检查所有13个long规则
- 所有条件都不满足（HTF数据全部看跌）

**HTF决策**：**REJECT** ❌

**原因**：HTF趋势向下，与做多信号方向不一致

**最终决策**：**REJECT** → 不转发信号

---

## 规则管理建议

### 新增规则

通过Web界面（`/rules`）添加新规则：

1. **设置方向**：long 或 short
2. **配置条件**：添加多个AND条件
3. **选择级别**：strongpass 或 pass
4. **设置优先级**：建议100（与其他规则同级）
5. **激活规则**：is_active = true

### 修改规则

- ✅ **可以修改**：条件值、通过级别、优先级
- ⚠️ **谨慎修改**：条件字段、操作符
- ❌ **不建议修改**：方向（建议新建规则）

### 禁用规则

临时禁用规则而不删除：
- 设置 `is_active = false`
- 系统将自动忽略该规则

### 测试规则

使用手动测试页面（`/manual-test`）验证规则：
1. 输入信号参数
2. 查看HTF验证结果
3. 确认匹配的规则名称

---

## 总结

### 规则设计理念

1. **分层防护**：STRONGPASS和PASS两级通过标准
2. **多维验证**：主图趋势、Wave动能、TSI/RSI多维度确认
3. **安全第一**：超买/超卖区域设置安全阈值
4. **灵活配置**：数据库驱动，支持动态调整

### 核心原则

- ✅ **顺势交易**：HTF趋势必须与信号方向一致
- ✅ **动能确认**：多个动能指标相互验证
- ✅ **避免极端**：TSI/RSI阈值避免超买超卖
- ✅ **OR逻辑**：任意规则匹配即可通过
- ✅ **AND逻辑**：规则内所有条件必须满足

### 常用规则组合

**最强信号（STRONGPASS）**：
- 主图趋势 ≥4 或 ≤-4
- Wavematrixtrend = ±2
- TSI/TSIMA/TSIHA三重确认

**标准信号（PASS）**：
- 主图趋势 ≥2 或 ≤-2
- 两个动能指标确认
- TSI在安全范围

---

**文档版本**：v1.0  
**最后更新**：2025-11-05  
**规则总数**：26个激活规则
