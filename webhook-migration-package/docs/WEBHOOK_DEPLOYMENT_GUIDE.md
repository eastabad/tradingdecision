# Webhook信号过滤系统 - 完整部署指南

## 🎯 快速部署步骤总览

1. ✅ 在Replit创建新Python项目
2. ✅ 复制所有文件到新项目
3. ✅ 配置环境变量（Secrets）
4. ✅ 创建PostgreSQL数据库
5. ✅ 执行数据库初始化脚本
6. ✅ 安装依赖并运行

---

## 📁 完整文件清单

### 必需文件（请按顺序创建）

#### 1. 配置文件（根目录）
```
.replit
replit.nix
pyproject.toml
package.json
```

#### 2. 主应用文件
```
main.py
```

#### 3. 核心过滤模块（从旧项目复制）
```
signal_processor.py
intelligent_filter.py
trend_filter.py
signal_pre_filter.py
signal_filter_rules.py
timeframe_mapper.py
discord_dm_notifier.py
chart_url_manager.py
```

#### 4. JavaScript采集脚本
```
tradingview_scraper.js
```

#### 5. 配置文件
```
chart_urls.json
```

#### 6. Web界面文件
```
templates/base.html
templates/rules.html
templates/signals.html
static/css/style.css
```

#### 7. 数据库相关
```
database_schema.sql
export_data.py (在旧项目中使用)
import_data.py (在新项目中使用)
```

---

## 🔧 环境变量配置

在Replit的Secrets中配置以下环境变量：

### 必需的环境变量

| 变量名 | 说明 | 示例值 |
|--------|------|--------|
| `DATABASE_URL` | PostgreSQL数据库连接URL | `postgresql://user:pass@host:5432/db` |
| `TRADINGVIEW_SESSION_ID` | TradingView Session ID | `your_session_id_here` |
| `TARGET_API_URL` | 信号转发目标API地址 | `https://tvdata.tdindicator.top/webhook/...` |
| `DISCORD_BOT_TOKEN` | Discord Bot Token（用于通知） | `MTQyMzQ1NDg2NDI0NzIyNjQxOA...` |
| `DISCORD_CHANNEL_ID` | Discord频道ID（用于通知） | `1434676170187739196` |

### 可选的环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `WEBHOOK_SECRET` | Webhook签名密钥 | `your-secret-key` |
| `MAX_CONCURRENT_SIGNALS` | 最大并发处理信号数 | `5` |
| `ALLOWED_IPS` | 允许的IP白名单（逗号分隔） | ` ` (空) |

### 如何配置环境变量

1. 在Replit左侧工具栏，点击🔒 **Secrets**
2. 点击 **"Edit as JSON"**
3. 粘贴以下JSON（替换为您的真实值）：

```json
{
  "DATABASE_URL": "postgresql://user:pass@host:5432/dbname",
  "TRADINGVIEW_SESSION_ID": "your_tradingview_session_id",
  "TARGET_API_URL": "https://tvdata.tdindicator.top/webhook/tradingview/YOUR_USER_ID/YOUR_TOKEN",
  "DISCORD_BOT_TOKEN": "YOUR_DISCORD_BOT_TOKEN",
  "DISCORD_CHANNEL_ID": "YOUR_DISCORD_CHANNEL_ID",
  "WEBHOOK_SECRET": "your-webhook-secret-key",
  "MAX_CONCURRENT_SIGNALS": "5"
}
```

4. 点击 **"Save"**

---

## 🗄️ 数据库设置

### 选项1：创建新的PostgreSQL数据库

如果您需要全新的数据库：

1. 在Replit中，点击左侧的 **"Database"**
2. 选择 **"PostgreSQL"**
3. 点击 **"Create Database"**
4. 复制生成的 `DATABASE_URL` 到 Secrets

### 选项2：使用现有数据库

如果您已有PostgreSQL数据库：

1. 直接将数据库URL配置到 `DATABASE_URL` Secret
2. 确保数据库可以从Replit访问

### 初始化数据库表

#### 方法1：使用psql命令（推荐）

```bash
# 在Shell中运行
psql $DATABASE_URL < database_schema.sql
```

#### 方法2：使用Python脚本

创建 `init_database.py`：

```python
import os
import psycopg2

DATABASE_URL = os.getenv('DATABASE_URL')

# 读取SQL文件
with open('database_schema.sql', 'r') as f:
    schema_sql = f.read()

# 执行SQL
conn = psycopg2.connect(DATABASE_URL)
cursor = conn.cursor()
cursor.execute(schema_sql)
conn.commit()
cursor.close()
conn.close()

print("✅ 数据库表创建成功！")
```

然后运行：
```bash
python init_database.py
```

---

## 📥 数据迁移

### 步骤1：导出旧项目数据

