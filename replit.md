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

## Recent Changes (Nov 12, 2025)

### Study Leak Auto-Recovery System ✅ NEW
**Goal**: Automatic detection and recovery from TradingView "maximum studies" errors

**Implementation** (Architect审查通过 ✅):
1. **Precise Error Detection**
   - Three-keyword matching: "maximum" + "studies" + "chart"
   - Prevents false triggers from other "studies" messages
   - isReconnecting guard prevents duplicate alerts
   
2. **Session-Level Statistics**
   - `sessionStudiesCreated`/`sessionStudiesDeleted` reset on reconnect
   - Accurate leak tracking (current session vs historical)
   - Session duration display for leak rate analysis
   
3. **Automatic Recovery**
   - Instant client restart on detection
   - Discord notification with detailed diagnostics
   - Non-blocking notification (never delays restart)
   
4. **Enhanced Diagnostics**
   - Current Session stats (running time, create/delete/leak)
   - Historical cumulative stats
   - Active charts count

**Architect Improvements**:
- ✅ More precise detection (added "chart" keyword)
- ✅ Race condition protection (isReconnecting check)
- ✅ Accurate statistics (session-level reset)
- ✅ Better diagnostics (session vs historical split)

**Triple Protection System**:
```
Layer 1: CleanupConfirmationManager (750ms delay)
  ↓ (if failed)
Layer 2: activeStudies threshold (>20 triggers reset)
  ↓ (if failed)
Layer 3: maximum studies error monitor (instant recovery)
```

**Key Files**:
- `tradingview_service.js` - Error monitoring & auto-restart
- `STUDY_LEAK_AUTO_RECOVERY.md` - Complete documentation

---

### Dual-Mode Logging System ✅
**Goal**: Provide comprehensive logging for both development and production environments

**Problem**: 
- Replit VM production environment has non-persistent `/tmp/` directory
- File-based logs lost on VM restart
- Need unified logging solution across environments

**Implementation**:
1. **Automatic Environment Detection**
   - Detects production via `REPL_DEPLOYMENT` env variable
   - Switches between file-based and memory-based logging
   
2. **Development Mode** (Current):
   - ✅ Logs saved to `/tmp/logs/` files
   - ✅ Supports multiple log files (FastAPI, TradingView)
   - ✅ Downloadable log files
   
3. **Production Mode** (After deployment):
   - ✅ In-memory log buffer (1000 recent entries)
   - ✅ Captures all stdout/stderr logs
   - ✅ Persistent across requests (within VM lifetime)
   - ✅ Automatic rotation (FIFO buffer)
   
4. **Built-in Log Viewer** (`/logs`):
   - 📊 Real-time log display with auto-refresh (5s)
   - 🔍 Filter by level (ERROR/WARNING/INFO/ALL)
   - 🔎 Keyword search
   - 📈 Statistics dashboard (total/errors/warnings)
   - 🎨 VS Code-style dark theme
   - 📱 Mobile-responsive design

**Access**:
- Development: `http://localhost:5000/logs`
- Production: `https://your-app.replit.app/logs`

**Key Files**:
- `log_collector.py` - Memory log handler for production
- `templates/logs_viewer.html` - Web-based log viewer
- `PRODUCTION_LOGS_GUIDE.md` - Complete documentation
- `LOGS_VIEWER_GUIDE.md` - Usage instructions

**Benefits**:
- ✅ Unified logging interface across environments
- ✅ No dependency on Replit Publishing Logs UI
- ✅ Real-time monitoring with auto-refresh
- ✅ Production-ready without persistent file system
- ✅ 1000-entry buffer sufficient for debugging

---

### Subprocess Cleanup Fix - Isolated Chart Creation (v1.3.4) ✅
**Problem**: Subprocess mode (microservice backup) shared same chart URL pool with microservice, causing:
- Chart URL pool conflicts (Subprocess leaves Studies → Microservice hits "maximum studies per chart")
- Study accumulation when processing multiple stocks
- URL pool contamination between modes

**Solution - Plan A Implementation**:
1. **Dynamic Chart Creation**: `chart_url=None` forces each scrape to create fresh chart
   - No shared URL pool between Subprocess and Microservice
   - Complete isolation prevents cross-mode interference
   
2. **Per-Stock Client Isolation**: Each stock gets independent `TradingViewJSClient` instance
   - Fresh WebSocket connection per symbol
   - Guaranteed cleanup via subprocess exit
   
3. **Automatic Cleanup**: `tradingview_scraper.js` calls `client.end()` on completion
   - WebSocket closed after each scrape
   - Zero Study leakage risk
   
4. **Finally Block Safety**: Explicit cleanup in exception handling
   ```python
   finally:
       if client and hasattr(client, 'close'):
           client.close()
       client = None  # Force new instance next iteration
   ```

**Architect Review**: ✅ PASS - "Subprocess flow no longer consumes microservice URL pool, eliminating accidental cross-mode interference"

**Benefits**:
- ✅ **Zero Study leakage** (dynamic chart creation + auto cleanup)
- ✅ **URL pool isolation** (Subprocess vs Microservice fully separated)
- ✅ **Reliable fallback** (Subprocess mode safe for production use)
- ✅ **Resource efficiency** (each subprocess cleans up completely)

---

## Recent Changes (Nov 11, 2025)

### TradingView Study Leakage Fix - Plan A (v1.3.0) ✅
**Critical Bug**: Production hitting TradingView's "maximum studies per chart" limit (~250 studies) causing service failures

**Root Cause Analysis**:
- `study.remove()` and `chart.delete()` are synchronous void functions
- They emit WebSocket RPCs but don't return Promises
- Local counters update immediately, but TradingView server-side cleanup is asynchronous
- Previous async implementation didn't wait for server confirmation

**Plan A Implementation** (Emergency Fix):
1. **Synchronous cleanup with 750ms delay**
   - Converted cleanup() back to synchronous void function
   - Added 750ms setTimeout for server-side processing
   - Mutex protection via `cleanupCalled` flag
   
2. **Reduced reset threshold: 50 → 20**
   - `activeStudies > 20` triggers immediate reset
   - More aggressive prevention of quota exhaustion
   
3. **"maximum studies" error detection**
   - Auto-detects TradingView quota errors
   - Immediately triggers handleClientDisconnect()
   - Returns 503 with 10s retry-after
   
4. **Enhanced logging**
   - Shows cleanup latency in milliseconds
   - Tracks activeCharts and activeStudies

**Test Results** (5 consecutive scrapes):
- ✅ activeStudies = 0 (perfect balance)
- ✅ studiesCreated = 5, studiesDeleted = 5
- ✅ ~751ms cleanup latency (consistent)
- ✅ No leakage detected

**Architect Review**: PASS - Production ready with recommendation for 20+ run soak test

**Future Improvements** (Plan B/C):
- Plan B: Add WebSocket packet listener for study_delete_session confirmations
- Plan C: Full acknowledgement manager with soak testing (20+ runs)

### TradingView Session Auto-Reconnect ✅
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
