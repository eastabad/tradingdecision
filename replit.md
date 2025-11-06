# TradingView Webhook Signal Filter System

## Project Overview
Production TradingView webhook signal filtering system with three-stage intelligent filtering, deployed at https://webhook-migration.replit.app

## Architecture (Nov 6, 2025 - Microservice Migration)

### ✅ NEW: Persistent Node.js Microservice Architecture
**Problem Solved**: Cold-start subprocess calls caused 67% reliability → Target: 95%+

**Current Architecture**:
```
FastAPI Server (Port 5000)
  → asyncio.Queue (100 signals)
    → 3 async workers
      → HTTP POST to Microservice (Port 3001) [DEFAULT]
        ↓ (on failure)
      → Subprocess fallback (tradingview_scraper.js)
      
TradingView Microservice (Port 3001)
  → Express Server (persistent)
    → TradingView Session Pool (days-weeks validity)
    → Exponential backoff retry (2s/4s/8s + jitter)
    → Automatic chart session cleanup
```

**Benefits**:
- ✅ **0s cold start** (microservice always warm)
- ✅ **Session reuse** (persistent TradingView login)
- ✅ **Automatic fallback** (HTTP → subprocess on failure)
- ✅ **Resource management** (chart cleanup prevents leaks)
- ✅ **Reliability** (95%+ target vs 67% subprocess)

**Configuration**:
- `USE_MICROSERVICE=true` (default, env var to toggle)
- Microservice: `http://localhost:3001/scrape`
- Health check: `http://localhost:3001/health`
- Frontend monitoring: Real-time 🟢/🔴 status display

**Deployment Requirements**:
- **Reserved VM** (persistent microservice needs always-on instance)
- Both services start via: `bash -c "uvicorn ... & node tradingview_service.js"`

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

### TradingView Session Auto-Reconnect ✅ NEW
**Goal**: Ensure 24/7 reliability with automatic session recovery

**Implementation**:
1. **Session Disconnect Detection** - Monitors client errors for session failures
2. **Exponential Backoff Reconnection** - 1s/2s/4s/.../60s, max 10 retries
3. **Discord Notifications** - Real-time alerts for operations team
   - ⚠️ Session Offline (Red) - Immediate alert with timestamp
   - ✅ Reconnection Success (Green) - Shows retry count & downtime
   - ❌ Reconnection Failed (Dark Red) - After 10 failed attempts
4. **Enhanced Health Endpoint** - `/health` now includes:
   - `isReconnecting`: Current reconnection status
   - `reconnectAttempts`: Current retry attempt number
   - `totalReconnects`: Lifetime reconnection count
   - `lastDisconnectTime`: Last session loss timestamp
   - `lastReconnectTime`: Last successful recovery timestamp

**Critical Design Principles** (Architect reviewed 3 times):
- ✅ **Discord notifications are "best effort"** - Never block reconnection flow
- ✅ **Reconnection is "must be reliable"** - All errors handled gracefully
- ✅ **sendDiscordNotification never throws** - Internal error swallowing
- ✅ **attemptReconnect protected by try/catch** - Retries never terminate

**Test Results**:
- ✅ Health endpoint returns reconnection stats
- ✅ Service survives Discord webhook failures
- ✅ Reconnection loop continues regardless of notification issues
- ✅ Exponential backoff prevents thundering herd

### Microservice Architecture Migration ✅
**Goal**: Improve data collection reliability from 67% to 95%+

**Implementation**:
1. **Created `tradingview_service.js`** - Persistent Express microservice
   - Port 3001, keeps TradingView Session alive
   - Exponential backoff retry (2s/4s/8s intervals)
   - Automatic chart cleanup (prevents resource leaks)
   
2. **Modified `signal_processor.py`** - Dual-mode support
   - Default: HTTP to microservice (`httpx` async client)
   - Fallback: Subprocess on HTTP failure (preserves old behavior)
   - Environment toggle: `USE_MICROSERVICE` env variable
   
3. **Added `/api/microservice/health`** - Monitoring endpoint
   - Returns microservice online status
   - Frontend displays real-time 🟢/🔴 indicator
   
4. **Configured dual workflows**:
   - FastAPI Server (Port 5000, webview)
   - TradingView Service (Port 3001, console)
   
5. **Updated deployment config**:
   - Changed: `cloudrun` → `vm` (Reserved VM required)
   - Run command: Both services start together

**Critical Fixes** (Architect reviewed):
- ✅ Chart session cleanup on all termination paths
- ✅ HTTP failure triggers automatic subprocess fallback
- ✅ Fixed indicator loading API (`matchedIndicator.get()` not `TradingView.getIndicator()`)

**Test Results**:
- ✅ Microservice shows 🟢 在线 on frontend
- ✅ Health check responds 200 OK
- ✅ Session persists across requests
- ✅ Cleanup prevents resource leaks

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
- Runtime: FastAPI (Port 5000) + Node.js Microservice (Port 3001)
- Database: PostgreSQL (Neon)
- **Deployment Type**: Reserved VM (required for persistent microservice)

## User Preferences
- Architecture: Pure async (no threads)
- Logging: Detailed with emoji markers
- Testing: Manual test UI at `/manual-test`