在**旧项目**中：

```bash
python export_data.py
```

会生成3个JSON文件：
- `signal_events_export.json`
- `filter_rules_export.json`
- `chart_urls_export.json`

### 步骤2：复制文件到新项目

1. 下载这3个JSON文件
2. 在新项目中上传这3个文件到根目录

### 步骤3：导入到新数据库

在**新项目**中：

```bash
python import_data.py
```

---

## 📦 安装依赖

### Python依赖

```bash
pip install -r <(python -c "import tomli; print('\n'.join(tomli.load(open('pyproject.toml', 'rb'))['project']['dependencies']))")
```

或手动安装：

```bash
pip install fastapi uvicorn python-multipart jinja2 psycopg2-binary requests slowapi discord.py python-dotenv
```

### Node.js依赖

```bash
npm install
```

这将安装 `@mathieuc/tradingview`

---

## 🚀 启动应用

### 开发模式（手动启动）

```bash
uvicorn main:app --host 0.0.0.0 --port 5000 --reload
```

### 生产模式（Autoscale部署）

1. 确保 `.replit` 文件已正确配置
2. 点击顶部的 **"Run"** 按钮
3. 应用将自动启动在端口5000

---

## ✅ 验证部署

### 1. 健康检查

访问：`https://your-repl-name.your-username.repl.co/health`

应该返回：
```json
{
  "status": "healthy",
  "database": "connected",
  "timestamp": "2025-11-04T12:00:00"
}
```

### 2. 访问Web界面

- 信号列表：`https://your-repl-name.your-username.repl.co/signals`
- 规则管理：`https://your-repl-name.your-username.repl.co/rules`

### 3. 测试Webhook接收

使用curl或Postman测试：

```bash
curl -X POST https://your-repl-name.your-username.repl.co/webhook/signal \
  -H "Content-Type: application/json" \
  -d '{
    "ticker": "AAPL",
    "action": "buy",
    "timeframe": "15m",
    "price": 180.50,
    "indicator": "TSI=-25.5",
    "timestamp": "2025-11-04T12:00:00"
  }'
```

应该返回：
```json
{
  "status": "success",
  "message": "Signal received and queued for processing",
  "signal_id": 1
}
```

---

## 📊 Chart URLs配置

### `chart_urls.json` 示例

```json
{
  "chart_urls": [
    "https://www.tradingview.com/chart/H9T0AnUL/",
    "https://www.tradingview.com/chart/HwUrNhhJ/",
    "https://www.tradingview.com/chart/DyooFBfn/",
    "https://www.tradingview.com/chart/xyz123abc/",
    "https://www.tradingview.com/chart/def456ghi/"
  ]
}
```

从旧项目复制此文件，或手动创建。

---

## 🔒 TradingView Session ID获取

### 获取步骤

1. 登录 https://www.tradingview.com
2. 打开浏览器开发者工具（F12）
3. 切换到 **Application** 标签（Chrome）或 **Storage** 标签（Firefox）
4. 在左侧找到 **Cookies** → `https://www.tradingview.com`
5. 找到名为 `sessionid` 的cookie
6. 复制其值
7. 粘贴到环境变量 `TRADINGVIEW_SESSION_ID`

**注意**：Session ID会过期，需要定期更新。

---

## 🔔 Discord通知配置

### 创建Discord Bot（如果没有）

1. 访问 https://discord.com/developers/applications
2. 点击 **"New Application"**
3. 填写名称，创建应用
4. 左侧点击 **"Bot"**
5. 点击 **"Add Bot"**
6. 点击 **"Reset Token"** 获取Bot Token
7. 复制Token到环境变量 `DISCORD_BOT_TOKEN`

### 邀请Bot到服务器

1. 左侧点击 **"OAuth2"** → **"URL Generator"**
2. 勾选 **Scopes**: `bot`
3. 勾选 **Bot Permissions**: `Send Messages`, `View Channels`
4. 复制生成的URL，在浏览器中打开
5. 选择您的服务器，授权Bot

### 获取频道ID

1. 在Discord中，开启开发者模式（设置 → 高级 → 开发者模式）
2. 右键点击目标频道
3. 选择 **"复制频道ID"**
4. 粘贴到环境变量 `DISCORD_CHANNEL_ID`

---

## 📝 完整的文件复制清单

### 从旧项目复制（保持原样）

| 文件 | 大小 | 说明 |
|------|------|------|
| `signal_processor.py` | ~35KB | ✅ 核心信号处理器 |
| `intelligent_filter.py` | ~20KB | ✅ 智能过滤器 |
| `trend_filter.py` | ~15KB | ✅ 趋势过滤器 |
| `signal_pre_filter.py` | ~8KB | ✅ 预过滤器 |
| `signal_filter_rules.py` | ~9KB | ✅ 过滤规则定义 |
| `timeframe_mapper.py` | ~10KB | ✅ 时间框架映射 |
| `discord_dm_notifier.py` | ~12KB | ✅ Discord通知 |
| `chart_url_manager.py` | ~10KB | ✅ Chart URL管理 |
| `tradingview_scraper.js` | ~8KB | ✅ TradingView采集 |
| `chart_urls.json` | ~1KB | ✅ URL池配置 |

