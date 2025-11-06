#!/usr/bin/env python3
"""
生产环境stock_pool数据同步脚本

用途：将stock_pool数据同步到生产数据库
使用方法：
  1. 部署到生产环境后
  2. 访问 https://webhook-migration.replit.app/admin/sync-stock-pool
  3. 或直接运行: python sync_production_stock_pool.py
"""

import psycopg2
import os
import sys

# 股票池数据（从开发环境导出）
STOCK_POOL_DATA = [
    ('A', 'NYSE'), ('AAPL', 'NASDAQ'), ('ABBV', 'NYSE'), ('ABNB', 'NASDAQ'),
    ('ABT', 'NYSE'), ('ACGL', 'NASDAQ'), ('ACN', 'NYSE'), ('ADBE', 'NASDAQ'),
    ('ADI', 'NASDAQ'), ('ADM', 'NYSE'), ('ADP', 'NASDAQ'), ('ADSK', 'NASDAQ'),
    ('AEE', 'NYSE'), ('AEP', 'NASDAQ'), ('AES', 'NYSE'), ('AFL', 'NYSE'),
    ('AIG', 'NYSE'), ('AIZ', 'NYSE'), ('AJG', 'NYSE'), ('AKAM', 'NASDAQ'),
    ('ALB', 'NYSE'), ('ALGN', 'NASDAQ'), ('ALL', 'NYSE'), ('ALLE', 'NYSE'),
    ('AMAT', 'NASDAQ'), ('AMCR', 'NYSE'), ('AMD', 'NASDAQ'), ('AME', 'NYSE'),
    ('AMGN', 'NASDAQ'), ('AMP', 'NYSE'), ('AMT', 'NYSE'), ('AMZN', 'NASDAQ'),
    ('ANET', 'NYSE'), ('AON', 'NYSE'), ('AOS', 'NYSE'), ('APA', 'NASDAQ'),
    ('APD', 'NYSE'), ('APH', 'NYSE'), ('APO', 'NYSE'), ('APP', 'NASDAQ'),
    ('APTV', 'NYSE'), ('ARE', 'NYSE'), ('ARM', 'NASDAQ'), ('ASML', 'NASDAQ'),
    ('ATO', 'NYSE'), ('AVB', 'NYSE'), ('AVGO', 'NASDAQ'), ('AVY', 'NYSE'),
    ('AWK', 'NYSE'), ('AXON', 'NASDAQ'), ('AXP', 'NYSE'), ('AZN', 'NASDAQ'),
    ('AZO', 'NYSE'), ('BA', 'NYSE'), ('BAC', 'NYSE'), ('BALL', 'NYSE'),
    ('BAX', 'NYSE'), ('BBY', 'NYSE'), ('BDX', 'NYSE'), ('BEN', 'NYSE'),
    ('BF.B', 'NYSE'), ('BG', 'NYSE'), ('BIIB', 'NASDAQ'), ('BK', 'NYSE'),
    ('BKNG', 'NASDAQ'), ('BKR', 'NASDAQ'), ('BLDR', 'NYSE'), ('BLK', 'NYSE'),
    ('BMY', 'NYSE'), ('BR', 'NYSE'), ('BRK.B', 'NYSE'), ('BRO', 'NYSE'),
    ('BSX', 'NYSE'), ('BX', 'NYSE'), ('BXP', 'NYSE'), ('C', 'NYSE'),
    ('CAG', 'NYSE'), ('CAH', 'NYSE'), ('CARR', 'NYSE'), ('CAT', 'NYSE'),
    ('CB', 'NYSE'), ('CBOE', 'CBOE'), ('CBRE', 'NYSE'), ('CCEP', 'NASDAQ'),
    ('CCI', 'NYSE'), ('CCL', 'NYSE'), ('CDNS', 'NASDAQ'), ('CDW', 'NASDAQ'),
    ('CEG', 'NASDAQ'), ('CF', 'NYSE'), ('CFG', 'NYSE'), ('CHD', 'NYSE'),
    ('CHRW', 'NASDAQ'), ('CHTR', 'NASDAQ'), ('CI', 'NYSE'), ('CINF', 'NASDAQ'),
    ('CL', 'NYSE'), ('CLSK', 'NASDAQ'), ('CLX', 'NYSE'), ('CMCSA', 'NASDAQ'),
    ('CME', 'NASDAQ'), ('CMG', 'NYSE'), ('CMI', 'NYSE'), ('CMS', 'NYSE'),
    ('CNC', 'NYSE'), ('CNP', 'NYSE'), ('COF', 'NYSE'), ('COIN', 'NASDAQ'),
    ('COO', 'NASDAQ'), ('COP', 'NYSE'), ('COR', 'NYSE'), ('COST', 'NASDAQ'),
    ('CPAY', 'NYSE'), ('CPB', 'NASDAQ'), ('CPRT', 'NASDAQ'), ('CPT', 'NYSE'),
    ('CRCL', 'NYSE'), ('CRL', 'NYSE'), ('CRM', 'NYSE'), ('CRML', 'NASDAQ'),
    ('CRWD', 'NASDAQ'), ('CSCO', 'NASDAQ'), ('CSGP', 'NASDAQ'), ('CSX', 'NASDAQ'),
    ('CTAS', 'NASDAQ'), ('CTRA', 'NYSE'), ('CTSH', 'NASDAQ'), ('CTVA', 'NYSE'),
    ('CVS', 'NYSE'), ('CVX', 'NYSE'), ('D', 'NYSE'), ('DAL', 'NYSE'),
    ('DASH', 'NASDAQ'), ('DAY', 'NYSE'), ('DD', 'NYSE'), ('DDOG', 'NASDAQ'),
    ('DE', 'NYSE'), ('DECK', 'NYSE'), ('DELL', 'NYSE'), ('DG', 'NYSE'),
    ('DGX', 'NYSE'), ('DHI', 'NYSE'), ('DHR', 'NYSE'), ('DIS', 'NYSE'),
    ('DLR', 'NYSE'), ('DLTR', 'NASDAQ'), ('DOC', 'NYSE'), ('DOV', 'NYSE'),
    ('DOW', 'NYSE'), ('DPZ', 'NASDAQ'), ('DRI', 'NYSE'), ('DTE', 'NYSE'),
    ('DUK', 'NYSE'), ('DVA', 'NYSE'), ('DVN', 'NYSE'), ('DXCM', 'NASDAQ'),
    ('EA', 'NASDAQ'), ('EBAY', 'NASDAQ'), ('ECL', 'NYSE'), ('ED', 'NYSE'),
    ('EFX', 'NYSE'), ('EG', 'NYSE'), ('EIX', 'NYSE'), ('EL', 'NYSE'),
    ('ELV', 'NYSE'), ('EME', 'NYSE'), ('EMN', 'NYSE'), ('EMR', 'NYSE'),
    ('EOG', 'NYSE'), ('EPAM', 'NYSE'), ('EQIX', 'NASDAQ'), ('EQR', 'NYSE'),
    ('EQT', 'NYSE'), ('ERIE', 'NASDAQ'), ('ES', 'NYSE'), ('ESS', 'NYSE'),
    ('ETN', 'NYSE'), ('ETR', 'NYSE'), ('EVRG', 'NASDAQ'), ('EW', 'NYSE'),
    ('EXC', 'NASDAQ'), ('EXE', 'NASDAQ'), ('EXPD', 'NYSE'), ('EXPE', 'NASDAQ'),
    ('EXR', 'NYSE'), ('F', 'NYSE'), ('FANG', 'NASDAQ'), ('FAST', 'NASDAQ'),
    ('FCX', 'NYSE'), ('FDS', 'NYSE'), ('FDX', 'NYSE'), ('FE', 'NYSE'),
    ('FFIV', 'NASDAQ'), ('FI', 'NYSE'), ('FICO', 'NYSE'), ('FIS', 'NYSE'),
    ('FITB', 'NASDAQ'), ('FOX', 'NASDAQ'), ('FOXA', 'NASDAQ'), ('FRT', 'NYSE'),
    ('FSLR', 'NASDAQ'), ('FTNT', 'NASDAQ'), ('FTV', 'NYSE'), ('GD', 'NYSE'),
    ('GDDY', 'NYSE'), ('GE', 'NYSE'), ('GEHC', 'NASDAQ'), ('GEN', 'NASDAQ'),
    ('GEV', 'NYSE'), ('GFS', 'NASDAQ'), ('GILD', 'NASDAQ'), ('GIS', 'NYSE'),
    ('GL', 'NYSE'), ('GLW', 'NYSE'), ('GM', 'NYSE'), ('GNRC', 'NYSE'),
    ('GOOG', 'NASDAQ'), ('GOOGL', 'NASDAQ'), ('GPC', 'NYSE'), ('GPN', 'NYSE'),
    ('GRMN', 'NYSE'), ('GS', 'NYSE'), ('GWW', 'NYSE'), ('HAL', 'NYSE'),
    ('HAS', 'NASDAQ'), ('HBAN', 'NASDAQ'), ('HCA', 'NYSE'), ('HD', 'NYSE'),
    ('HIG', 'NYSE'), ('HII', 'NYSE'), ('HLT', 'NYSE'), ('HOLX', 'NASDAQ'),
    ('HON', 'NASDAQ'), ('HOOD', 'NASDAQ'), ('HPE', 'NYSE'), ('HPQ', 'NYSE'),
    ('HRL', 'NYSE'), ('HSIC', 'NASDAQ'), ('HST', 'NASDAQ'), ('HSY', 'NYSE'),
    ('HUBB', 'NYSE'), ('HUM', 'NYSE'), ('HWM', 'NYSE'), ('IBKR', 'NASDAQ'),
    ('IBM', 'NYSE'), ('ICE', 'NYSE'), ('IDXX', 'NASDAQ'), ('IEX', 'NYSE'),
    ('IFF', 'NYSE'), ('INCY', 'NASDAQ'), ('INTC', 'NASDAQ'), ('INTU', 'NASDAQ'),
    ('INVH', 'NYSE'), ('IP', 'NYSE'), ('IPG', 'NYSE'), ('IQV', 'NYSE'),
    ('IR', 'NYSE'), ('IRM', 'NYSE'), ('ISRG', 'NASDAQ'), ('IT', 'NYSE'),
    ('ITW', 'NYSE'), ('IVZ', 'NYSE'), ('J', 'NYSE'), ('JBHT', 'NASDAQ'),
    ('JBL', 'NYSE'), ('JCI', 'NYSE'), ('JKHY', 'NASDAQ'), ('JNJ', 'NYSE'),
    ('JPM', 'NYSE'), ('K', 'NYSE'), ('KDP', 'NASDAQ'), ('KEY', 'NYSE'),
    ('KEYS', 'NYSE'), ('KHC', 'NASDAQ'), ('KIM', 'NYSE'), ('KKR', 'NYSE'),
    ('KLAC', 'NASDAQ'), ('KMB', 'NASDAQ'), ('KMI', 'NYSE'), ('KMX', 'NYSE'),
    ('KO', 'NYSE'), ('KR', 'NYSE'), ('KVUE', 'NYSE'), ('L', 'NYSE'),
    ('LAC', 'NASDAQ'), ('LDOS', 'NYSE'), ('LEN', 'NYSE'), ('LH', 'NYSE'),
    ('LHX', 'NYSE'), ('LII', 'NYSE'), ('LIN', 'NASDAQ'), ('LKQ', 'NASDAQ'),
    ('LLY', 'NYSE'), ('LMT', 'NYSE'), ('LNT', 'NASDAQ'), ('LOW', 'NYSE'),
    ('LRCX', 'NASDAQ'), ('LULU', 'NASDAQ'), ('LUV', 'NYSE'), ('LVS', 'NYSE'),
    ('LW', 'NYSE'), ('LYB', 'NYSE'), ('LYV', 'NYSE'), ('MA', 'NYSE'),
    ('MAA', 'NYSE'), ('MAR', 'NASDAQ'), ('MAS', 'NYSE'), ('MCD', 'NYSE'),
    ('MCHP', 'NASDAQ'), ('MCK', 'NYSE'), ('MCO', 'NYSE'), ('MDLZ', 'NASDAQ'),
    ('MDT', 'NYSE'), ('MELI', 'NASDAQ'), ('MET', 'NYSE'), ('META', 'NASDAQ'),
    ('MGM', 'NYSE'), ('MHK', 'NYSE'), ('MKC', 'NYSE'), ('MLM', 'NYSE'),
    ('MMC', 'NYSE'), ('MMM', 'NYSE'), ('MNST', 'NASDAQ'), ('MO', 'NYSE'),
    ('MOH', 'NYSE'), ('MOS', 'NYSE'), ('MP', 'NYSE'), ('MPC', 'NYSE'),
    ('MPWR', 'NASDAQ'), ('MRK', 'NYSE'), ('MRNA', 'NASDAQ'), ('MRVL', 'NASDAQ'),
    ('MS', 'NYSE'), ('MSCI', 'NYSE'), ('MSFT', 'NASDAQ'), ('MSI', 'NYSE'),
    ('MSTR', 'NASDAQ'), ('MTB', 'NYSE'), ('MTCH', 'NASDAQ'), ('MTD', 'NYSE'),
    ('MU', 'NASDAQ'), ('NCLH', 'NYSE'), ('NDAQ', 'NASDAQ'), ('NDSN', 'NASDAQ'),
    ('NEE', 'NYSE'), ('NEM', 'NYSE'), ('NFLX', 'NASDAQ'), ('NI', 'NYSE'),
    ('NKE', 'NYSE'), ('NOC', 'NYSE'), ('NOW', 'NYSE'), ('NRG', 'NYSE'),
    ('NSC', 'NYSE'), ('NTAP', 'NASDAQ'), ('NTRS', 'NASDAQ'), ('NUE', 'NYSE'),
    ('NVDA', 'NASDAQ'), ('NVR', 'NYSE'), ('NWS', 'NASDAQ'), ('NWSA', 'NASDAQ'),
    ('NXPI', 'NASDAQ'), ('O', 'NYSE'), ('ODFL', 'NASDAQ'), ('OKE', 'NYSE'),
    ('OKLO', 'NYSE'), ('OMC', 'NYSE'), ('ON', 'NASDAQ'), ('ORCL', 'NYSE'),
    ('ORLY', 'NASDAQ'), ('OTIS', 'NYSE'), ('OXY', 'NYSE'), ('PANW', 'NASDAQ'),
    ('PAYC', 'NYSE'), ('PAYX', 'NASDAQ'), ('PCAR', 'NASDAQ'), ('PCG', 'NYSE'),
    ('PDD', 'NASDAQ'), ('PEG', 'NYSE'), ('PEP', 'NASDAQ'), ('PFE', 'NYSE'),
    ('PFG', 'NASDAQ'), ('PG', 'NYSE'), ('PGR', 'NYSE'), ('PH', 'NYSE'),
    ('PHM', 'NYSE'), ('PKG', 'NYSE'), ('PLD', 'NYSE'), ('PLTR', 'NASDAQ'),
    ('PM', 'NYSE'), ('PNC', 'NYSE'), ('PNR', 'NYSE'), ('PNW', 'NYSE'),
    ('PODD', 'NASDAQ'), ('POOL', 'NASDAQ'), ('PPG', 'NYSE'), ('PPL', 'NYSE'),
    ('PRU', 'NYSE'), ('PSA', 'NYSE'), ('PSKY', 'NASDAQ'), ('PSX', 'NYSE'),
    ('PTC', 'NASDAQ'), ('PWR', 'NYSE'), ('PYPL', 'NASDAQ'), ('QCOM', 'NASDAQ'),
    ('RBLX', 'NASDAQ'), ('RCL', 'NYSE'), ('REG', 'NASDAQ'), ('REGN', 'NASDAQ'),
    ('RF', 'NYSE'), ('RJF', 'NYSE'), ('RL', 'NYSE'), ('RMD', 'NYSE'),
    ('ROK', 'NYSE'), ('ROL', 'NYSE'), ('ROP', 'NASDAQ'), ('ROST', 'NASDAQ'),
    ('RSG', 'NYSE'), ('RTX', 'NYSE'), ('RVTY', 'NYSE'), ('SBAC', 'NASDAQ'),
    ('SBUX', 'NASDAQ'), ('SCCO', 'NASDAQ'), ('SCHW', 'NYSE'), ('SHEL', 'NASDAQ'),
    ('SHOP', 'NASDAQ'), ('SHW', 'NYSE'), ('SJM', 'NYSE'), ('SLB', 'NYSE'),
    ('SMCI', 'NASDAQ'), ('SNA', 'NYSE'), ('SNOW', 'NASDAQ'), ('SNPS', 'NASDAQ'),
    ('SO', 'NYSE'), ('SOLV', 'NYSE'), ('SPG', 'NYSE'), ('SPGI', 'NYSE'),
    ('SPOT', 'NASDAQ'), ('SRE', 'NYSE'), ('STE', 'NYSE'), ('STLD', 'NASDAQ'),
    ('STT', 'NYSE'), ('STX', 'NASDAQ'), ('STZ', 'NYSE'), ('SW', 'NYSE'),
    ('SWK', 'NYSE'), ('SWKS', 'NASDAQ'), ('SYF', 'NYSE'), ('SYK', 'NYSE'),
    ('SYY', 'NYSE'), ('T', 'NYSE'), ('TAP', 'NYSE'), ('TDG', 'NYSE'),
    ('TDY', 'NYSE'), ('TEAM', 'NASDAQ'), ('TECH', 'NASDAQ'), ('TEL', 'NYSE'),
    ('TER', 'NASDAQ'), ('TFC', 'NYSE'), ('TGT', 'NYSE'), ('TJX', 'NYSE'),
    ('TKO', 'NYSE'), ('TM', 'NASDAQ'), ('TMO', 'NYSE'), ('TMUS', 'NASDAQ'),
    ('TPL', 'NYSE'), ('TPR', 'NYSE'), ('TRGP', 'NYSE'), ('TRI', 'NASDAQ'),
    ('TRMB', 'NASDAQ'), ('TROW', 'NASDAQ'), ('TRV', 'NYSE'), ('TSCO', 'NASDAQ'),
    ('TSLA', 'NASDAQ'), ('TSM', 'NYSE'), ('TSN', 'NYSE'), ('TT', 'NYSE'),
    ('TTD', 'NASDAQ'), ('TTE', 'NASDAQ'), ('TTWO', 'NASDAQ'), ('TXN', 'NASDAQ'),
    ('TXT', 'NYSE'), ('TYL', 'NYSE'), ('UAL', 'NASDAQ'), ('UBER', 'NYSE'),
    ('UDR', 'NYSE'), ('UHS', 'NYSE'), ('ULTA', 'NASDAQ'), ('UMC', 'NYSE'),
    ('UNH', 'NYSE'), ('UNP', 'NYSE'), ('UPS', 'NYSE'), ('URI', 'NYSE'),
    ('USB', 'NYSE'), ('V', 'NYSE'), ('VICI', 'NYSE'), ('VLO', 'NYSE'),
    ('VLTO', 'NYSE'), ('VMC', 'NYSE'), ('VRSK', 'NASDAQ'), ('VRSN', 'NASDAQ'),
    ('VRTX', 'NASDAQ'), ('VST', 'NYSE'), ('VTR', 'NYSE'), ('VTRS', 'NASDAQ'),
    ('VZ', 'NYSE'), ('WAB', 'NYSE'), ('WAT', 'NYSE'), ('WBD', 'NASDAQ'),
    ('WDAY', 'NASDAQ'), ('WDC', 'NASDAQ'), ('WEC', 'NYSE'), ('WELL', 'NYSE'),
    ('WFC', 'NYSE'), ('WM', 'NYSE'), ('WMB', 'NYSE'), ('WMT', 'NYSE'),
    ('WRB', 'NYSE'), ('WSM', 'NYSE'), ('WST', 'NYSE'), ('WTW', 'NASDAQ'),
    ('WY', 'NYSE'), ('WYNN', 'NASDAQ'), ('XEL', 'NASDAQ'), ('XOM', 'NYSE'),
    ('XYL', 'NYSE'), ('XYZ', 'NYSE'), ('YUM', 'NYSE'), ('ZBH', 'NYSE'),
    ('ZBRA', 'NASDAQ'), ('ZS', 'NASDAQ'), ('ZTS', 'NYSE'),
]


