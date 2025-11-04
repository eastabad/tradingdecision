# Webhook信号过滤系统 - 数据库脚本

## 数据库表结构

### `database_schema.sql`
在新项目中创建数据库表

```sql
-- ============================================================================
-- 信号事件表
-- ============================================================================
CREATE TABLE IF NOT EXISTS signal_events (
    id SERIAL PRIMARY KEY,
    ticker VARCHAR(20) NOT NULL,
    action VARCHAR(20) NOT NULL,
    timeframe VARCHAR(10) NOT NULL,
    price DECIMAL(10, 2),
    indicator TEXT,
    timestamp TIMESTAMP,
    htf_timeframe VARCHAR(10),
    final_decision VARCHAR(50),
    decision_reason TEXT,
    filter_analysis JSONB,
    raw_data JSONB,
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP
);

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_signal_events_ticker ON signal_events(ticker);
CREATE INDEX IF NOT EXISTS idx_signal_events_status ON signal_events(status);
CREATE INDEX IF NOT EXISTS idx_signal_events_created_at ON signal_events(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_signal_events_final_decision ON signal_events(final_decision);

-- ============================================================================
-- 过滤规则表
-- ============================================================================
CREATE TABLE IF NOT EXISTS filter_rules (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    direction VARCHAR(10) NOT NULL CHECK (direction IN ('long', 'short')),
    conditions JSONB NOT NULL,
    priority INTEGER DEFAULT 100,
    result VARCHAR(50) NOT NULL,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP
);

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_filter_rules_direction ON filter_rules(direction);
CREATE INDEX IF NOT EXISTS idx_filter_rules_is_active ON filter_rules(is_active);
CREATE INDEX IF NOT EXISTS idx_filter_rules_priority ON filter_rules(priority);

-- ============================================================================
-- Chart URL配置表（可选）
-- ============================================================================
CREATE TABLE IF NOT EXISTS chart_urls (
    id SERIAL PRIMARY KEY,
    url TEXT NOT NULL UNIQUE,
    chart_id VARCHAR(20),
    is_active BOOLEAN DEFAULT true,
    priority INTEGER DEFAULT 100,
    success_count INTEGER DEFAULT 0,
    failure_count INTEGER DEFAULT 0,
    last_used_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_chart_urls_is_active ON chart_urls(is_active);
CREATE INDEX IF NOT EXISTS idx_chart_urls_priority ON chart_urls(priority);

-- ============================================================================
-- 添加默认规则数据
-- ============================================================================

-- Long方向规则
INSERT INTO filter_rules (name, description, direction, conditions, priority, result, is_active)
VALUES 
    ('stronglong-trend', '强做多趋势', 'long', '[{"field": "Final_maintrendScore", "operator": ">=", "value": 4}]', 10, 'strongpass', true),
    ('long-aligned', '做多趋势对齐', 'long', '[{"field": "Final_maintrendScore", "operator": ">=", "value": 2}, {"field": "Final_HTFScore", "operator": ">=", "value": 4}]', 20, 'pass', true)
ON CONFLICT (name) DO NOTHING;

-- Short方向规则
INSERT INTO filter_rules (name, description, direction, conditions, priority, result, is_active)
VALUES
    ('strongshort-trend', '强做空趋势', 'short', '[{"field": "Final_maintrendScore", "operator": "<=", "value": -4}]', 10, 'strongpass', true),
    ('short-aligned', '做空趋势对齐', 'short', '[{"field": "Final_maintrendScore", "operator": "<=", "value": -2}, {"field": "Final_HTFScore", "operator": "<=", "value": -4}]', 20, 'pass', true)
ON CONFLICT (name) DO NOTHING;

-- ============================================================================
-- 数据库函数：更新updated_at时间戳
-- ============================================================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- 为所有表添加触发器
DROP TRIGGER IF EXISTS update_signal_events_updated_at ON signal_events;
CREATE TRIGGER update_signal_events_updated_at
    BEFORE UPDATE ON signal_events
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_filter_rules_updated_at ON filter_rules;
CREATE TRIGGER update_filter_rules_updated_at
    BEFORE UPDATE ON filter_rules
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_chart_urls_updated_at ON chart_urls;
CREATE TRIGGER update_chart_urls_updated_at
    BEFORE UPDATE ON chart_urls
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

COMMIT;
```

