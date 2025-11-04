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

CREATE INDEX IF NOT EXISTS idx_signal_events_ticker ON signal_events(ticker);
CREATE INDEX IF NOT EXISTS idx_signal_events_status ON signal_events(status);
CREATE INDEX IF NOT EXISTS idx_signal_events_created_at ON signal_events(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_signal_events_final_decision ON signal_events(final_decision);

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

CREATE INDEX IF NOT EXISTS idx_filter_rules_direction ON filter_rules(direction);
CREATE INDEX IF NOT EXISTS idx_filter_rules_is_active ON filter_rules(is_active);
CREATE INDEX IF NOT EXISTS idx_filter_rules_priority ON filter_rules(priority);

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

CREATE INDEX IF NOT EXISTS idx_chart_urls_is_active ON chart_urls(is_active);
CREATE INDEX IF NOT EXISTS idx_chart_urls_priority ON chart_urls(priority);

INSERT INTO filter_rules (name, description, direction, conditions, priority, result, is_active)
VALUES 
    ('stronglong-trend', '强做多趋势', 'long', '[{"field": "Final_maintrendScore", "operator": ">=", "value": 4}]', 10, 'strongpass', true),
    ('long-aligned', '做多趋势对齐', 'long', '[{"field": "Final_maintrendScore", "operator": ">=", "value": 2}, {"field": "Final_HTFScore", "operator": ">=", "value": 4}]', 20, 'pass', true)
ON CONFLICT (name) DO NOTHING;

INSERT INTO filter_rules (name, description, direction, conditions, priority, result, is_active)
VALUES
    ('strongshort-trend', '强做空趋势', 'short', '[{"field": "Final_maintrendScore", "operator": "<=", "value": -4}]', 10, 'strongpass', true),
    ('short-aligned', '做空趋势对齐', 'short', '[{"field": "Final_maintrendScore", "operator": "<=", "value": -2}, {"field": "Final_HTFScore", "operator": "<=", "value": -4}]', 20, 'pass', true)
ON CONFLICT (name) DO NOTHING;

CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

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
