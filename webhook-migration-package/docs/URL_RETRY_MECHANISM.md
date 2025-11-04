# URL切换重试机制文档

## 概述

为提高买卖信号过滤系统的可靠性，我们在数据采集失败时实现了**自动URL切换重试机制**。该机制确保在TradingView数据采集遇到问题时，系统能够自动尝试不同的Chart URL，最大化数据采集成功率。

---

## 功能特性

### 1. 智能URL轮换
- **最多尝试3个不同的Chart URL**
- 每次失败自动切换到下一个URL
- 使用全局URL池的线程安全轮询机制
- 追踪已尝试的Chart IDs，避免重复使用

### 2. 全面的失败检测
系统覆盖所有可能的失败场景：

| 失败类型 | 检测条件 | 重试动作 |
|---------|---------|---------|
| **超时** | subprocess.TimeoutExpired (45秒) | 记录Chart ID → 切换URL → 重试 |
| **执行失败** | returncode != 0 | 记录Chart ID → 切换URL → 重试 |
| **无输出** | 空stdout | 记录Chart ID → 切换URL → 重试 |
| **JSON解析失败** | 无法解析JSON | 记录Chart ID → 切换URL → 重试 |
| **未找到指标** | studies字段为空 | 记录Chart ID → 切换URL → 重试 |
| **指标数量不足** | 指标数 < 10 | 记录Chart ID → 切换URL → 重试 |
| **其他异常** | 任何Exception | 记录Chart ID → 切换URL → 重试 |

### 3. 详细日志追踪

#### 成功场景日志示例
```
🚀 开始实时采集 NASDAQ:MSFT 的 15m 分钟数据...
🔄 [线程安全] 选择URL [0]: https://www.tradingview.com/chart/H9T0AnUL/... (使用次数: 1)
📌 使用全局URL池: Chart ID = H9T0AnUL
⏱️ 超时设置: 45秒
⏱️ 采集耗时: 15.4秒
✅ 实时采集成功: 46 个指标
```

#### URL切换场景日志示例
```
🚀 开始实时采集 NASDAQ:AAPL 的 15m 分钟数据... [URL尝试 1/3]
📌 使用全局URL池: Chart ID = H9T0AnUL
❌ 采集超时（45秒）
🔄 超时，切换到下一个URL重试...

🚀 开始实时采集 NASDAQ:AAPL 的 15m 分钟数据... [URL尝试 2/3]
📌 使用全局URL池: Chart ID = HwUrNhhJ
✅ 实时采集成功: 46 个指标
🎯 成功使用 Chart ID=HwUrNhhJ（在 2 次尝试后成功）
```

#### 所有URL都失败场景
```
🚀 开始实时采集 NASDAQ:TSLA 的 1h 分钟数据... [URL尝试 3/3]
📌 使用全局URL池: Chart ID = xyz123abc
❌ 采集脚本执行失败，返回码: 1
🔄 切换到下一个URL重试...
❌ 已尝试 3 个URL，全部失败
❌ 已尝试的Chart IDs: H9T0AnUL, HwUrNhhJ, xyz123abc
```

---

## 技术实现

### 核心方法：`_collect_htf_data`

```python
async def _collect_htf_data(
    self, 
    symbol: str, 
    timeframe: str, 
    tried_chart_ids: Optional[List[str]] = None
) -> Optional[Dict]:
    """
    实时采集更高时间框架的指标数据
    
    Args:
        symbol: 股票代码（如 NASDAQ:AAPL）
        timeframe: 时间框架（如 "15m", "1h"）
        tried_chart_ids: 已尝试过的Chart ID列表（内部参数）
        
    Returns:
        指标数据字典，失败返回None
    """
```

### 递归重试流程

1. **初始化**：`tried_chart_ids = []`
2. **检查限制**：`len(tried_chart_ids) >= 3` → 返回None
3. **选择URL**：从全局URL池轮询获取下一个URL
4. **执行采集**：调用Node.js脚本采集数据
5. **成功**：返回指标数据
6. **失败**：
   - 记录当前Chart ID到`tried_chart_ids`
   - 等待1秒（避免过快重试）
   - 递归调用`_collect_htf_data(symbol, timeframe, tried_chart_ids)`

### 防止无限循环

- **最大尝试次数**：3次（可配置）
- **守护条件**：`len(tried_chart_ids) >= max_url_attempts`
- **日志记录**：所有尝试的Chart IDs都被记录

---

## 配置说明

### URL池配置文件：`chart_url_config.json`

```json
{
  "chart_urls": [
    "https://www.tradingview.com/chart/H9T0AnUL/",
    "https://www.tradingview.com/chart/HwUrNhhJ/",
    "https://www.tradingview.com/chart/DyooFBfn/",
    "... 更多URL"
  ]
}
```

### 可调参数

| 参数 | 位置 | 默认值 | 说明 |
|-----|------|--------|-----|
| `max_url_attempts` | `_collect_htf_data()` | 3 | 最大URL尝试次数 |
| `timeout_seconds` | `_collect_htf_data()` | 45 | 单次采集超时时间（秒） |
| `sleep_duration` | 重试前等待 | 1 | 切换URL前的等待时间（秒） |

---

## 性能影响

### 最佳场景（第一次成功）
- **总耗时**：~15-20秒（单次采集）
- **URL使用**：1个

### 一般场景（第二次成功）
- **总耗时**：~31-35秒（第一次超时45s + 第二次15s - 重叠时间）
- **URL使用**：2个

### 最坏场景（所有URL都失败）
- **总耗时**：~135-140秒（3次×45s超时）
- **URL使用**：3个
- **结果**：采集失败，信号被拒绝

---

## 可靠性提升

### 修复前
- ❌ 单一URL失败 → 信号立即被拒绝
- ❌ 临时性网络问题导致大量信号丢失
- ❌ Chart URL不可用时无法恢复

### 修复后
- ✅ 单一URL失败 → 自动尝试其他URL
- ✅ 最多容错2次失败（3个URL）
- ✅ 提高信号处理成功率
- ✅ 减少因临时性问题导致的信号丢失

---

## 监控建议

### 关键日志关键词
1. **`[URL尝试 X/3]`**：显示当前尝试次数
2. **`🔄 切换到下一个URL重试...`**：URL切换发生
3. **`🎯 成功使用 Chart ID=XXX（在 X 次尝试后成功）`**：成功但需要重试
4. **`❌ 已尝试 3 个URL，全部失败`**：所有URL都失败

### 生产监控指标
- **URL切换率**：重试次数 / 总采集次数
- **单URL成功率**：第一次成功 / 总采集次数
- **平均尝试次数**：总尝试次数 / 成功采集次数
- **URL失败分布**：各Chart ID的失败次数

---

## 未来优化方向

1. **智能URL排序**：根据历史成功率动态调整URL优先级
2. **自适应超时**：根据symbol和timeframe动态调整超时时间
3. **健康检查**：定期检查URL可用性，自动移除失效URL
4. **降级策略**：当所有URL都失败时，尝试不带Chart ID的采集方式
5. **告警机制**：当某个URL连续失败N次时发送告警

---

## 总结

URL切换重试机制通过以下方式提升了系统可靠性：

1. **容错能力**：单点失败不影响整体系统
2. **自动恢复**：无需人工干预即可恢复
3. **详细追踪**：完整的日志便于问题诊断
4. **性能平衡**：在可靠性和性能之间取得平衡

该机制是买卖信号过滤系统的关键基础设施，确保交易决策的准确性和及时性。

---

**文档版本**：1.0  
**创建日期**：2025-11-04  
**最后更新**：2025-11-04  
**Architect审查**：✅ 通过