---

## 数据导出工具

### `export_data.py`
在**旧项目**中运行此脚本，导出数据

```python
"""
数据导出工具
在旧项目中运行，导出信号和规则数据
"""

import os
import json
from datetime import datetime
import psycopg2
from psycopg2.extras import RealDictCursor

DATABASE_URL = os.getenv('DATABASE_URL')


def export_table(table_name, output_file):
    """导出表数据到JSON文件"""
    conn = psycopg2.connect(DATABASE_URL)
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    print(f"📦 导出 {table_name}...")
    
    cursor.execute(f"SELECT * FROM {table_name}")
    rows = cursor.fetchall()
    
    # 转换datetime为字符串
    for row in rows:
        for key, value in row.items():
            if isinstance(value, datetime):
                row[key] = value.isoformat()
    
    # 保存到文件
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(rows, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"✅ 已导出 {len(rows)} 条记录到 {output_file}")
    
    cursor.close()
    conn.close()


def main():
    """主函数"""
    print("=" * 60)
    print("🚀 开始导出Webhook数据...")
    print("=" * 60)
    
    # 导出信号事件
    export_table('signal_events', 'signal_events_export.json')
    
    # 导出过滤规则
    export_table('filter_rules', 'filter_rules_export.json')
    
    # 导出Chart URLs（如果存在）
    try:
        export_table('chart_urls', 'chart_urls_export.json')
    except Exception as e:
        print(f"⚠️ chart_urls表不存在或导出失败: {e}")
    
    print("=" * 60)
    print("✅ 数据导出完成！")
    print("=" * 60)
    print("\n📂 导出的文件：")
    print("  - signal_events_export.json")
    print("  - filter_rules_export.json")
    print("  - chart_urls_export.json (可选)")
    print("\n💡 请将这些文件复制到新项目中，然后运行 import_data.py")


if __name__ == "__main__":
    main()
```

---

## 数据导入工具

### `import_data.py`
在**新项目**中运行此脚本，导入数据

