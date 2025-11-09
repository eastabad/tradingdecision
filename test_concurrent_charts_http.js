/**
 * 并发HTTP请求测试脚本 - 不使用chartId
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
    // 移除chartId - 让代码自动加载私有指标
    const data = JSON.stringify({ symbol, timeframe: 15, duration: 20 });
    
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
        if (!success) {
          console.log(`[${id}] Response: ${body.substring(0, 200)}`);
        }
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
  console.log('🧪 并发测试开始（无chartId）...\n');
  
  const results = await Promise.all(
    CONFIG.symbols.slice(0, CONFIG.concurrent).map((s, i) => sendRequest(s, i + 1))
  );
  
  const success = results.filter(r => r.success).length;
  console.log(`\n📊 结果: ${success}/${results.length} 成功`);
  process.exit(success === results.length ? 0 : 1);
}

run();
