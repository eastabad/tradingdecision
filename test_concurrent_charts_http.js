/**
 * 并发HTTP请求测试脚本
 * 验证微服务的多路复用能力
 */

const http = require('http');

const CONFIG = {
  host: 'localhost',
  port: 3001,
  concurrent: 5,
  symbols: ['NASDAQ:AAPL', 'NASDAQ:TSLA', 'NASDAQ:GOOGL', 'NYSE:JPM', 'BINANCE:BTCUSDT']
};

function sendRequest(symbol, id) {
  return new Promise(resolve => {
    const start = Date.now();
    const data = JSON.stringify({ symbol, timeframe: 15, chartId: 'H9T0AnUL', duration: 15 });
    
    const req = http.request({
      hostname: CONFIG.host,
      port: CONFIG.port,
      path: '/scrape',
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(data) },
      timeout: 30000
    }, res => {
      let body = '';
      res.on('data', chunk => body += chunk);
      res.on('end', () => {
        const duration = Date.now() - start;
        const success = res.statusCode === 200;
        console.log(`[${id}] ${success ? '✅' : '❌'} ${symbol} (${duration}ms)`);
        resolve({ id, symbol, success, duration });
      });
    });

    req.on('error', err => {
      console.log(`[${id}] ❌ ${symbol}: ${err.message}`);
      resolve({ id, symbol, success: false, duration: Date.now() - start });
    });

    req.write(data);
    req.end();
  });
}

async function run() {
  console.log('🧪 并发测试开始...\n');
  
  const results = await Promise.all(
    CONFIG.symbols.slice(0, CONFIG.concurrent).map((s, i) => sendRequest(s, i + 1))
  );
  
  const success = results.filter(r => r.success).length;
  console.log(`\n📊 结果: ${success}/${results.length} 成功`);
  process.exit(success === results.length ? 0 : 1);
}

run();