```python
"""
数据导入工具
在新项目中运行，导入信号和规则数据
"""

import os
import json
from datetime import datetime
import psycopg2
from psycopg2.extras import Json

DATABASE_URL = os.getenv('DATABASE_URL')


def import_table(table_name, input_file, columns):
    """从JSON文件导入数据到表"""
    if not os.path.exists(input_file):
        print(f"⚠️ 文件不存在: {input_file}，跳过")
        return
    
    conn = psycopg2.connect(DATABASE_URL)
    cursor = conn.cursor()
    
    print(f"📥 导入 {table_name} 从 {input_file}...")
    
    # 读取JSON文件
    with open(input_file, 'r', encoding='utf-8') as f:
        rows = json.load(f)
    
    if not rows:
        print(f"⚠️ {input_file} 为空，跳过")
        cursor.close()
        conn.close()
        return
    
    # 构建INSERT语句
    placeholders = ', '.join(['%s'] * len(columns))
    columns_str = ', '.join(columns)
    insert_sql = f"""
        INSERT INTO {table_name} ({columns_str})
        VALUES ({placeholders})
        ON CONFLICT DO NOTHING
    """
    
    # 批量插入
    inserted_count = 0
    for row in rows:
        try:
            values = []
            for col in columns:
                value = row.get(col)
                
                # 处理JSONB字段
                if col in ['conditions', 'raw_data', 'filter_analysis'] and value:
                    value = Json(value)
                
                # 处理时间字段
                elif col in ['created_at', 'updated_at', 'timestamp', 'last_used_at'] and value:
                    if isinstance(value, str):
                        try:
                            value = datetime.fromisoformat(value.replace('Z', '+00:00'))
                        except:
                            value = None
                
                values.append(value)
            
            cursor.execute(insert_sql, values)
            inserted_count += 1
            
        except Exception as e:
            print(f"⚠️ 插入失败: {e} | Row: {row}")
            continue
    
    conn.commit()
    print(f"✅ 已导入 {inserted_count}/{len(rows)} 条记录到 {table_name}")
    
    cursor.close()
    conn.close()


def main():
    """主函数"""
    print("=" * 60)
    print("🚀 开始导入Webhook数据...")
    print("=" * 60)
    
    # 导入信号事件
    signal_columns = [
        'id', 'ticker', 'action', 'timeframe', 'price', 'indicator', 
        'timestamp', 'htf_timeframe', 'final_decision', 'decision_reason',
        'filter_analysis', 'raw_data', 'status', 'created_at', 'updated_at'
    ]
    import_table('signal_events', 'signal_events_export.json', signal_columns)
    
    # 导入过滤规则
    rule_columns = [
        'id', 'name', 'description', 'direction', 'conditions', 
        'priority', 'result', 'is_active', 'created_at', 'updated_at'
    ]
    import_table('filter_rules', 'filter_rules_export.json', rule_columns)
    
    # 导入Chart URLs
    chart_url_columns = [
        'id', 'url', 'chart_id', 'is_active', 'priority', 
        'success_count', 'failure_count', 'last_used_at', 'created_at'
    ]
    import_table('chart_urls', 'chart_urls_export.json', chart_url_columns)
    
    # 重置序列（确保自增ID从正确的值开始）
    conn = psycopg2.connect(DATABASE_URL)
    cursor = conn.cursor()
    
    for table in ['signal_events', 'filter_rules', 'chart_urls']:
        try:
            cursor.execute(f"""
                SELECT setval(pg_get_serial_sequence('{table}', 'id'), 
                              COALESCE((SELECT MAX(id) FROM {table}), 1), 
                              false)
            """)
            print(f"✅ 重置 {table} 序列")
        except Exception as e:
            print(f"⚠️ 重置 {table} 序列失败: {e}")
    
    conn.commit()
    cursor.close()
    conn.close()
    
    print("=" * 60)
    print("✅ 数据导入完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()
```

---

## 使用步骤

### 步骤1：在旧项目中导出数据

```bash
# 在旧项目中运行
python export_data.py
```

会生成以下文件：
- `signal_events_export.json`
- `filter_rules_export.json`
- `chart_urls_export.json`

### 步骤2：复制导出文件到新项目

将上述3个JSON文件复制到新项目根目录

### 步骤3：在新项目中创建数据库表

```bash
# 方法1：使用psql
psql $DATABASE_URL < database_schema.sql

# 方法2：使用Python
python -c "import psycopg2; import os; conn = psycopg2.connect(os.getenv('DATABASE_URL')); cursor = conn.cursor(); cursor.execute(open('database_schema.sql').read()); conn.commit()"
```

### 步骤4：在新项目中导入数据

```bash
# 在新项目中运行
python import_data.py
```

---

## 快速验证

导入完成后，验证数据：

```python
import os
import psycopg2

DATABASE_URL = os.getenv('DATABASE_URL')
conn = psycopg2.connect(DATABASE_URL)
cursor = conn.cursor()

# 检查信号数量
cursor.execute("SELECT COUNT(*) FROM signal_events")
print(f"信号事件: {cursor.fetchone()[0]} 条")

# 检查规则数量
cursor.execute("SELECT COUNT(*) FROM filter_rules")
print(f"过滤规则: {cursor.fetchone()[0]} 条")

# 检查Chart URLs
cursor.execute("SELECT COUNT(*) FROM chart_urls")
print(f"Chart URLs: {cursor.fetchone()[0]} 条")

cursor.close()
conn.close()
```

---

## 注意事项

1. **环境变量**：确保新项目已配置 `DATABASE_URL`
2. **冲突处理**：导入使用 `ON CONFLICT DO NOTHING`，重复数据会被忽略
3. **ID序列**：导入后会自动重置序列，新记录从正确的ID开始
4. **时间戳**：所有时间字段会被正确转换
5. **JSONB字段**：conditions、raw_data等会正确处理

---

**数据库脚本已完成！接下来是环境变量配置和部署步骤...**
