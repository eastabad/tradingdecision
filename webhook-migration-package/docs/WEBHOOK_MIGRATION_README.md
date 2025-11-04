# 🚀 Webhook信号过滤系统 - 新项目迁移包

## 📦 项目简介

这是一个从TradingView数据采集系统中**完全独立**的Webhook信号过滤系统。

### ✨ 核心功能

- ✅ 接收TradingView webhook信号
- ✅ 两阶段智能过滤（ABC评级 + HTF验证）
- ✅ URL切换重试机制（最多3次）
- ✅ 自动转发通过的信号
- ✅ Discord实时通知
- ✅ **轻量级Web管理界面**（无Streamlit）:
  - 📋 过滤规则管理（CRUD）
  - 📊 信号处理列表查看

### 🛠️ 技术栈

- **后端**: FastAPI + uvicorn
- **前端**: Jinja2模板 + HTML/CSS/JS
- **数据库**: PostgreSQL (Neon)
- **数据采集**: Node.js + TradingView scraper
- **部署**: Replit Autoscale (端口5000)

---

## 📚 完整文档索引

### 主要文档

| 文档 | 描述 |
|------|------|
| **[WEBHOOK_PROJECT_MIGRATION_GUIDE.md](./WEBHOOK_PROJECT_MIGRATION_GUIDE.md)** | 📖 主迁移指南 - 项目概述、配置文件、main.py |
| **[WEBHOOK_TEMPLATES.md](./WEBHOOK_TEMPLATES.md)** | 🎨 HTML模板和CSS - 规则管理页、信号列表页 |
| **[WEBHOOK_DATABASE.md](./WEBHOOK_DATABASE.md)** | 🗄️ 数据库脚本 - 表结构、导出/导入工具 |
| **[WEBHOOK_DEPLOYMENT_GUIDE.md](./WEBHOOK_DEPLOYMENT_GUIDE.md)** | 🚀 部署指南 - 环境变量、完整部署步骤 |

### 辅助文档

| 文档 | 描述 |
|------|------|
| **[URL_RETRY_MECHANISM.md](./URL_RETRY_MECHANISM.md)** | 🔄 URL重试机制说明 |

---

## 🎯 快速开始（5步部署）

### 第1步：创建新Repl

1. 访问 https://replit.com
2. 创建 **Python** 项目
3. 命名：`webhook-signal-filter`

### 第2步：复制配置文件

按照 `WEBHOOK_PROJECT_MIGRATION_GUIDE.md` 创建：
- `.replit`
- `replit.nix`
- `pyproject.toml`
- `package.json`

### 第3步：复制代码文件

#### 新创建的文件（从文档中复制）
- `main.py` ← 从 `WEBHOOK_PROJECT_MIGRATION_GUIDE.md`
- `templates/*.html` ← 从 `WEBHOOK_TEMPLATES.md`
- `static/css/style.css` ← 从 `WEBHOOK_TEMPLATES.md`
- `database_schema.sql` ← 从 `WEBHOOK_DATABASE.md`
- `import_data.py` ← 从 `WEBHOOK_DATABASE.md`

#### 从旧项目复制（保持原样）
- `signal_processor.py`
- `intelligent_filter.py`
- `trend_filter.py`
- `signal_pre_filter.py`
- `signal_filter_rules.py`
- `timeframe_mapper.py`
- `discord_dm_notifier.py`
- `chart_url_manager.py`
- `tradingview_scraper.js`
- `chart_urls.json`

### 第4步：配置环境变量

在Replit Secrets中添加：

```json
{
  "DATABASE_URL": "postgresql://...",
  "TRADINGVIEW_SESSION_ID": "...",
  "TARGET_API_URL": "https://...",
  "DISCORD_BOT_TOKEN": "...",
  "DISCORD_CHANNEL_ID": "...",
  "MAX_CONCURRENT_SIGNALS": "5"
}
```

详见 `WEBHOOK_DEPLOYMENT_GUIDE.md`

### 第5步：初始化并运行

```bash
# 安装依赖
pip install fastapi uvicorn python-multipart jinja2 psycopg2-binary requests slowapi discord.py
npm install

# 初始化数据库
psql $DATABASE_URL < database_schema.sql

# 运行应用
uvicorn main:app --host 0.0.0.0 --port 5000
```

---

## 📋 文件结构预览

```
webhook-signal-filter/
├── .replit                       # Replit配置
├── replit.nix                    # Nix依赖
├── pyproject.toml                # Python依赖
├── package.json                  # Node依赖
├── main.py                       # FastAPI主应用 ⭐
│
├── signal_processor.py           # 信号处理器
├── intelligent_filter.py         # 智能过滤器
├── trend_filter.py               # 趋势过滤器
├── signal_pre_filter.py          # 预过滤器
├── timeframe_mapper.py           # 时间框架映射
├── discord_dm_notifier.py        # Discord通知
├── chart_url_manager.py          # URL管理
│
├── tradingview_scraper.js        # TradingView采集
├── chart_urls.json               # URL池配置
│
├── templates/                    # HTML模板
│   ├── base.html
│   ├── rules.html               # 规则管理页面 ⭐
│   └── signals.html             # 信号列表页面 ⭐
│
├── static/                       # 静态资源
│   └── css/
│       └── style.css            # CSS样式 ⭐
│
├── database_schema.sql           # 数据库表结构
├── import_data.py               # 数据导入脚本
│
└── 文档/
    ├── WEBHOOK_PROJECT_MIGRATION_GUIDE.md
    ├── WEBHOOK_TEMPLATES.md
    ├── WEBHOOK_DATABASE.md
    └── WEBHOOK_DEPLOYMENT_GUIDE.md
```

