-- Collection List Stocks Table Structure
CREATE TABLE IF NOT EXISTS collection_list_stocks (
    id SERIAL PRIMARY KEY,
    list_id INTEGER NOT NULL,
    stock_code VARCHAR(20) NOT NULL,
    company_name VARCHAR(255),
    exchange VARCHAR(20) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(list_id, stock_code)
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_collection_list_stocks_list_id ON collection_list_stocks(list_id);
CREATE INDEX IF NOT EXISTS idx_collection_list_stocks_stock_code ON collection_list_stocks(stock_code);

-- Data Import (255 records)
-- Clear existing data (optional)
-- TRUNCATE TABLE collection_list_stocks RESTART IDENTITY CASCADE;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'SMCI', 'Super Micro Computer', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'COIN', 'Coinbase Global Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'CRCL', 'CRCL', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'MSTR', 'MicroStrategy Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'VST', 'Vistra Corp', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'MA', 'Mastercard Incorporated', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'TSLA', 'Tesla, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'AMZN', 'Amazon.com, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'AAPL', 'Apple Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'MSFT', 'Microsoft Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'META', 'Meta Platforms, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'GOOG', 'Alphabet Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'NVDA', 'NVIDIA Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'AMD', 'Advanced Micro Devices, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'MU', 'Micron Technology, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'AMAT', 'Applied Materials, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'AVGO', 'Broadcom Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'ARM', 'ARM Holdings PLC Sponsored ADR', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'TSM', 'TSMC', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'ASML', 'ASML Holding NV Sponsored ADR', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'TXN', 'Texas Instruments Incorporated', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'INTC', 'Intel Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'QCOM', 'QUALCOMM Incorporated', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'SHOP', 'Shopify Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'CCL', 'Carnival Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'DIS', 'Walt Disney Company (The)', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'EXPE', 'Expedia Group, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'NCLH', 'Norwegian Cruise Line Holdings Ltd.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'SBUX', 'Starbucks Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'WBD', 'Warner Bros. Discovery, Inc. - Series A', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'CLSK', 'CleanSpark Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'FAST', 'Fastenal Company', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'BA', 'Boeing Company (The)', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'DELL', 'Dell Technologies Inc.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'FSLR', 'First Solar, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'GFS', 'GlobalFoundries Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'COST', 'Costco Wholesale Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'NEE', 'NextEra Energy, Inc.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'ETR', 'Entergy Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'ORCL', 'Oracle Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'OXY', 'Occidental Petroleum Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'XOM', 'Exxon Mobil Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'BAC', 'Bank of America Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'HOOD', 'Robinhood Markets, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'IBKR', 'Interactive Brokers Group, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'UNH', 'UnitedHealth Group Incorporated', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'ISRG', 'Intuitive Surgical, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'OKLO', 'Oklo Inc', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'PDD', 'PDD Holdings Inc. Sponsored ADR Class A', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'CRM', 'Salesforce, Inc.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'CRWD', 'CrowdStrike Holdings, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'NOW', 'ServiceNow, Inc.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'DAL', 'Delta Air Lines, Inc.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'DASH', 'DoorDash, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'UBER', 'Uber Technologies, Inc.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'SNPS', 'Synopsys, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'PLTR', 'Palantir Technologies Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'INTU', 'Intuit Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'IBM', 'International Business Machines Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'ADBE', 'Adobe Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'WMT', 'Walmart Inc.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'CVS', 'CVS Health Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (1, 'MP', 'MP Materials Corp.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'APA', 'APA Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'COP', 'ConocoPhillips', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'CTRA', 'Coterra Energy Inc.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'CVX', 'Chevron Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'DVN', 'Devon Energy Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'OXY', 'Occidental Petroleum Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'XOM', 'Exxon Mobil Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'PSX', 'Phillips 66', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'EOG', 'EOG Resources, Inc.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'EQT', 'EQT Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'EXE', 'Expand Energy Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'FANG', 'Diamondback Energy, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'MPC', 'Marathon Petroleum Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'VLO', 'Valero Energy Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'OKLO', 'Oklo Inc', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'FCX', 'Freeport-McMoRan, Inc.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'MLM', 'Martin Marietta Materials, Inc.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'NEM', 'Newmont Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'NUE', 'Nucor Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'STLD', 'Steel Dynamics, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'VMC', 'Vulcan Materials Company (Holding Company)', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'SCCO', 'Southern Copper Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'XEL', 'Xcel Energy Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'WEC', 'WEC Energy Group, Inc.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'VST', 'Vistra Corp.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'TRGP', 'Targa Resources, Inc.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'SRE', 'DBA Sempra', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'SO', 'Southern Company (The)', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'PPL', 'PPL Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'PNW', 'Pinnacle West Capital Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'PEG', 'Public Service Enterprise Group Incorporated', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'PCG', 'Pacific Gas & Electric Co.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'NRG', 'NRG Energy, Inc.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'NI', 'NiSource Inc', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'NEE', 'NextEra Energy, Inc.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'LNT', 'Alliant Energy Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'FE', 'FirstEnergy Corp.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'EXC', 'Exelon Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'EVRG', 'Evergy, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'ETR', 'Entergy Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'ES', 'Eversource Energy (D/B/A)', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'EIX', 'Edison International', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'ED', 'Consolidated Edison, Inc.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'DUK', 'Duke Energy Corporation (Holding Company)', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'DTE', 'DTE Energy Company', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'D', 'Dominion Energy, Inc.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'CNP', 'CenterPoint Energy, Inc (Holding Co)', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'CMS', 'CMS Energy Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'CEG', 'Constellation Energy Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'AWK', 'American Water Works Company, Inc.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'AEE', 'Ameren Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'AEP', 'American Electric Power Company, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'AES', 'The AES Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'ATO', 'Atmos Energy Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'TM', 'Toyota Motor Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'GE', 'GE Aerospace', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'MPWR', 'Monolithic Power Systems, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'MSI', 'Motorola Solutions, Inc.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'TEL', 'TE Connectivity plc', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'TDY', 'Teledyne Technologies Incorporated', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'TDG', 'Transdigm Group Inc.', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'SWKS', 'Skyworks Solutions, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'TER', 'Teradyne, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'MRVL', 'Marvell Technology, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'LMT', 'Lockheed Martin Corporation', 'NYSE')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (10, 'KLAC', 'KLA Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'ABNB', 'Airbnb, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'ACGL', 'Arch Capital Group Ltd.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'ADI', 'Analog Devices, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'ADP', 'Automatic Data Processing, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'ADSK', 'Autodesk, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'AKAM', 'Akamai Technologies, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'ALGN', 'Align Technology, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'AMGN', 'Amgen Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'APP', 'Applovin Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'AXON', 'Axon Enterprise, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'AZN', 'AstraZeneca PLC Sponsored ADR', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'BIIB', 'Biogen Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'BKNG', 'Booking Holdings Inc. Common Stock', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'BKR', 'Baker Hughes Company', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'CCEP', 'Coca-Cola Europacific Partners plc', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'CDNS', 'Cadence Design Systems, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'CDW', 'CDW Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'CHRW', 'C.H. Robinson Worldwide, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'CHTR', 'Charter Communications, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'CINF', 'Cincinnati Financial Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'CMCSA', 'Comcast Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'CME', 'CME Group Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'COO', 'The Cooper Companies, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'CPB', 'The Campbell''s Company', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'CPRT', 'Copart, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'CRML', 'Critical Metals Corp', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'CSCO', 'Cisco Systems, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'CSGP', 'CoStar Group, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'CSX', 'CSX Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'CTAS', 'Cintas Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'CTSH', 'Cognizant Technology Solutions Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'DDOG', 'Datadog, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'DLTR', 'Dollar Tree, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'DPZ', 'Domino''s Pizza Inc', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'DXCM', 'DexCom, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'EA', 'Electronic Arts Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'EBAY', 'eBay Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'EQIX', 'Equinix, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'ERIE', 'Erie Indemnity Company', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'FFIV', 'F5, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'FITB', 'Fifth Third Bancorp', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'FOX', 'Fox Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'FOXA', 'Fox Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'FTNT', 'Fortinet, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'GEHC', 'GE HealthCare Technologies Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'GEN', 'Gen Digital Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'GILD', 'Gilead Sciences, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'GOOGL', 'Alphabet Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'HAS', 'Hasbro, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'HBAN', 'Huntington Bancshares Incorporated', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'HOLX', 'Hologic, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'HON', 'Honeywell International Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'HSIC', 'Henry Schein, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'HST', 'Host Hotels & Resorts, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'IDXX', 'IDEXX Laboratories, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'INCY', 'Incyte Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'JBHT', 'J.B. Hunt Transport Services, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'JKHY', 'Jack Henry & Associates, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'KDP', 'Keurig Dr Pepper Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'KHC', 'The Kraft Heinz Company', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'KMB', 'Kimberly-Clark Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'LAC', 'Lithium Americas Corp.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'LIN', 'Linde plc', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'LKQ', 'LKQ Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'LRCX', 'Lam Research Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'LULU', 'lululemon athletica inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'MAR', 'Marriott International', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'MCHP', 'Microchip Technology Incorporated', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'MDLZ', 'Mondelez International, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'MELI', 'MercadoLibre, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'MNST', 'Monster Beverage Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'MRNA', 'Moderna, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'MTCH', 'Match Group, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'NDAQ', 'Nasdaq, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'NDSN', 'Nordson Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'NFLX', 'Netflix, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'NTAP', 'NetApp, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'NTRS', 'Northern Trust Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'NWS', 'News Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'NWSA', 'News Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'NXPI', 'NXP Semiconductors N.V.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'ODFL', 'Old Dominion Freight Line, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'ON', 'ON Semiconductor Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'ORLY', 'O''Reilly Automotive, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'PANW', 'Palo Alto Networks, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'PAYX', 'Paychex, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'PCAR', 'PACCAR Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'PEP', 'PepsiCo, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'PFG', 'Principal Financial Group Inc', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'PODD', 'Insulet Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'POOL', 'Pool Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'PSKY', 'Paramount Skydance Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'PTC', 'PTC Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'PYPL', 'PayPal Holdings, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'RBLX', 'Roblox Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'REG', 'Regency Centers Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'REGN', 'Regeneron Pharmaceuticals, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'ROP', 'Roper Technologies, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'ROST', 'Ross Stores, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'SBAC', 'SBA Communications Corp. Class A', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'SHEL', 'Shell plc', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'SNOW', 'Snowflake Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'SPOT', 'Spotify', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'STX', 'Seagate Technology Holdings PLC', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'TEAM', 'Atlassian Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'TECH', 'Bio-Techne Corp', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'TMUS', 'T-Mobile US, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'TRI', 'Thomson Reuters Corp', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'TRMB', 'Trimble Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'TROW', 'T. Rowe Price Group, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'TSCO', 'Tractor Supply Company', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'TTD', 'The Trade Desk, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'TTE', 'TotalEnergies SE', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'TTWO', 'Take-Two Interactive Software, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'UAL', 'United Airlines Holdings, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'ULTA', 'Ulta Beauty, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'VRSK', 'Verisk Analytics, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'VRSN', 'VeriSign, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'VRTX', 'Vertex Pharmaceuticals Incorporated', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'VTRS', 'Viatris Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'WDAY', 'Workday, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'WDC', 'Western Digital Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'WTW', 'Willis Towers Watson Public Limited Company', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'WYNN', 'Wynn Resorts, Limited', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'ZBRA', 'Zebra Technologies Corporation', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

INSERT INTO collection_list_stocks (list_id, stock_code, company_name, exchange) VALUES
    (11, 'ZS', 'Zscaler, Inc.', 'NASDAQ')
ON CONFLICT (list_id, stock_code) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    exchange = EXCLUDED.exchange;