### 新创建的文件

| 文件 | 来源 | 说明 |
|------|------|------|
| `main.py` | WEBHOOK_PROJECT_MIGRATION_GUIDE.md | ✅ FastAPI主应用 |
| `templates/base.html` | WEBHOOK_TEMPLATES.md | ✅ HTML基础模板 |
| `templates/rules.html` | WEBHOOK_TEMPLATES.md | ✅ 规则管理页面 |
| `templates/signals.html` | WEBHOOK_TEMPLATES.md | ✅ 信号列表页面 |
| `static/css/style.css` | WEBHOOK_TEMPLATES.md | ✅ CSS样式 |
| `database_schema.sql` | WEBHOOK_DATABASE.md | ✅ 数据库表结构 |
| `import_data.py` | WEBHOOK_DATABASE.md | ✅ 数据导入脚本 |

---

## 🐛 常见问题排查

### 问题1：数据库连接失败

**症状**：
```
psycopg2.OperationalError: could not connect to server
```

**解决**：
1. 检查 `DATABASE_URL` 是否正确配置
2. 确认数据库服务是否运行
3. 检查网络连接和防火墙

### 问题2：TradingView采集超时

**症状**：
```
❌ 采集超时（45秒）
```

**解决**：
1. 检查 `TRADINGVIEW_SESSION_ID` 是否过期
2. 验证Chart URL是否有效
3. 检查网络连接

### 问题3：Discord通知失败

**症状**：
```
❌ Discord通知发送失败
```

**解决**：
1. 检查 `DISCORD_BOT_TOKEN` 是否正确
2. 确认Bot已加入服务器
3. 验证频道ID是否正确
4. 检查Bot权限

### 问题4：模板文件找不到

**症状**：
```
TemplateNotFound: base.html
```

**解决**：
1. 确认创建了 `templates/` 目录
2. 检查HTML文件是否在正确的路径
3. 验证文件名大小写

### 问题5：静态文件404

**症状**：
```
GET /static/css/style.css 404 Not Found
```

**解决**：
1. 确认创建了 `static/css/` 目录
2. 检查CSS文件路径
3. 重启应用

---

## 📊 性能优化建议

### 1. 数据库索引

所有必要的索引已在 `database_schema.sql` 中创建。

### 2. 并发控制

调整 `MAX_CONCURRENT_SIGNALS` 环境变量：
- 低配置：`3`
- 中等配置：`5`（默认）
- 高配置：`10`

### 3. 日志级别

在生产环境，可以修改 `main.py` 中的日志级别：

```python
logging.basicConfig(
    level=logging.WARNING,  # 改为WARNING减少日志输出
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

---

## 🎯 下一步

部署完成后，您可以：

1. **配置TradingView Webhook**
   - 在TradingView中添加Webhook URL
   - URL格式：`https://your-repl-name.your-username.repl.co/webhook/signal`

2. **创建过滤规则**
   - 访问规则管理页面
   - 添加适合您交易策略的规则

3. **监控系统运行**
   - 定期查看信号列表
   - 检查过滤效果
   - 监控Discord通知

4. **备份数据**
   - 定期导出数据库
   - 保存规则配置
   - 备份环境变量

---

## 📖 相关文档

- [WEBHOOK_PROJECT_MIGRATION_GUIDE.md](./WEBHOOK_PROJECT_MIGRATION_GUIDE.md) - 主迁移指南
- [WEBHOOK_TEMPLATES.md](./WEBHOOK_TEMPLATES.md) - HTML模板和CSS
- [WEBHOOK_DATABASE.md](./WEBHOOK_DATABASE.md) - 数据库脚本
- [URL_RETRY_MECHANISM.md](./URL_RETRY_MECHANISM.md) - URL重试机制

---

## ✅ 部署检查清单

部署前请确认：

- [ ] 所有文件已复制到新项目
- [ ] 环境变量已正确配置
- [ ] PostgreSQL数据库已创建
- [ ] 数据库表已初始化
- [ ] Python依赖已安装
- [ ] Node.js依赖已安装
- [ ] Chart URLs已配置
- [ ] TradingView Session ID有效
- [ ] Discord Bot已配置
- [ ] 健康检查通过
- [ ] Web界面可访问
- [ ] Webhook接收测试成功

---

**🎉 恭喜！您的Webhook信号过滤系统已部署完成！**