---

## 🔑 核心特性说明

### 1. 轻量级Web界面

**规则管理页面** (`/rules`)
- 查看所有过滤规则
- 添加新规则（支持JSON条件配置）
- 启用/禁用规则
- 删除规则

**信号列表页面** (`/signals`)
- 分页显示所有信号
- 按状态筛选（pending/processing/completed/failed）
- 查看信号详情
- 实时刷新（每30秒）

### 2. Webhook API

- **端点**: `/webhook/signal`
- **方法**: POST
- **限流**: 100次/分钟
- **处理**: 异步后台线程池（最多5个并发）

### 3. 信号过滤流程

```
TradingView Webhook
    ↓
保存到数据库 (pending)
    ↓
异步处理线程池
    ↓
┌─────────────────────┐
│ 阶段1: ABC评级      │ ← 采集15m数据
│ (current timeframe) │
└─────────────────────┘
    ↓
┌─────────────────────┐
│ 阶段2: HTF验证      │ ← 采集1h数据
│ (higher timeframe)  │
└─────────────────────┘
    ↓
最终决策 (pass/strongpass/reject)
    ↓
转发到目标API + Discord通知
    ↓
更新数据库 (completed)
```

### 4. URL重试机制

- 数据采集失败时自动切换URL
- 最多尝试3个不同的Chart URL
- 覆盖所有失败场景（超时、解析错误等）
- 详见 `URL_RETRY_MECHANISM.md`

---

## 🗄️ 数据库表

### 主要表结构

**signal_events** - 信号事件
```sql
id, ticker, action, timeframe, price, indicator,
htf_timeframe, final_decision, decision_reason,
filter_analysis (JSONB), raw_data (JSONB),
status, created_at, updated_at
```

**filter_rules** - 过滤规则
```sql
id, name, description, direction, 
conditions (JSONB), priority, result,
is_active, created_at, updated_at
```

**chart_urls** - Chart URL配置（可选）
```sql
id, url, chart_id, is_active, priority,
success_count, failure_count, last_used_at
```

---

## 🔧 环境变量说明

### 必需变量

| 变量 | 说明 |
|------|------|
| `DATABASE_URL` | PostgreSQL连接URL |
| `TRADINGVIEW_SESSION_ID` | TradingView会话ID |
| `TARGET_API_URL` | 信号转发目标 |

### Discord通知（可选）

| 变量 | 说明 |
|------|------|
| `DISCORD_BOT_TOKEN` | Bot令牌 |
| `DISCORD_CHANNEL_ID` | 频道ID |

### 其他配置

| 变量 | 默认值 |
|------|--------|
| `MAX_CONCURRENT_SIGNALS` | `5` |
| `WEBHOOK_SECRET` | `your-secret-key` |

---

## ✅ 部署检查清单

部署前确认：

- [ ] 所有必需文件已创建
- [ ] 从旧项目复制的10个文件已就位
- [ ] 环境变量已配置
- [ ] PostgreSQL数据库已创建
- [ ] 数据库表已初始化
- [ ] Python + Node.js依赖已安装
- [ ] Chart URLs配置文件存在
- [ ] 健康检查通过 (`/health`)
- [ ] Web界面可访问 (`/signals`, `/rules`)
- [ ] Webhook测试成功

---

## 🆘 需要帮助？

### 查看详细文档

1. **不知道如何开始？** → 阅读 `WEBHOOK_DEPLOYMENT_GUIDE.md`
2. **Web界面不显示？** → 检查 `WEBHOOK_TEMPLATES.md`
3. **数据库问题？** → 参考 `WEBHOOK_DATABASE.md`
4. **数据采集失败？** → 查看 `URL_RETRY_MECHANISM.md`

### 常见问题

**Q: 为什么不用Streamlit？**
A: 新项目使用FastAPI + Jinja2，更轻量，只需要两个简单页面。

**Q: 数据会丢失吗？**
A: 不会。提供了完整的导出/导入脚本。

**Q: 需要多长时间部署？**
A: 熟悉流程后约15-30分钟。

**Q: 可以使用现有数据库吗？**
A: 可以。支持导入旧数据。

---

## 📊 项目规模

| 类别 | 数量 |
|------|------|
| Python文件 | 11个 |
| JavaScript文件 | 1个 |
| HTML模板 | 3个 |
| CSS文件 | 1个 |
| 配置文件 | 5个 |
| 数据库表 | 3个 |
| 文档页数 | ~50页 |

---

## 🎉 开始迁移

1. 打开 `WEBHOOK_DEPLOYMENT_GUIDE.md`
2. 跟随步骤逐步操作
3. 遇到问题查看对应文档
4. 完成后进行验证测试

**祝您部署顺利！** 🚀

---

**创建日期**: 2025-11-04  
**文档版本**: 1.0  
**适用于**: Replit Autoscale部署
