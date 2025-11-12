# 📊 内置日志监控系统使用指南

## ✅ 已完成：在VM内部创建日志查看页面

---

## 🎯 **功能概述**

您现在拥有一个**内置的日志监控Web界面**，可以在应用内部实时查看和分析所有日志，无需依赖Replit的Publishing界面。

---

## 🌐 **访问地址**

### 开发环境
```
http://localhost:5000/logs
```

### 部署后的VM
```
https://your-replit-app.replit.app/logs
或
https://your-custom-domain.com/logs
```

---

## 🎨 **界面功能**

### 1. **日志文件选择**
- 自动列出所有日志文件（FastAPI Server、TradingView Service）
- 显示文件大小和修改时间
- 默认选择最新的日志文件

### 2. **实时统计**
- 📊 总日志数
- ❌ 错误数量
- ⚠️ 警告数量
- 💾 文件大小

### 3. **过滤和搜索**
- **级别过滤**: 全部 / 仅错误 / 仅警告 / 仅信息
- **关键词搜索**: 实时搜索日志内容
- **智能高亮**: 不同级别的日志用不同颜色显示

### 4. **自动刷新**
- ✅ 默认每5秒自动刷新
- 可手动开启/关闭
- 实时查看最新日志

### 5. **其他功能**
- 🔄 手动刷新按钮
- 🗑️ 清空显示
- 💾 下载日志文件
- 🌙 深色主题（类VS Code）

---

## 📸 **界面特点**

### VS Code风格设计
```
┌──────────────────────────────────────────────┐
│ 📊 系统日志监控                                │
│ 实时查看FastAPI Server和TradingView Service日志│
├──────────────────────────────────────────────┤
│ 日志文件: [FastAPI_Server_xxx.log ▼]          │
│ 级别: [全部 ▼]  搜索: [________]               │
│ ☑ 自动刷新(5秒) 🔄刷新 🗑️清空 💾下载          │
├──────────────────────────────────────────────┤
│ 总日志: 245  │ 错误: 3  │ 警告: 12  │ 4.8KB   │
├──────────────────────────────────────────────┤
│ INFO  2025-11-12 22:04:53 - Server started   │
│ ERROR 2025-11-12 22:05:15 - Connection failed│
│ WARN  2025-11-12 22:05:20 - Slow query       │
│ ...                                           │
└──────────────────────────────────────────────┘
```

### 颜色编码
- 🟢 **INFO** - 蓝色标记
- 🔴 **ERROR** - 红色背景+红色文字
- 🟡 **WARNING** - 黄色背景+黄色文字
- ⚪ **DEBUG** - 灰色文字

---

## 🔧 **API端点**

### 1. 日志查看器页面
```
GET /logs
```
返回HTML页面

### 2. 获取日志文件列表
```
GET /api/logs/files
```
返回所有可用的日志文件

### 3. 获取日志内容
```
GET /api/logs/content?file=/tmp/logs/xxx.log&level=ERROR&search=timeout&lines=500
```

参数：
- `file`: 日志文件路径
- `level`: 过滤级别 (ALL/ERROR/WARNING/INFO)
- `search`: 搜索关键词
- `lines`: 返回最后N行（默认500）

### 4. 下载日志文件
```
GET /api/logs/download?file=/tmp/logs/xxx.log
```
下载原始日志文件

---

## 💡 **使用场景**

### 场景1：监控错误
1. 访问 `/logs`
2. 选择"仅错误"过滤
3. 实时查看所有错误日志
4. 搜索特定错误关键词

### 场景2：调试问题
1. 重现问题
2. 在日志页面搜索相关关键词
3. 查看完整的错误堆栈
4. 下载日志用于深入分析

### 场景3：性能监控
1. 搜索"slow"、"timeout"等关键词
2. 查看警告级别日志
3. 分析性能瓶颈

### 场景4：生产环境监控
1. 部署到VM后访问 `https://your-app/logs`
2. 设置自动刷新
3. 实时监控生产环境状态
4. 发现问题立即响应

---

## 🆚 **与Replit Publishing Logs对比**

| 功能 | Replit Publishing Logs | 内置日志监控 |
|------|----------------------|-------------|
| **访问位置** | Publishing工具 → Logs Tab | 应用内 `/logs` 页面 |
| **自定义** | ❌ 无法自定义 | ✅ 可以自定义界面 |
| **搜索** | ✅ 基础搜索 | ✅ 实时搜索 + 高亮 |
| **过滤** | ✅ 错误过滤 | ✅ 多级别过滤 |
| **下载** | ❌ 不支持 | ✅ 支持下载 |
| **自动刷新** | ❌ 需要手动刷新 | ✅ 每5秒自动刷新 |
| **统计** | ❌ 无统计 | ✅ 实时统计错误/警告数 |
| **集成** | ❌ 独立工具 | ✅ 集成在应用内 |
| **分享** | ❌ 难以分享 | ✅ 可直接分享URL |

---

## 🎯 **最佳实践**

### 1. 日常监控
- 访问 `/logs`
- 选择"仅错误"
- 每天检查一次

### 2. 生产环境
- 将 `/logs` 添加到收藏夹
- 部署后立即检查日志
- 发现错误立即处理

### 3. 调试问题
- 重现问题后立即查看日志
- 使用搜索功能定位错误
- 下载日志用于详细分析

### 4. 性能优化
- 搜索"slow"、"timeout"关键词
- 查看警告级别日志
- 识别性能瓶颈

---

## 🔒 **安全建议**

### 生产环境访问控制
如果需要保护日志页面，可以添加认证：

```python
# 在main.py中添加
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials

security = HTTPBasic()

def verify_credentials(credentials: HTTPBasicCredentials = Depends(security)):
    """简单的HTTP基础认证"""
    correct_username = os.getenv("LOGS_USERNAME", "admin")
    correct_password = os.getenv("LOGS_PASSWORD", "password")
    
    if credentials.username != correct_username or credentials.password != correct_password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    return credentials.username

@app.get("/logs")
async def logs_viewer_page(
    request: Request,
    username: str = Depends(verify_credentials)
):
    """日志查看器页面（需要认证）"""
    return templates.TemplateResponse("logs_viewer.html", {"request": request})
```

然后设置环境变量：
```bash
LOGS_USERNAME=admin
LOGS_PASSWORD=your-secure-password
```

---

## 📱 **移动端访问**

日志查看器完全响应式，支持手机和平板访问：
- 自适应布局
- 触摸友好的控件
- 滚动查看长日志

---

## 🎉 **总结**

✅ **已完成**：
- ✅ 在VM内部创建日志查看Web页面
- ✅ 实时查看和搜索功能
- ✅ 错误统计和过滤
- ✅ 自动刷新机制
- ✅ 下载日志功能
- ✅ VS Code风格深色主题

**现在您可以直接在应用内查看所有日志，无需依赖Replit的Publishing界面！** 🎊

---

**立即访问**：http://localhost:5000/logs
