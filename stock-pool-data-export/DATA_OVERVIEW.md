# 股票池数据概览

**导出时间：** 2025-11-04 19:51:21  
**数据来源：** TradingView数据采集器主项目

---

## 📊 数据统计

### Stock Pool（股票池）
- **总记录数：** 531条
- **数据表：** `stock_pool`
- **用途：** 全局股票池，管理所有可采集的股票

### Collection List Stocks（采集列表股票）
- **总记录数：** 255条
- **数据表：** `collection_list_stocks`
- **列表数量：** 3个
- **用途：** 按业务需求分组的股票列表

---

## 📋 采集列表详情

| List ID | 股票数量 | 用途 |
|---------|---------|------|
| 1 | 63只 | 日常采集（15分钟、60分钟双时间框架） |
| 10 | 66只 | 能源行业（60分钟） |
| 11 | 126只 | NQ剩余（60分钟） |

---

## 🏢 交易所分布

主要交易所：
- **NASDAQ** - 纳斯达克（科技股为主）
- **NYSE** - 纽约证券交易所（传统蓝筹股）

---

## 🏭 行业分类

主要行业分类包括：
- Technology services（技术服务）
- Electronic technology（电子技术）
- Health technology（健康技术）
- Consumer services（消费服务）
- Finance（金融）
- Energy（能源）
- AI（人工智能）
- 等更多行业...

---

## 📦 导出文件说明

### 1. SQL导入文件（推荐用于生产环境）

**stock_pool_import.sql** (199 KB)
- 包含完整表结构定义
- 包含所有索引
- 使用 `ON CONFLICT DO UPDATE` 自动处理重复数据
- 531条INSERT语句

**collection_list_stocks_import.sql** (67 KB)
- 采集列表股票数据
- 255条INSERT语句

**使用方法：**
```bash
psql $DATABASE_URL -f stock_pool_import.sql
psql $DATABASE_URL -f collection_list_stocks_import.sql
```

---

### 2. JSON数据文件（推荐用于程序处理）

**stock_pool_export.json** (142 KB)
- 标准JSON格式
- 完整的字段信息
- 适合Python/Node.js导入

**collection_list_stocks_export.json** (47 KB)
- 采集列表数据

**collection_lists_grouped.json** (29 KB)
- 按list_id分组的股票列表
- 便于按列表快速查找

**使用方法：**
```python
import json
with open('stock_pool_export.json', 'r') as f:
    stocks = json.load(f)
```

---

### 3. CSV文件（推荐用于查看和Excel处理）

**stock_pool_export.csv** (59 KB)
- 可用Excel/Numbers打开
- 便于人工查看和编辑

**collection_list_stocks_export.csv** (18 KB)
- 采集列表CSV

**使用方法：**
- 直接用Excel打开查看
- 或导入到数据库管理工具

---

## 🚀 快速开始

### 方案1：使用快速导入脚本（最简单）

```bash
# 解压数据包
tar -xzf stock-pool-data-export.tar.gz
cd webhook_migration

# 运行快速导入脚本
python quick_import.py
```

脚本会自动：
1. ✅ 创建表结构和索引
2. ✅ 导入所有数据
3. ✅ 处理重复数据（自动更新）
4. ✅ 验证导入结果
5. ✅ 显示统计信息

---

### 方案2：使用SQL脚本（适合DBA）

```bash
# 导入stock_pool
psql $DATABASE_URL -f stock_pool_import.sql

# 导入collection_list_stocks
psql $DATABASE_URL -f collection_list_stocks_import.sql
```

---

### 方案3：手动导入（适合小批量测试）

```python
import json
import psycopg2

# 读取数据
with open('stock_pool_export.json', 'r') as f:
    data = json.load(f)

# 连接数据库
conn = psycopg2.connect(DATABASE_URL)
cursor = conn.cursor()

# 导入前10条作为测试
for item in data[:10]:
    cursor.execute(
        "INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) "
        "VALUES (%s, %s, %s, %s, %s) ON CONFLICT (stock_code) DO NOTHING",
        (item['stock_code'], item['company_name'], item['industry'], 
         item['exchange'], item['is_active'])
    )

conn.commit()
```

---

## ⚠️ 重要说明

1. **字符编码**：所有文件使用 UTF-8 编码，完整支持中文
2. **重复处理**：SQL脚本使用 `ON CONFLICT` 自动处理，不会产生重复数据
3. **数据验证**：导入后建议运行快速验证：
   ```sql
   SELECT COUNT(*) FROM stock_pool;  -- 应该得到 531
   SELECT COUNT(*) FROM collection_list_stocks;  -- 应该得到 255
   ```
4. **索引优化**：SQL脚本已包含必要的索引，无需手动创建

---

## 🔗 相关文档

- [股票池数据使用指南](STOCK_POOL_DATA_README.md)
- [Webhook项目迁移指南](WEBHOOK_PROJECT_MIGRATION_GUIDE.md)
- [数据库Schema说明](WEBHOOK_DATABASE.md)
- [部署指南](WEBHOOK_DEPLOYMENT_GUIDE.md)

---

## 💡 使用建议

### 在Webhook项目中的应用

1. **信号过滤**：使用stock_pool筛选有效股票
   ```python
   # 只处理stock_pool中启用的股票
   cursor.execute(
       "SELECT stock_code FROM stock_pool WHERE is_active = true"
   )
   ```

2. **行业分析**：基于industry字段进行行业过滤
   ```python
   # 获取所有科技股
   cursor.execute(
       "SELECT stock_code FROM stock_pool WHERE industry LIKE '%Technology%'"
   )
   ```

3. **交易所过滤**：按交易所筛选
   ```python
   # 只处理NASDAQ股票
   cursor.execute(
       "SELECT stock_code FROM stock_pool WHERE exchange = 'NASDAQ'"
   )
   ```

4. **验证信号**：检查信号股票是否在池中
   ```python
   def is_valid_stock(symbol):
       cursor.execute(
           "SELECT 1 FROM stock_pool WHERE stock_code = %s AND is_active = true",
           (symbol,)
       )
       return cursor.fetchone() is not None
   ```

---

**数据版本：** v1.0  
**最后更新：** 2025-11-04  
**维护者：** TradingView数据采集器项目
