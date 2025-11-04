-- Stock Pool Table Structure
CREATE TABLE IF NOT EXISTS stock_pool (
    id SERIAL PRIMARY KEY,
    stock_code VARCHAR(20) NOT NULL UNIQUE,
    company_name VARCHAR(255),
    industry VARCHAR(100),
    exchange VARCHAR(20) DEFAULT 'NASDAQ',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_stock_pool_stock_code ON stock_pool(stock_code);
CREATE INDEX IF NOT EXISTS idx_stock_pool_exchange ON stock_pool(exchange);
CREATE INDEX IF NOT EXISTS idx_stock_pool_is_active ON stock_pool(is_active);

-- Data Import (531 records)
-- Clear existing data (optional)
-- TRUNCATE TABLE stock_pool RESTART IDENTITY CASCADE;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ADBE', 'Adobe Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('GOOG', 'Alphabet Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('INTU', 'Intuit Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('NFLX', 'Netflix, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PLTR', 'Palantir Technologies Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SMCI', 'Super Micro Computer, Inc.', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SNOW', 'Snowflake Inc.', 'AI', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SPOT', 'Spotify', 'AI', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ISRG', 'Intuitive Surgical, Inc.', 'Health technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('APP', 'Applovin Corporation', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('RBLX', 'Roblox Corporation', 'AI、广告与游戏', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TM', 'Toyota Motor Corporation', 'Automotive', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CLSK', 'CleanSpark Inc.', 'Crypto', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('COIN', 'Coinbase Global, Inc.', 'Finance', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CRCL', NULL, 'Crypto', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MSTR', 'Strategy Inc', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CVX', 'Chevron Corporation', 'Energy minerals', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SHEL', 'Shell plc', 'Energy', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TTE', 'TotalEnergies SE', 'Energy', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('VST', 'Vistra Corp.', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('XOM', 'Exxon Mobil Corporation', 'Energy minerals', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('BAC', 'Bank of America Corporation', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('JPM', 'JP Morgan Chase & Co.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MA', 'Mastercard Incorporated', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('V', 'Visa Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('WFC', 'Wells Fargo & Company', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AAPL', 'Apple Inc.', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AMZN', 'Amazon.com, Inc.', 'Retail trade', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('GOOGL', 'Alphabet Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('META', 'Meta Platforms, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('NVDA', 'NVIDIA Corporation', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TSLA', 'Tesla, Inc.', 'Consumer durables', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('LIN', 'Linde plc', 'Process industries', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SCCO', 'Southern Copper Corporation', 'Materials', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CEG', 'Constellation Energy Corporation', 'Utilities', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('OKLO', 'Oklo Inc', 'Nuclear Power', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CRML', 'Critical Metals Corp', 'Rare Earth', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('LAC', 'Lithium Americas Corp.', 'Rare Earth', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MP', 'MP Materials Corp.', 'Rare Earth', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('COST', 'Costco Wholesale Corporation', 'Retail trade', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ADI', 'Analog Devices, Inc.', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AMD', 'Advanced Micro Devices, Inc.', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AVGO', 'Broadcom Inc.', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('GFS', 'GlobalFoundries Inc.', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('INTC', 'Intel Corporation', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MU', 'Micron Technology, Inc.', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('NXPI', 'NXP Semiconductors N.V.', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('QCOM', 'QUALCOMM Incorporated', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TSM', 'TSMC', 'Semiconductor', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TXN', 'Texas Instruments Incorporated', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('UMC', 'United Microelectronics', 'Semiconductor', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AMAT', 'Applied Materials, Inc.', 'Producer manufacturing', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ASML', 'ASML Holding NV Sponsored ADR', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('KLAC', 'KLA Corporation', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('LRCX', 'Lam Research Corporation', 'Producer manufacturing', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TER', 'Teradyne, Inc.', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DASH', 'DoorDash, Inc.', 'Transportation', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ABNB', 'Airbnb, Inc.', 'Consumer services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('BKNG', 'Booking Holdings Inc. Common Stock', 'Consumer services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('EXPE', 'Expedia Group, Inc.', 'Consumer services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MELI', 'MercadoLibre, Inc.', 'Retail trade', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PDD', 'PDD Holdings Inc. Sponsored ADR Class A', 'Retail trade', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SHOP', 'Shopify Inc.', 'Commercial services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CRWD', 'CrowdStrike Holdings, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('FTNT', 'Fortinet, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PANW', 'Palo Alto Networks, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ZS', 'Zscaler, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SNPS', 'Synopsys, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('FDX', 'FedEx Corporation', 'Transportation', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('UPS', 'United Parcel Service, Inc.', 'Transportation', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('HOOD', 'Robinhood Markets, Inc.', 'Finance', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MSFT', 'Microsoft Corporation', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CSCO', 'Cisco Systems, Inc.', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AZN', 'AstraZeneca PLC Sponsored ADR', 'Health technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TMUS', 'T-Mobile US, Inc.', 'Communications', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PEP', 'PepsiCo, Inc.', 'Consumer non-durables', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ARM', 'ARM Holdings PLC Sponsored ADR', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AMGN', 'Amgen Inc.', 'Health technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('GILD', 'Gilead Sciences, Inc.', 'Health technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('HON', 'Honeywell International Inc.', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ADP', 'Automatic Data Processing, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CMCSA', 'Comcast Corporation', 'Consumer services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('VRTX', 'Vertex Pharmaceuticals Incorporated', 'Health technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SBUX', 'Starbucks Corporation', 'Consumer services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CDNS', 'Cadence Design Systems, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ORLY', 'O''Reilly Automotive, Inc.', 'Retail trade', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MDLZ', 'Mondelez International, Inc.', 'Consumer non-durables', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CTAS', 'Cintas Corporation', 'Consumer services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MAR', 'Marriott International', 'Consumer services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TRI', 'Thomson Reuters Corp', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MRVL', 'Marvell Technology, Inc.', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MNST', 'Monster Beverage Corporation', 'Consumer non-durables', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CSX', 'CSX Corporation', 'Transportation', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PYPL', 'PayPal Holdings, Inc.', 'Commercial services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ADSK', 'Autodesk, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('WDAY', 'Workday, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AEP', 'American Electric Power Company, Inc.', 'Utilities', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('REGN', 'Regeneron Pharmaceuticals, Inc.', 'Health technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AXON', 'Axon Enterprise, Inc.', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DDOG', 'Datadog, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PCAR', 'PACCAR Inc.', 'Producer manufacturing', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('WBD', 'Warner Bros. Discovery, Inc. - Series A', 'Consumer services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ROP', 'Roper Technologies, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('IDXX', 'IDEXX Laboratories, Inc.', 'Health technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ROST', 'Ross Stores, Inc.', 'Retail trade', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('EA', 'Electronic Arts Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('FAST', 'Fastenal Company', 'Distribution services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('EXC', 'Exelon Corporation', 'Utilities', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('XEL', 'Xcel Energy Inc.', 'Utilities', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TTWO', 'Take-Two Interactive Software, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('BKR', 'Baker Hughes Company', 'Industrial services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PAYX', 'Paychex, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CPRT', 'Copart, Inc.', 'Retail trade', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TEAM', 'Atlassian Corporation', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('FANG', 'Diamondback Energy, Inc.', 'Energy minerals', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CCEP', 'Coca-Cola Europacific Partners plc', 'Consumer non-durables', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CHTR', 'Charter Communications, Inc.', 'Consumer services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('KDP', 'Keurig Dr Pepper Inc.', 'Consumer non-durables', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('GEHC', 'GE HealthCare Technologies Inc.', 'Health technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MCHP', 'Microchip Technology Incorporated', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CTSH', 'Cognizant Technology Solutions Corporation', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CSGP', 'CoStar Group, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('VRSK', 'Verisk Analytics, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('KHC', 'The Kraft Heinz Company', 'Consumer non-durables', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ODFL', 'Old Dominion Freight Line, Inc.', 'Transportation', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DXCM', 'DexCom, Inc.', 'Health technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TTD', 'The Trade Desk, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('LULU', 'lululemon athletica inc.', 'Consumer non-durables', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('BIIB', 'Biogen Inc.', 'Health technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ON', 'ON Semiconductor Corporation', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CDW', 'CDW Corporation', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('BRK.B', 'Berkshire Hathaway Inc. New', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('WMT', 'Walmart Inc.', 'Retail trade', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ORCL', 'Oracle Corporation', 'Technology services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('LLY', 'Eli Lilly and Company', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('JNJ', 'Johnson & Johnson', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ABBV', 'AbbVie Inc.', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('HD', 'Home Depot, Inc. (The)', 'Retail trade', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PG', 'Procter & Gamble Company (The)', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('UNH', 'UnitedHealth Group Incorporated', 'Health services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('GE', 'GE Aerospace', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('KO', 'Coca-Cola Company (The)', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('IBM', 'International Business Machines Corporation', 'Technology services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MS', 'Morgan Stanley', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AXP', 'American Express Company', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PM', 'Philip Morris International Inc', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CAT', 'Caterpillar, Inc.', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CRM', 'Salesforce, Inc.', 'Technology services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('RTX', 'RTX Corporation', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('GS', 'Goldman Sachs Group, Inc. (The)', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ABT', 'Abbott Laboratories', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MRK', 'Merck & Company, Inc.', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MCD', 'McDonald''s Corporation', 'Consumer services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TMO', 'Thermo Fisher Scientific Inc', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DIS', 'Walt Disney Company (The)', 'Consumer services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('UBER', 'Uber Technologies, Inc.', 'Transportation', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('NOW', 'ServiceNow, Inc.', 'Technology services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ANET', 'Arista Networks, Inc.', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('BX', 'Blackstone Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('BLK', 'BlackRock, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('C', 'Citigroup, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('T', 'AT&T Inc.', 'Communications', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('NEE', 'NextEra Energy, Inc.', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SCHW', 'Charles Schwab Corporation (The)', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('BA', 'Boeing Company (The)', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('VZ', 'Verizon Communications Inc.', 'Communications', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('APH', 'Amphenol Corporation', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('GEV', 'GE Vernova Inc.', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TJX', 'TJX Companies, Inc. (The)', 'Retail trade', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DHR', 'Danaher Corporation', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ACN', 'Accenture plc', 'Technology services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('BSX', 'Boston Scientific Corporation', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SPGI', 'S&P Global Inc.', 'Commercial services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ETN', 'Eaton Corporation, PLC', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SYK', 'Stryker Corporation', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('COF', 'Capital One Financial Corporation', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PFE', 'Pfizer, Inc.', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('LOW', 'Lowe''s Companies, Inc.', 'Retail trade', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('UNP', 'Union Pacific Corporation', 'Transportation', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PGR', 'Progressive Corporation (The)', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DE', 'Deere & Company', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PLD', 'Prologis, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MDT', 'Medtronic plc.', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('WELL', 'Welltower Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CB', 'Chubb Limited', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('LMT', 'Lockheed Martin Corporation', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('COP', 'ConocoPhillips', 'Energy minerals', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MO', 'Altria Group, Inc.', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('KKR', 'KKR & Co. Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DELL', 'Dell Technologies Inc.', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SO', 'Southern Company (The)', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('HCA', 'HCA Healthcare, Inc.', 'Health services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CVS', 'CVS Health Corporation', 'Retail trade', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('NKE', 'Nike, Inc.', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MCK', 'McKesson Corporation', 'Distribution services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DUK', 'Duke Energy Corporation (Holding Company)', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PH', 'Parker-Hannifin Corporation', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CME', 'CME Group Inc.', 'Finance', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TT', 'Trane Technologies plc', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('GD', 'General Dynamics Corporation', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MMC', 'Marsh & McLennan Companies, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('NEM', 'Newmont Corporation', 'Non-energy minerals', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ICE', 'Intercontinental Exchange Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AMT', 'American Tower Corporation', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MMM', '3M Company', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('BMY', 'Bristol-Myers Squibb Company', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MCO', 'Moody''s Corporation', 'Commercial services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('WM', 'Waste Management, Inc.', 'Industrial services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('NOC', 'Northrop Grumman Corporation', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('RCL', 'Royal Caribbean Cruises Ltd.', 'Consumer services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SHW', 'Sherwin-Williams Company (The)', 'Process industries', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('EQIX', 'Equinix, Inc.', 'Finance', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CI', 'The Cigna Group', 'Health services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('HWM', 'Howmet Aerospace Inc.', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ECL', 'Ecolab Inc.', 'Process industries', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TDG', 'Transdigm Group Inc.', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ELV', 'Elevance Health, Inc.', 'Health services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('BK', 'The Bank of New York Mellon Corporation', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('USB', 'U.S. Bancorp', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('GLW', 'Corning Incorporated', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('EMR', 'Emerson Electric Company', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('JCI', 'Johnson Controls International plc', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PNC', 'PNC Financial Services Group, Inc. (The)', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MSI', 'Motorola Solutions, Inc.', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AON', 'Aon plc', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AJG', 'Arthur J. Gallagher & Co.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('APO', 'Apollo Global Management, Inc. (New)', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ITW', 'Illinois Tool Works Inc.', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('WMB', 'Williams Companies, Inc. (The)', 'Industrial services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('RSG', 'Republic Services, Inc.', 'Industrial services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TEL', 'TE Connectivity plc', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('FI', 'Fiserv, Inc.', 'Commercial services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('GM', 'General Motors Company', 'Consumer durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PWR', 'Quanta Services, Inc.', 'Industrial services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ZTS', 'Zoetis Inc.', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('COR', 'Cencora, Inc.', 'Distribution services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AZO', 'AutoZone, Inc.', 'Retail trade', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CL', 'Colgate-Palmolive Company', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('NSC', 'Norfolk Southern Corporation', 'Transportation', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('HLT', 'Hilton Worldwide Holdings Inc.', 'Consumer services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DLR', 'Digital Realty Trust, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SRE', 'DBA Sempra', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TRV', 'The Travelers Companies, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MPC', 'Marathon Petroleum Corporation', 'Energy minerals', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('FCX', 'Freeport-McMoRan, Inc.', 'Non-energy minerals', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SPG', 'Simon Property Group, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('URI', 'United Rentals, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('EOG', 'EOG Resources, Inc.', 'Energy minerals', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CMI', 'Cummins Inc.', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('KMI', 'Kinder Morgan, Inc.', 'Industrial services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AFL', 'AFLAC Incorporated', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TFC', 'Truist Financial Corporation', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('APD', 'Air Products and Chemicals, Inc.', 'Process industries', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CMG', 'Chipotle Mexican Grill, Inc.', 'Consumer services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('F', 'Ford Motor Company', 'Consumer durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('LHX', 'L3Harris Technologies, Inc.', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('O', 'Realty Income Corporation', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PSX', 'Phillips 66', 'Energy minerals', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SLB', 'SLB Limited', 'Industrial services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('BDX', 'Becton, Dickinson and Company', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PSA', 'Public Storage', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MET', 'MetLife, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('VLO', 'Valero Energy Corporation', 'Energy minerals', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('D', 'Dominion Energy, Inc.', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MPWR', 'Monolithic Power Systems, Inc.', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ALL', 'Allstate Corporation (The)', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('NDAQ', 'Nasdaq, Inc.', 'Finance', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('STX', 'Seagate Technology Holdings PLC', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CARR', 'Carrier Global Corporation', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CBRE', 'CBRE Group Inc', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('XYZ', 'Block, Inc.', 'Commercial services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('GRMN', 'Garmin Ltd.', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DHI', 'D.R. Horton, Inc.', 'Consumer durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('GWW', 'W.W. Grainger, Inc.', 'Distribution services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AMP', 'Ameriprise Financial, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('EW', 'Edwards Lifesciences Corporation', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('KR', 'Kroger Company (The)', 'Retail trade', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('EBAY', 'eBay Inc.', 'Retail trade', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('WDC', 'Western Digital Corporation', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AIG', 'American International Group, Inc. New', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CTVA', 'Corteva, Inc.', 'Process industries', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AME', 'AMETEK, Inc.', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('OKE', 'ONEOK, Inc.', 'Industrial services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ETR', 'Entergy Corporation', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CCI', 'Crown Castle Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TGT', 'Target Corporation', 'Retail trade', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('A', 'Agilent Technologies, Inc.', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MSCI', 'MSCI Inc.', 'Technology services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('OXY', 'Occidental Petroleum Corporation', 'Energy minerals', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PEG', 'Public Service Enterprise Group Incorporated', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ROK', 'Rockwell Automation, Inc.', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('FICO', 'Fair Isaac Corporation', 'Commercial services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DAL', 'Delta Air Lines, Inc.', 'Transportation', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('YUM', 'Yum! Brands, Inc.', 'Consumer services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('LVS', 'Las Vegas Sands Corp.', 'Consumer services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('KMB', 'Kimberly-Clark Corporation', 'Consumer non-durables', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('VMC', 'Vulcan Materials Company (Holding Company)', 'Non-energy minerals', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CAH', 'Cardinal Health, Inc.', 'Distribution services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CCL', 'Carnival Corporation', 'Consumer services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('RMD', 'ResMed Inc.', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('IQV', 'IQVIA Holdings, Inc.', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MLM', 'Martin Marietta Materials, Inc.', 'Non-energy minerals', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('WEC', 'WEC Energy Group, Inc.', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TKO', 'TKO Group Holdings, Inc.', 'Consumer services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SYY', 'Sysco Corporation', 'Distribution services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('EL', 'Estee Lauder Companies, Inc. (The)', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('HSY', 'The Hershey Company', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('OTIS', 'Otis Worldwide Corporation', 'Industrial services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('XYL', 'Xylem Inc.', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ED', 'Consolidated Edison, Inc.', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PCG', 'Pacific Gas & Electric Co.', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PRU', 'Prudential Financial, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('LYV', 'Live Nation Entertainment, Inc.', 'Consumer services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('FIS', 'Fidelity National Information Services, Inc.', 'Technology services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('HIG', 'The Hartford Insurance Group, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('HUM', 'Humana Inc.', 'Health services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DD', 'DuPont de Nemours, Inc.', 'Process industries', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('WAB', 'Westinghouse Air Brake Technologies Corporation', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('EQT', 'EQT Corporation', 'Energy minerals', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('EME', 'EMCOR Group, Inc.', 'Industrial services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('VICI', 'VICI Properties Inc', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TRGP', 'Targa Resources, Inc.', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('NRG', 'NRG Energy, Inc.', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('VTR', 'Ventas, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('STT', 'State Street Corporation', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ACGL', 'Arch Capital Group Ltd.', 'Finance', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('RJF', 'Raymond James Financial, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('LEN', 'Lennar Corporation', 'Consumer durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('UAL', 'United Airlines Holdings, Inc.', 'Transportation', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('WTW', 'Willis Towers Watson Public Limited Company', 'Finance', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('EXR', 'Extra Space Storage Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('NUE', 'Nucor Corporation', 'Non-energy minerals', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('IR', 'Ingersoll Rand Inc.', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('IRM', 'Iron Mountain, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('HPE', 'Hewlett Packard Enterprise Company', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('IBKR', 'Interactive Brokers Group, Inc.', 'Finance', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ADM', 'Archer-Daniels-Midland Company', 'Process industries', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TSCO', 'Tractor Supply Company', 'Retail trade', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MTD', 'Mettler-Toledo International, Inc.', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DTE', 'DTE Energy Company', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('KEYS', 'Keysight Technologies Inc.', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('BRO', 'Brown & Brown, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MTB', 'M&T Bank Corporation', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('K', 'Kellanova', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('KVUE', 'Kenvue Inc.', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AWK', 'American Water Works Company, Inc.', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('EFX', 'Equifax, Inc.', 'Commercial services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('WRB', 'W.R. Berkley Corporation', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ATO', 'Atmos Energy Corporation', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('FITB', 'Fifth Third Bancorp', 'Finance', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AEE', 'Ameren Corporation', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ES', 'Eversource Energy (D/B/A)', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PPL', 'PPL Corporation', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ROL', 'Rollins, Inc.', 'Commercial services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('BR', 'Broadridge Financial Solutions, Inc.', 'Technology services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AVB', 'AvalonBay Communities, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SYF', 'Synchrony Financial', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('FE', 'FirstEnergy Corp.', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('REG', 'Regency Centers Corporation', 'Finance', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('VLTO', 'Veralto Corp', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('FSLR', 'First Solar, Inc.', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('HPQ', 'HP Inc.', 'Technology services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CNP', 'CenterPoint Energy, Inc (Holding Co)', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('IP', 'International Paper Company', 'Process industries', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('GIS', 'General Mills, Inc.', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('HBAN', 'Huntington Bancshares Incorporated', 'Finance', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CBOE', 'Cboe Global Markets, Inc.', 'Finance', 'CBOE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('FOX', 'Fox Corporation', 'Consumer services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('FOXA', 'Fox Corporation', 'Consumer services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TDY', 'Teledyne Technologies Incorporated', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('EXE', 'Expand Energy Corporation', 'Energy minerals', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PTC', 'PTC Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CINF', 'Cincinnati Financial Corporation', 'Finance', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('STZ', 'Constellation Brands, Inc.', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('LDOS', 'Leidos Holdings, Inc.', 'Technology services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DOV', 'Dover Corporation', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('EQR', 'Equity Residential', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('NTRS', 'Northern Trust Corporation', 'Finance', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TPR', 'Tapestry, Inc.', 'Retail trade', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('STE', 'STERIS plc (Ireland)', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PHM', 'PulteGroup, Inc.', 'Consumer durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PPG', 'PPG Industries, Inc.', 'Process industries', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('NTAP', 'NetApp, Inc.', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('LH', 'Labcorp Holdings Inc.', 'Health services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ULTA', 'Ulta Beauty, Inc.', 'Retail trade', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('HUBB', 'Hubbell Inc', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('WSM', 'Williams-Sonoma, Inc.', 'Retail trade', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('VRSN', 'VeriSign, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TROW', 'T. Rowe Price Group, Inc.', 'Finance', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('JBL', 'Jabil Inc.', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('HAL', 'Halliburton Company', 'Industrial services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PODD', 'Insulet Corporation', 'Health technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('STLD', 'Steel Dynamics, Inc.', 'Non-energy minerals', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CFG', 'Citizens Financial Group, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DG', 'Dollar General Corporation', 'Retail trade', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SW', 'Smurfit WestRock plc', 'Process industries', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CMS', 'CMS Energy Corporation', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('EIX', 'Edison International', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TYL', 'Tyler Technologies, Inc.', 'Technology services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('RF', 'Regions Financial Corporation', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DRI', 'Darden Restaurants, Inc.', 'Consumer services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('WST', 'West Pharmaceutical Services, Inc.', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('WAT', 'Waters Corporation', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TPL', 'Texas Pacific Land Corporation', 'Miscellaneous', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SBAC', 'SBA Communications Corp. Class A', 'Finance', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('NVR', 'NVR, Inc.', 'Consumer durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('GPN', 'Global Payments Inc.', 'Commercial services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DVN', 'Devon Energy Corporation', 'Energy minerals', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CHD', 'Church & Dwight Company, Inc.', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('L', 'Loews Corporation', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('NI', 'NiSource Inc', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ZBH', 'Zimmer Biomet Holdings, Inc.', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('RL', 'Ralph Lauren Corporation', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DGX', 'Quest Diagnostics Incorporated', 'Health services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DLTR', 'Dollar Tree, Inc.', 'Retail trade', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CPAY', 'Corpay, Inc.', 'Commercial services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('BG', 'Bunge Limited', 'Process industries', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('KEY', 'KeyCorp', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TRMB', 'Trimble Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('J', 'Jacobs Solutions Inc.', 'Technology services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('IT', 'Gartner, Inc.', 'Technology services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AMCR', 'Amcor plc', 'Process industries', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('APTV', 'Aptiv PLC', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PKG', 'Packaging Corporation of America', 'Process industries', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('GPC', 'Genuine Parts Company', 'Distribution services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('GDDY', 'GoDaddy Inc.', 'Technology services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CTRA', 'Coterra Energy Inc.', 'Energy minerals', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PNR', 'Pentair plc.', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('EVRG', 'Evergy, Inc.', 'Utilities', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MKC', 'McCormick & Company, Incorporated', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TSN', 'Tyson Foods, Inc.', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SNA', 'Snap-On Incorporated', 'Consumer durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('INCY', 'Incyte Corporation', 'Health technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PSKY', 'Paramount Skydance Corporation', 'Consumer services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PFG', 'Principal Financial Group Inc', 'Finance', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('LNT', 'Alliant Energy Corporation', 'Utilities', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('INVH', 'Invitation Homes, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DOW', 'Dow Inc.', 'Process industries', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('BBY', 'Best Buy Co., Inc.', 'Retail trade', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('LII', 'Lennox International, Inc.', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('WY', 'Weyerhaeuser Company', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('FFIV', 'F5, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ESS', 'Essex Property Trust, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('IFF', 'International Flavors & Fragrances, Inc.', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('GEN', 'Gen Digital Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('FTV', 'Fortive Corporation', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CNC', 'Centene Corporation', 'Health services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('LUV', 'Southwest Airlines Company', 'Transportation', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('HOLX', 'Hologic, Inc.', 'Health technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('EXPD', 'Expeditors International of Washington, Inc.', 'Transportation', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('JBHT', 'J.B. Hunt Transport Services, Inc.', 'Transportation', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ZBRA', 'Zebra Technologies Corporation', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MAA', 'Mid-America Apartment Communities, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('NWS', 'News Corporation', 'Consumer services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('NWSA', 'News Corporation', 'Consumer services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('LYB', 'LyondellBasell Industries NV', 'Process industries', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('OMC', 'Omnicom Group Inc.', 'Commercial services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('KIM', 'Kimco Realty Corporation', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ERIE', 'Erie Indemnity Company', 'Finance', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CHRW', 'C.H. Robinson Worldwide, Inc.', 'Transportation', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CPT', 'Camden Property Trust', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('EG', 'Everest Group, Ltd.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('COO', 'The Cooper Companies, Inc.', 'Health technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ALLE', 'Allegion plc', 'Consumer durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TXT', 'Textron Inc.', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MAS', 'Masco Corporation', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AVY', 'Avery Dennison Corporation', 'Process industries', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CLX', 'Clorox Company (The)', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DPZ', 'Domino''s Pizza Inc', 'Consumer services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CF', 'CF Industries Holdings, Inc.', 'Process industries', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('BLDR', 'Builders FirstSource, Inc.', 'Retail trade', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('BALL', 'Ball Corporation', 'Process industries', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('UHS', 'Universal Health Services, Inc.', 'Health services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ARE', 'Alexandria Real Estate Equities, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DOC', 'Healthpeak Properties, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('NDSN', 'Nordson Corporation', 'Producer manufacturing', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('BF.B', 'Brown Forman Inc', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('HRL', 'Hormel Foods Corporation', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('WYNN', 'Wynn Resorts, Limited', 'Consumer services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DECK', 'Deckers Outdoor Corporation', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('IEX', 'IDEX Corporation', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ALB', 'Albemarle Corporation', 'Process industries', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SOLV', 'Solventum Corporation', 'Health services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('VTRS', 'Viatris Inc.', 'Health technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('UDR', 'UDR, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('BEN', 'Franklin Resources, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('BAX', 'Baxter International Inc.', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('HII', 'Huntington Ingalls Industries, Inc.', 'Electronic technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('BXP', 'BXP Inc', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PAYC', 'Paycom Software, Inc.', 'Technology services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('RVTY', 'Revvity, Inc.', 'Health technology', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('HST', 'Host Hotels & Resorts, Inc.', 'Finance', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('JKHY', 'Jack Henry & Associates, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('GNRC', 'Generac Holdings Inc.', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('PNW', 'Pinnacle West Capital Corporation', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SWKS', 'Skyworks Solutions, Inc.', 'Electronic technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('POOL', 'Pool Corporation', 'Distribution services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SJM', 'The J.M. Smucker Company', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('SWK', 'Stanley Black & Decker, Inc.', 'Consumer durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('GL', 'Globe Life Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DAY', 'Dayforce, Inc.', 'Technology services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AKAM', 'Akamai Technologies, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('HAS', 'Hasbro, Inc.', 'Consumer durables', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AIZ', 'Assurant, Inc.', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('FDS', 'FactSet Research Systems Inc.', 'Technology services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('NCLH', 'Norwegian Cruise Line Holdings Ltd.', 'Consumer services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MRNA', 'Moderna, Inc.', 'Health technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AES', 'The AES Corporation', 'Utilities', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TECH', 'Bio-Techne Corp', 'Health technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('IVZ', 'Invesco Ltd', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('IPG', 'Interpublic Group of Companies, Inc. (The)', 'Commercial services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('ALGN', 'Align Technology, Inc.', 'Health technology', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CRL', 'Charles River Laboratories International, Inc.', 'Commercial services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('AOS', 'A.O. Smith Corporation', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MOS', 'Mosaic Company (The)', 'Process industries', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('LW', 'Lamb Weston Holdings, Inc.', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('DVA', 'DaVita Inc.', 'Health services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CPB', 'The Campbell''s Company', 'Consumer non-durables', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('TAP', 'Molson Coors Beverage Company', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MGM', 'MGM Resorts International', 'Consumer services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('EPAM', 'EPAM Systems, Inc.', 'Technology services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('FRT', 'Federal Realty Investment Trust', 'Finance', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('CAG', 'ConAgra Brands, Inc.', 'Consumer non-durables', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('APA', 'APA Corporation', 'Energy minerals', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MOH', 'Molina Healthcare Inc', 'Health services', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('LKQ', 'LKQ Corporation', 'Consumer durables', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MTCH', 'Match Group, Inc.', 'Technology services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('HSIC', 'Henry Schein, Inc.', 'Distribution services', 'NASDAQ', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('MHK', 'Mohawk Industries, Inc.', 'Producer manufacturing', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('EMN', 'Eastman Chemical Company', 'Process industries', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO stock_pool (stock_code, company_name, industry, exchange, is_active) VALUES
    ('KMX', 'CarMax Inc', 'Retail trade', 'NYSE', true)
ON CONFLICT (stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    exchange = EXCLUDED.exchange,
    is_active = EXCLUDED.is_active,
    updated_at = CURRENT_TIMESTAMP;

