========================================
Webhook信号过滤系统 - 迁移包
========================================

📦 包含内容：

1. /docs/ - 完整迁移文档（6个）
   - WEBHOOK_MIGRATION_README.md - 总览（从这里开始！）
   - WEBHOOK_PROJECT_MIGRATION_GUIDE.md - 主指南
   - WEBHOOK_TEMPLATES.md - HTML模板和CSS
   - WEBHOOK_DATABASE.md - 数据库脚本
   - WEBHOOK_DEPLOYMENT_GUIDE.md - 部署指南
   - URL_RETRY_MECHANISM.md - URL重试机制说明

2. /core-modules/ - 核心Python模块（10个文件）
   从旧项目复制的文件，新项目直接使用：
   - signal_processor.py
   - intelligent_filter.py
   - trend_filter.py
   - signal_pre_filter.py
   - signal_filter_rules.py
   - timeframe_mapper.py
   - discord_dm_notifier.py
   - chart_url_manager.py
   - tradingview_scraper.js
   - chart_urls.json

========================================
🚀 快速开始：
========================================

第1步：阅读文档
   打开 docs/WEBHOOK_MIGRATION_README.md

第2步：创建新Repl
   在Replit创建新的Python项目

第3步：按指南部署
   跟随 docs/WEBHOOK_DEPLOYMENT_GUIDE.md 操作

========================================
📋 文件清单：
========================================

总计：
- 6个文档文件
- 10个核心代码文件
- 1个说明文件（本文件）

========================================
⚠️ 重要提示：
========================================

1. core-modules/ 中的文件直接复制到新项目根目录
2. 按照文档中的说明创建其他必要文件（main.py、模板等）
3. 配置环境变量（DATABASE_URL、TRADINGVIEW_SESSION_ID等）
4. 初始化数据库表
5. 安装依赖并运行

========================================
📞 需要帮助？
========================================

查看文档：
- 不知如何开始 → WEBHOOK_DEPLOYMENT_GUIDE.md
- 数据库问题 → WEBHOOK_DATABASE.md
- Web界面问题 → WEBHOOK_TEMPLATES.md

========================================
创建日期: 2025-11-04
版本: 1.0
========================================
