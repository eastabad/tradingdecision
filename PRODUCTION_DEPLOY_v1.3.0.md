# TradingView Service v1.3.0 - Production Deployment Guide

## 🎯 What's New in v1.3.0

### Critical Fix: Study Leakage Prevention (Plan A)
- **Issue**: Production hitting TradingView's ~250 study limit
- **Solution**: Synchronous cleanup + 750ms delay + aggressive reset threshold

### Key Changes
1. ✅ **Synchronous cleanup** - 750ms delay for server-side processing
2. ✅ **Reduced threshold** - activeStudies>20 triggers auto-reset (was 50)
3. ✅ **Error detection** - "maximum studies" auto-triggers reconnect
4. ✅ **Enhanced logging** - Cleanup latency tracking

## 📊 Test Results

### Smoke Test (5 runs)
```
✅ activeStudies: 0
✅ studiesCreated: 5
✅ studiesDeleted: 5
✅ cleanup latency: ~751ms (consistent)
```

### Architect Review
- **Status**: PASS - Production ready
- **Recommendation**: Run 20+ consecutive scrape soak test in staging

## 🚀 Pre-Deployment Checklist

### 1. Environment Variables
Verify all secrets are set:
```bash
# TradingView authentication
✅ TRADINGVIEW_SESSION_ID
✅ TRADINGVIEW_SESSIONID_SIGN
✅ TRADINGVIEW_COOKIES

# Discord webhooks
✅ DISCORD_WEBHOOK_URL
✅ DISCORD_SCREENER_LONG_WEBHOOK
✅ DISCORD_SCREENER_SHORT_WEBHOOK

# Database
✅ DATABASE_URL (auto-configured)
```

### 2. Service Health Check
```bash
# Check microservice
curl http://localhost:3001/
# Expected: {"version": "1.3.0", "status": "running", ...}

# Check health
curl http://localhost:3001/health
# Expected: {"status": "healthy", "activeStudies": 0, ...}
```

### 3. Soak Test (Recommended)
Run 20 consecutive scrapes to validate stability:
```bash
for i in {1..20}; do
  echo "Scrape $i/20..."
  curl -X POST http://localhost:3001/scrape \
    -H "Content-Type: application/json" \
    -d '{"symbol":"NASDAQ:AAPL","timeframe":"15"}'
  sleep 2
done

# Verify final stats
curl http://localhost:3001/health | jq '.stats'
# Expected: activeStudies = 0, studiesCreated = studiesDeleted
```

### 4. Monitoring Setup
Key metrics to watch:
- `stats.activeStudies` (should always be 0-1)
- `stats.studiesCreated - stats.studiesDeleted` (should be ≤20)
- Cleanup latency (should be ~750ms)
- Reset frequency (should be 0 if no leakage)

## 🛡️ Safety Features

### Auto-Reset Triggers
1. **Threshold exceeded**: `activeStudies > 20`
2. **TradingView error**: "maximum number of studies" detected
3. **Session failure**: Connection loss auto-reconnects

### Fallback Behavior
- 503 response with `retryAfter` on errors
- Automatic Discord notifications
- Complete reconnection on critical failures

## 📈 Expected Performance

### Normal Operation
```
Scrape time: 15-20s
Cleanup latency: 750-752ms
Success rate: 95%+ (target)
activeStudies: 0-1 (transient peak during scrape)
```

### Error Scenarios
```
Study limit hit → 503 + 10s retry + auto-reset
Session expired → Auto-reconnect (exponential backoff)
Network timeout → 503 + 5s retry
```

## 🔍 Post-Deployment Validation

### Immediate (First 1 hour)
1. Check `/health` endpoint every 5 minutes
2. Verify `activeStudies` stays at 0
3. Monitor logs for `[CLEANUP]` messages
4. Confirm cleanup latency ~751ms

### Short-term (First 24 hours)
1. Track total reset count (should be 0)
2. Monitor Discord for reconnection alerts
3. Check `studiesCreated == studiesDeleted`
4. Verify no "maximum studies" errors

### Long-term (First week)
1. Analyze reset patterns
2. Adjust threshold if needed (currently 20)
3. Consider Plan B if packet loss detected
4. Monitor for latency spikes >1000ms

## 🚨 Rollback Plan

If issues occur:
1. Check `/health` for diagnostic info
2. Trigger manual reset: `POST /reset`
3. If persistent, rollback to v1.2.0
4. Investigate logs in `/tmp/logs/TradingView_Service_*.log`

## 📞 Support

### Key Endpoints
- Service info: `GET /`
- Health check: `GET /health`
- Diagnose: `GET /diagnose`
- Manual reset: `POST /reset`

### Log Locations
- Service: `/tmp/logs/TradingView_Service_*.log`
- FastAPI: `/tmp/logs/FastAPI_Server_*.log`

### Discord Alerts
Monitor these webhooks for auto-alerts:
- Session disconnect warnings
- Reconnection success/failure
- Manual intervention required

## 🔮 Future Roadmap

### Plan B (Optional)
Add WebSocket packet listener for:
- `study_delete_session` confirmations
- `chart_delete_session` acknowledgements
- Real-time cleanup validation

### Plan C (If needed)
Full confirmation manager:
- Acknowledgement tracking system
- 20+ scrape soak testing
- Dynamic delay adjustment

---
**Deployment Date**: November 11, 2025  
**Version**: v1.3.0  
**Status**: ✅ Production Ready  
**Architect Review**: PASS
