# TradingView Webhook Signal Filter System

## Project Overview
Production TradingView webhook signal filtering system with three-stage intelligent filtering, deployed at https://webhook-migration.replit.app

## Architecture (Nov 6, 2025 - Pure Async Refactor)

### ✅ NEW: Pure Async Architecture (Replaces ThreadPoolExecutor)
**Problem Solved**: Previous ThreadPoolExecutor + subprocess + new event loop architecture caused webhook processing failures

**Current Architecture**:
```
FastAPI async endpoint 
  → asyncio.Queue (capacity: 100 signals)
    → 3 background workers (asyncio.create_task)
      → SignalProcessor.process_signal() 
        → subprocess.run(['node', ...])  # In main event loop
```

**Benefits**:
- ✅ No thread pool complexity
- ✅ No new event loops in threads
- ✅ Direct subprocess.run in main event loop (same as manual test)
- ✅ Better resource management (3 workers vs 5 threads)
- ✅ Queue-based buffering (100 signals)
- ✅ Simpler debugging (unified event loop)

**Configuration**:
- `MAX_CONCURRENT_WORKERS=3` (env var)
- `signal_queue.maxsize=100`
- Workers started on FastAPI startup

### Core Features
1. **Webhook Reception**: FastAPI `/webhook/signal` endpoint
2. **Three-Layer Filtering**:
   - Layer 1: Pre-filter (close signals)
   - Layer 2: ABC self-rating (current timeframe)
   - Layer 3: HTF direction validation (26 symmetric rules)
3. **Chart URL Management**: 5 URLs with round-robin + retry (max 5 attempts)
4. **Discord Notifications**: All signals notified
5. **Forward to Target API**: Only approved signals
6. **Web Dashboard**: Rule management, signal history, manual testing

## Recent Changes (Nov 6, 2025)

### Major Refactor: ThreadPoolExecutor → Pure Async + Async Subprocess
**Phase 1 - Queue Architecture** ✅
- Removed: `concurrent.futures.ThreadPoolExecutor`
- Removed: `process_signal_sync()` with `asyncio.new_event_loop()`
- Added: `asyncio.Queue` for signal buffering (capacity: 100)
- Added: `signal_worker()` async function (3 workers)
- Modified: `receive_signal()` uses `await signal_queue.put()`

**Phase 2 - Async Subprocess** ✅
- Replaced: `subprocess.run()` → `asyncio.create_subprocess_exec()`
- Benefit: No longer blocks event loop (~40s → concurrent execution)
- Performance: True parallel data collection (20s vs 40-45s)
- Files modified: `signal_processor.py`, `main.py`

**Test Results** (signal_id=15, TSLA):
- ✅ Concurrent data collection: 20.49 seconds
- ✅ Full three-layer filtering completed
- ✅ Discord notification sent
- ✅ Multiple tasks ran simultaneously (warmup + worker + HTTP requests)

### Chart URL Retry Enhancement (Nov 5, 2025)
- Increased `max_url_attempts` from 3 to 5
- Enhanced diagnostic logging (Chart ID, JSON, indicator count)

### HTF Rules Documentation (Nov 4, 2025)
- Created `MANUAL_TEST_GUIDE.md` with 4 real-world examples
- Confirmed perfect symmetry: 14 STRONGPASS + 12 PASS = 26 rules

## Performance
- Data collection: ~40-45 seconds (concurrent mode)
- Warmup interval: 13 min (trading hours), 60 min (non-trading)
- Workers: 3 concurrent signal processors

## Database Schema
- `signal_events`: All incoming signals
- `stock_pool`: Exchange mapping (3900+ stocks)
- `htf_filter_rules`: 26 direction validation rules

## Deployment
- Platform: Replit
- URL: https://webhook-migration.replit.app
- Runtime: FastAPI + Node.js (for TradingView scraper)
- Database: PostgreSQL (Neon)

## User Preferences
- Architecture: Pure async (no threads)
- Logging: Detailed with emoji markers
- Testing: Manual test UI at `/manual-test`
