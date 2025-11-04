# 股票池数据导出包

**导出时间：** 2025-11-04 19:51:21

## 📦 包含文件

### Stock Pool（股票池）
- `stock_pool_export.csv` - CSV格式数据（Excel可打开）
- `stock_pool_export.json` - JSON格式数据（易读）
- `stock_pool_import.sql` - SQL导入脚本（带表结构）

### Collection List Stocks（采集列表股票）
- `collection_list_stocks_export.csv` - CSV格式数据
- `collection_list_stocks_export.json` - JSON格式数据
- `collection_lists_grouped.json` - 按list_id分组的JSON
- `collection_list_stocks_import.sql` - SQL导入脚本

## 📋 数据表结构

### stock_pool
```sql
CREATE TABLE stock_pool (
    id SERIAL PRIMARY KEY,
    stock_code VARCHAR(20) NOT NULL UNIQUE,  -- 股票代码（唯一）
    company_name VARCHAR(255),               -- 公司名称
    industry VARCHAR(100),                   -- 行业分类
    exchange VARCHAR(20) DEFAULT 'NASDAQ',   -- 交易所
    is_active BOOLEAN DEFAULT true,          -- 是否启用
    created_at TIMESTAMP,                    -- 创建时间
    updated_at TIMESTAMP                     -- 更新时间
);
```

### collection_list_stocks
```sql
CREATE TABLE collection_list_stocks (
    id SERIAL PRIMARY KEY,
    list_id INTEGER NOT NULL,                -- 列表ID
    stock_code VARCHAR(20) NOT NULL,         -- 股票代码
    company_name VARCHAR(255),               -- 公司名称
    exchange VARCHAR(20) NOT NULL,           -- 交易所
    created_at TIMESTAMP,                    -- 创建时间
    UNIQUE(list_id, stock_code)              -- 联合唯一索引
);
```

## 🚀 使用方法

### 方法1：使用SQL脚本导入（推荐）

```bash
# 导入stock_pool数据
psql $DATABASE_URL -f stock_pool_import.sql

# 导入collection_list_stocks数据
psql $DATABASE_URL -f collection_list_stocks_import.sql
```

### 方法2：使用Python脚本导入

```python
import json
import psycopg2

# 读取JSON数据
with open('stock_pool_export.json', 'r') as f:
    data = json.load(f)

# 导入到数据库
conn = psycopg2.connect(DATABASE_URL)
cursor = conn.cursor()
for item in data:
    cursor.execute(
        'INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) '
        'VALUES (%s, %s, %s, %s, %s) ON CONFLICT (stock_code) DO NOTHING',
        (item['stock_code'], item['company_name'], item['industry'], 
         item['exchange'], item['is_active'])
    )
conn.commit()
```

### 方法3：手动导入CSV（Excel/数据库工具）

1. 使用Excel打开CSV文件查看数据
2. 使用数据库管理工具（如pgAdmin）的CSV导入功能
3. 或使用PostgreSQL的COPY命令

## ⚠️ 重要说明

1. **主键冲突处理**：SQL脚本使用`ON CONFLICT DO UPDATE`自动处理重复数据
2. **数据完整性**：导入前请确保目标数据库已创建相应的表结构
3. **字符编码**：所有文件使用UTF-8编码，支持中文
4. **时间戳**：导入时会自动使用当前时间（如果原始数据没有时间戳）

## 📊 数据统计

从原项目导出的数据统计将在运行导出脚本后自动生成。

## 🔗 相关文档

- [Webhook项目迁移指南](WEBHOOK_PROJECT_MIGRATION_GUIDE.md)
- [数据库Schema说明](WEBHOOK_DATABASE.md)
- [部署指南](WEBHOOK_DEPLOYMENT_GUIDE.md)
