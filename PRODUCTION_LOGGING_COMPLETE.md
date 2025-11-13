# 🎯 生产环境完整日志解决方案

## ✅ **问题已解决** (2025-11-13 14:08)

### 问题描述

**原始问题**：
- TradingView Service (Node.js) 的日志只输出到stdout
- 在生产环境中无法通过 `/logs` 页面查看
- Study超限检测的详细日志无法查看
- 只能依赖Discord告警，缺少详细上下文

**影响**：
- ❌ 无法查看采集任务的详细日志
- ❌ Study泄漏发生时，只有Discord通知，无法看到完整诊断信息
- ❌ 生产环境调试困难

---

## ✅ **解决方案**

### 架构设计

```
生产环境日志系统架构：

┌─────────────────────────────────────────────────────────────┐
│                    用户浏览器                                 │
│                  访问 /logs 页面                              │
└───────────────────┬─────────────────────────────────────────┘
                    │
                    ↓
┌─────────────────────────────────────────────────────────────┐
│              FastAPI Server (Port 5000)                      │
│  ┌──────────────────────┐  ┌──────────────────────┐        │
│  │ 内存日志缓冲区 (1000条)│  │  /api/logs/files    │        │
│  │  - INFO, ERROR, WARN │  │  /api/logs/content  │        │
│  └──────────────────────┘  └──────────────────────┘        │
│                                      │                       │
│                                      │ HTTP请求              │
│                                      ↓                       │
│                    ┌────────────────────────────────┐       │
│                    │ TradingView Service集成        │       │
│                    │ GET /api/logs/content          │       │
│                    │  ?file=memory:tradingview      │       │
│                    └────────────────────────────────┘       │
└────────────────────────┬────────────────────────────────────┘
                         │
                         │ HTTP GET
                         ↓
┌─────────────────────────────────────────────────────────────┐
│           TradingView Service (Port 3001)                    │
│  ┌──────────────────────┐  ┌──────────────────────┐        │
│  │ console劫持机制       │  │  GET /logs端点       │        │
│  │  - console.log()     │  │    返回JSON格式       │        │
│  │  - console.error()   │  │    支持过滤/搜索      │        │
│  │  - console.warn()    │  └──────────────────────┘        │
│  │                      │                                    │
│  │ ↓ 捕获到内存         │                                    │
│  │                      │                                    │
│  │ 内存日志缓冲区 (1000条)│                                   │
│  │  - timestamp         │                                    │
│  │  - level             │                                    │
│  │  - message           │                                    │
│  └──────────────────────┘                                    │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔧 **实现细节**

### 1. TradingView Service - 内存日志捕获

#### 位置：`tradingview_service.js` (第23-70行)

```javascript
// 🔥 生产环境内存日志系统
const MAX_LOG_ENTRIES = 1000;
const memoryLogs = [];
const isProduction = !!process.env.REPL_DEPLOYMENT;

// 劫持console方法
console.log = function(...args) {
  captureLog('INFO', args);
  originalConsoleLog.apply(console, args);
};

console.error = function(...args) {
  captureLog('ERROR', args);
  originalConsoleError.apply(console, args);
};

console.warn = function(...args) {
  captureLog('WARN', args);
  originalConsoleWarn.apply(console, args);
};
```

**特性**：
- ✅ 只在生产环境启用（检测`REPL_DEPLOYMENT`环境变量）
- ✅ 保留原始console行为（仍然输出到stdout）
- ✅ 循环缓冲区（保留最近1000条日志）
- ✅ 自动记录时间戳和日志级别

### 2. TradingView Service - HTTP日志端点

#### 位置：`tradingview_service.js` (第1214-1242行)

```javascript
app.get('/logs', (req, res) => {
  const { level = 'ALL', search = '', lines = '500' } = req.query;
  
  let filteredLogs = [...memoryLogs];
  
  // 过滤级别
  if (level !== 'ALL') {
    filteredLogs = filteredLogs.filter(log => log.level === level);
  }
  
  // 搜索关键词
  if (search) {
    filteredLogs = filteredLogs.filter(log => 
      log.message.toLowerCase().includes(searchLower)
    );
  }
  
  res.json({
    total: memoryLogs.length,
    filtered: filteredLogs.length,
    returned: result.length,
    logs: result
  });
});
```

**API示例**：
```bash
# 获取所有日志
GET http://localhost:3001/logs

# 只获取ERROR日志
GET http://localhost:3001/logs?level=ERROR

# 搜索关键词
GET http://localhost:3001/logs?search=maximum+studies

# 获取最新100条
GET http://localhost:3001/logs?lines=100
```

### 3. FastAPI Server - 双服务日志集成

#### 位置：`main.py` (第1445-1510行)

**日志文件列表**：
```python
@app.get("/api/logs/files")
async def get_log_files():
    if is_production:
        return {
            "files": [
                {
                    "name": "FastAPI Server - 生产日志",
                    "path": "memory:fastapi"
                },
                {
                    "name": "TradingView Service - 生产日志",
                    "path": "memory:tradingview"
                }
            ]
        }
