"""
快速导入股票池数据到Webhook项目数据库
使用方法：python quick_import.py
"""
import os
import json
import psycopg2
from psycopg2.extras import execute_values

def get_db_connection():
    """获取数据库连接"""
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        raise Exception("❌ DATABASE_URL 环境变量未设置")
    return psycopg2.connect(database_url)

def create_tables(cursor):
    """创建必要的表结构"""
    print("📋 创建表结构...")
    
    # 创建stock_pool表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS stock_pool (
            id SERIAL PRIMARY KEY,
            stock_code VARCHAR(20) NOT NULL UNIQUE,
            company_name VARCHAR(255),
            industry VARCHAR(100),
            exchange VARCHAR(20) DEFAULT 'NASDAQ',
            is_active BOOLEAN DEFAULT true,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # 创建索引
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_stock_pool_stock_code 
        ON stock_pool(stock_code)
    """)
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_stock_pool_exchange 
        ON stock_pool(exchange)
    """)
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_stock_pool_is_active 
        ON stock_pool(is_active)
    """)
    
    print("✅ stock_pool 表已创建")

def import_stock_pool(cursor):
    """导入stock_pool数据"""
    print("\n📊 导入 stock_pool 数据...")
    
    # 读取JSON数据
    with open('stock_pool_export.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"   共 {len(data)} 条记录")
    
    # 批量插入（使用ON CONFLICT处理重复）
    inserted = 0
    updated = 0
    
    for item in data:
        cursor.execute("""
            INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (stock_code) DO UPDATE SET
                company_name = EXCLUDED.company_name,
                industry = EXCLUDED.industry,
                exchange = EXCLUDED.exchange,
                is_active = EXCLUDED.is_active,
                updated_at = CURRENT_TIMESTAMP
            RETURNING (xmax = 0) AS inserted
        """, (
            item['stock_code'],
            item['company_name'],
            item['industry'],
            item['exchange'],
            item['is_active']
        ))
        
        # 判断是插入还是更新
        result = cursor.fetchone()
        if result and result[0]:
            inserted += 1
        else:
            updated += 1
    
    print(f"✅ stock_pool 导入完成: {inserted} 条新增, {updated} 条更新")
    return inserted, updated

def verify_import(cursor):
    """验证导入结果"""
    print("\n🔍 验证导入结果...")
    
    # 统计总数
    cursor.execute("SELECT COUNT(*) FROM stock_pool")
    total = cursor.fetchone()[0]
    print(f"   总记录数: {total}")
    
    # 按交易所统计
    cursor.execute("""
        SELECT exchange, COUNT(*) 
        FROM stock_pool 
        GROUP BY exchange 
        ORDER BY COUNT(*) DESC
    """)
    print("\n   按交易所分布:")
    for row in cursor.fetchall():
        print(f"     - {row[0]}: {row[1]} 只")
    
    # 按行业统计（前5）
    cursor.execute("""
        SELECT industry, COUNT(*) 
        FROM stock_pool 
        WHERE industry IS NOT NULL
        GROUP BY industry 
        ORDER BY COUNT(*) DESC 
        LIMIT 5
    """)
    print("\n   按行业分布（前5）:")
    for row in cursor.fetchall():
        print(f"     - {row[0]}: {row[1]} 只")
    
    # 活跃股票数量
    cursor.execute("SELECT COUNT(*) FROM stock_pool WHERE is_active = true")
    active = cursor.fetchone()[0]
    print(f"\n   活跃股票: {active} 只")

def main():
    """主函数"""
    print("\n" + "="*60)
    print("🚀 开始导入股票池数据到Webhook项目...")
    print("="*60 + "\n")
    
    try:
        # 连接数据库
        print("🔗 连接数据库...")
        conn = get_db_connection()
        cursor = conn.cursor()
        print("✅ 数据库连接成功\n")
        
        # 创建表
        create_tables(cursor)
        conn.commit()
        
        # 导入数据
        inserted, updated = import_stock_pool(cursor)
        conn.commit()
        
        # 验证导入
        verify_import(cursor)
        
        # 关闭连接
        cursor.close()
        conn.close()
        
        print("\n" + "="*60)
        print("✅ 数据导入成功！")
        print("="*60)
        print(f"\n📊 导入摘要:")
        print(f"   - 新增记录: {inserted}")
        print(f"   - 更新记录: {updated}")
        print(f"   - 总计: {inserted + updated}\n")
        
    except FileNotFoundError:
        print("\n❌ 错误: 找不到 stock_pool_export.json 文件")
        print("   请确保在包含导出数据的目录中运行此脚本\n")
    except Exception as e:
        print(f"\n❌ 导入失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