def sync_stock_pool():
    """同步股票池数据到数据库"""
    try:
        # 连接数据库
        database_url = os.environ.get('DATABASE_URL')
        if not database_url:
            print("❌ 错误: DATABASE_URL环境变量未设置")
            return False
        
        conn = psycopg2.connect(database_url)
        cursor = conn.cursor()
        
        # 确保表存在
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stock_pool (
                stock_code VARCHAR(20) PRIMARY KEY,
                exchange VARCHAR(20) NOT NULL,
                is_active BOOLEAN DEFAULT true
            )
        """)
        
        # 检查当前数据量
        cursor.execute("SELECT COUNT(*) FROM stock_pool")
        current_count = cursor.fetchone()[0]
        print(f"📊 当前stock_pool数据量: {current_count}")
        
        # 插入或更新数据
        print(f"🔄 开始同步 {len(STOCK_POOL_DATA)} 个股票代码...")
        
        inserted = 0
        updated = 0
        
        for stock_code, exchange in STOCK_POOL_DATA:
            cursor.execute("""
                INSERT INTO stock_pool (stock_code, exchange, is_active) 
                VALUES (%s, %s, true)
                ON CONFLICT (stock_code) 
                DO UPDATE SET exchange = EXCLUDED.exchange, is_active = EXCLUDED.is_active
                RETURNING (xmax = 0) AS inserted
            """, (stock_code, exchange))
            
            is_inserted = cursor.fetchone()[0]
            if is_inserted:
                inserted += 1
            else:
                updated += 1
        
        conn.commit()
        
        # 验证结果
        cursor.execute("SELECT COUNT(*) FROM stock_pool WHERE is_active = true")
        final_count = cursor.fetchone()[0]
        
        print(f"✅ 同步完成!")
        print(f"   新增: {inserted} 个")
        print(f"   更新: {updated} 个")
        print(f"   总计: {final_count} 个活跃股票")
        
        # 验证关键股票
        test_stocks = ['TSM', 'BA', 'MU', 'AAPL']
        print(f"\n🧪 验证关键股票:")
        for ticker in test_stocks:
            cursor.execute(
                "SELECT exchange FROM stock_pool WHERE stock_code = %s",
                (ticker,)
            )
            result = cursor.fetchone()
            if result:
                print(f"   ✅ {ticker} → {result[0]}")
            else:
                print(f"   ❌ {ticker} → 未找到")
        
        cursor.close()
        conn.close()
        
        return True
        
    except Exception as e:
        print(f"❌ 同步失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("生产环境stock_pool数据同步")
    print("=" * 60)
    print()
    
    success = sync_stock_pool()
    
    sys.exit(0 if success else 1)