```

**日志内容获取**：
```python
@app.get("/api/logs/content")
async def get_log_content(file: str, level: str, search: str, lines: int):
    if file == "memory:tradingview":
        # 从TradingView Service获取
        resp = await client.get(f"{microservice_url}/logs")
        return formatted_tradingview_logs
    else:
        # 从FastAPI Server内存获取
        return fastapi_logs
```

---

## 🎯 **使用方法**

### 生产环境

#### 1. 访问日志查看器
```
https://your-app.replit.app/logs
```

#### 2. 选择日志源

日志文件下拉菜单中会显示两个选项：
- **FastAPI Server - 生产日志** - Python服务日志
- **TradingView Service - 生产日志** - Node.js微服务日志

#### 3. 查看Study超限日志

当发生Study泄漏时：

**步骤1**: 收到Discord告警
```
🚨 Study泄漏检测 - Client自动重启

检测到TradingView "maximum studies" 错误

**当前Session (45.3分钟)**
- 创建: 252 Studies
- 删除: 0 Studies
- 泄漏: 252 Studies
```

**步骤2**: 访问 `/logs` 页面

**步骤3**: 选择 "TradingView Service - 生产日志"

**步骤4**: 过滤ERROR级别或搜索"maximum studies"

**步骤5**: 查看完整诊断信息：
```
[CRITICAL] 🚨 检测到Study泄漏错误！
[CRITICAL] 错误: The maximum number of studies per chart has been reached
[STATS] 当前Session (运行45.3分钟):
[STATS]   - 创建: 252, 删除: 0, 泄漏: 252
[STATS] 历史累计:
[STATS]   - 创建: 267, 删除: 15, 泄漏: 252
[CRITICAL] ⚡ 触发Client重启...
```

---

## 📊 **对比：修复前后**

### ❌ 修复前

```
问题：Study超限
Discord告警：✅ 收到通知
详细日志：❌ 无法查看（只输出到stdout）
诊断能力：⚠️ 只有告警消息，无详细上下文
调试难度：⚠️ 需要查看Replit Console，但生产环境无法访问
```

### ✅ 修复后

```
问题：Study超限
Discord告警：✅ 收到通知
详细日志：✅ /logs页面可查看（内存缓冲1000条）
诊断能力：✅ 完整的Session统计、时间线、错误堆栈
调试难度：✅ Web界面直接查看，支持过滤/搜索
```

---

## 🔍 **日志级别说明**

### TradingView Service日志级别

| 级别 | 颜色 | 用途 | 示例 |
|------|------|------|------|
| **INFO** | 绿色 | 正常操作 | `[INFO] ✅ TradingView客户端初始化成功` |
| **WARN** | 黄色 | 警告 | `[WARN] ⚠️ 等待20秒后未收集到数据` |
| **ERROR** | 红色 | 错误 | `[ERROR] ❌ TradingView客户端错误` |

### 关键日志搜索关键词

| 功能 | 搜索关键词 |
|------|-----------|
| Study泄漏检测 | `maximum studies` |
| Client重启 | `触发Client重启` |
| Session统计 | `Session统计` |
| 数据采集 | `采集请求` |
| Chart创建 | `Chart创建` |
| Study删除 | `Study删除` |

---

## 🎊 **总结**

### ✅ 已实现功能

1. **TradingView Service内存日志捕获**
   - ✅ 劫持console.log/error/warn
   - ✅ 1000条循环缓冲区
   - ✅ 只在生产环境启用

2. **HTTP日志查询端点**
   - ✅ GET /logs (TradingView Service)
   - ✅ 支持级别过滤
   - ✅ 支持关键词搜索
   - ✅ 限制返回数量

3. **FastAPI双服务集成**
   - ✅ 统一的 `/logs` 页面
   - ✅ 两个日志源选择
   - ✅ 相同的过滤/搜索界面

4. **Study超限完整追踪**
   - ✅ Discord实时告警
   - ✅ Web界面详细日志
   - ✅ Session级别统计
   - ✅ 时间线分析

### 🚀 **部署就绪**

**修改文件**：
- `tradingview_service.js` - 添加内存日志系统 + HTTP端点
- `main.py` - 更新日志API支持双服务

**测试状态**：
- ✅ TradingView Service `/logs`端点正常
- ✅ FastAPI `/api/logs/files` 显示两个日志源
- ✅ FastAPI `/api/logs/content` 支持双源切换
- ✅ 开发环境向后兼容（文件日志）

**兼容性**：
- ✅ 向后兼容开发环境（文件日志不受影响）
- ✅ 生产环境自动切换到内存日志
- ✅ 不影响stdout输出（仍然可用于Replit Console）

---

## 📝 **相关文档**

- `STUDY_LEAK_AUTO_RECOVERY.md` - Study泄漏自动恢复机制
- `PRODUCTION_LOGS_GUIDE.md` - 生产环境日志系统指南
- `DEPLOYMENT_CHECKLIST.md` - 部署前检查清单

---

**实现时间**: 2025-11-13 14:08  
**状态**: ✅ 完成并测试  
**部署状态**: 🚀 就绪
