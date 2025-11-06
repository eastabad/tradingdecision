#!/usr/bin/env node
/**
 * 持久化TradingView数据采集微服务
 * 
 * 架构：
 * - Express HTTP服务器（端口3001）
 * - TradingView Client保持登录状态（session复用）
 * - 零冷启动（进程常驻运行）
 * - 健康检查端点
 */

const express = require('express');
const TradingView = require('@mathieuc/tradingview');

const app = express();
app.use(express.json());
app.use(require('cors')());

const PORT = process.env.TRADINGVIEW_SERVICE_PORT || 3001;

// 全局TradingView客户端（复用session）
let tvClient = null;
let clientInitialized = false;
let initializationError = null;

// 服务统计
const stats = {
  startTime: new Date(),
  totalRequests: 0,
  successfulRequests: 0,
  failedRequests: 0,
  lastRequestTime: null,
  lastError: null
};

/**
 * 初始化TradingView客户端（仅在启动时执行一次）
 */
async function initializeTradingViewClient() {
  try {
    const sessionId = process.env.TRADINGVIEW_SESSION_ID;
    const signature = process.env.TRADINGVIEW_SESSIONID_SIGN;

    if (!sessionId) {
      throw new Error('TRADINGVIEW_SESSION_ID environment variable is required');
    }

    const clientConfig = { token: sessionId };
    if (signature) {
      clientConfig.signature = signature;
    }

    tvClient = new TradingView.Client(clientConfig);
    clientInitialized = true;
    
    console.log('[INFO] ✅ TradingView客户端初始化成功（Session已建立）');
    console.log('[INFO] 🔄 Session将在服务运行期间保持连接');
    
    return true;
  } catch (error) {
    initializationError = error.message;
    console.error('[ERROR] ❌ TradingView客户端初始化失败:', error);
    return false;
  }
}

/**
 * 采集TradingView数据（核心逻辑）
 */
async function scrapeData(symbol, timeframe, chartId, duration = 15) {
  if (!clientInitialized || !tvClient) {
    throw new Error('TradingView client not initialized');
  }

  // 创建新的图表会话（复用已登录的client）
  const chart = new tvClient.Session.Chart();

  const collectedData = {
    symbol,
    timeframe,
    chartId,
    studies: [],
    error: null,
  };

  // 清理函数（防止资源泄漏）
  const cleanup = () => {
    try {
      if (chart && chart.delete) {
        chart.delete();
        console.log('[INFO] Chart session已清理');
      }
    } catch (err) {
      console.warn('[WARN] Chart cleanup失败:', err);
    }
  };

  return new Promise((resolve, reject) => {
    // 设置超时保护
    const timeout = setTimeout(() => {
      cleanup();
      reject(new Error(`采集超时（${duration + 10}秒）`));
    }, (duration + 10) * 1000);

    // 错误处理
    chart.onError((...err) => {
      clearTimeout(timeout);
      cleanup();
      console.error('[ERROR] Chart error:', ...err);
      collectedData.error = err.join(' ');
      reject(new Error(collectedData.error));
    });

    // 设置市场和时间框架
    chart.setMarket(symbol, {
      timeframe: timeframe,
      range: 2,
      session: "extended",
    });

    // 监听符号加载完成
    chart.onSymbolLoaded(() => {
      console.log(`[INFO] 市场 "${chart.infos.description}" 加载成功`);
    });

    // 如果提供了chartId，加载私有指标
    if (chartId) {
      (async () => {
        try {
          const sessionId = process.env.TRADINGVIEW_SESSION_ID;
          const indicatorsList = await TradingView.getPrivateIndicators(sessionId);

          if (!indicatorsList || indicatorsList.length === 0) {
            console.warn('[WARN] 未找到私有指标');
            return;
          }

          console.log(`[INFO] 发现 ${indicatorsList.length} 个私有指标`);

          // 匹配指标（使用原有逻辑）
          let matchedIndicator = null;
          const indicatorFilter = '@TDindicator ABAD'; // 固定使用这个指标

          for (const ind of indicatorsList) {
            if (ind.name && ind.name.includes(indicatorFilter)) {
              matchedIndicator = ind;
              break;
            }
          }

          if (!matchedIndicator) {
            console.warn(`[WARN] 未找到匹配的指标: ${indicatorFilter}`);
            return;
          }

          console.log(`[INFO] 正在加载指标: ${matchedIndicator.name}`);
          
          // 使用matchedIndicator.get()获取指标实例（与subprocess版本一致）
          const indicatorLoadPromise = matchedIndicator.get();
          const timeoutPromise = new Promise((_, reject) => 
            setTimeout(() => reject(new Error('指标加载超时')), 10000)
          );
          
          const indicatorInstance = await Promise.race([indicatorLoadPromise, timeoutPromise]);
          const study = new chart.Study(indicatorInstance);

          study.onReady(() => {
            console.log(`[INFO] 指标 "${matchedIndicator.name}" 已就绪`);
          });

          study.onUpdate(() => {
            if (!study.periods || study.periods.length === 0) {
              return;
            }

            const periods = study.periods.slice(-2);
            if (periods.length === 0) return;

            const latestPeriod = periods[0];
            const plots = {};
            
            Object.keys(latestPeriod).forEach(key => {
              if (key !== '$time' && !key.endsWith('_colorer')) {
                plots[key] = latestPeriod[key];
              }
            });

            collectedData.studies = [{
              name: matchedIndicator.name,
              plots: plots,
            }];

            console.log(`[INFO] ✅ 采集成功: ${Object.keys(plots).length} 个指标`);
          });

          // 等待数据收集
          setTimeout(() => {
            clearTimeout(timeout);
            cleanup();
            resolve(collectedData);
          }, duration * 1000);

        } catch (error) {
          clearTimeout(timeout);
          cleanup();
          reject(error);
        }
      })();
    } else {
      // 无chartId，简单返回
      setTimeout(() => {
        clearTimeout(timeout);
        cleanup();
        resolve(collectedData);
      }, duration * 1000);
    }
  });
}

/**
 * POST /scrape - 数据采集接口
 */
app.post('/scrape', async (req, res) => {
  stats.totalRequests++;
  stats.lastRequestTime = new Date();

  try {
    const { symbol, timeframe, chartId, duration } = req.body;

    if (!symbol || !timeframe) {
      stats.failedRequests++;
      return res.status(400).json({
        error: 'Missing required parameters: symbol, timeframe'
      });
    }

    console.log(`[REQUEST] 📊 采集请求: ${symbol} ${timeframe}分钟`);

    const data = await scrapeData(symbol, timeframe, chartId, duration || 15);

    stats.successfulRequests++;
    res.json({
      success: true,
      data: data
    });

  } catch (error) {
    stats.failedRequests++;
    stats.lastError = {
      message: error.message,
      timestamp: new Date()
    };

    console.error('[ERROR] 采集失败:', error);
    
    res.status(500).json({
      success: false,
      error: error.message
    });
  }
});

/**
 * GET /health - 健康检查端点
 */
app.get('/health', (req, res) => {
  const uptime = Math.floor((new Date() - stats.startTime) / 1000);
  const successRate = stats.totalRequests > 0 
    ? (stats.successfulRequests / stats.totalRequests * 100).toFixed(2)
    : 0;

  res.json({
    status: clientInitialized ? 'healthy' : 'unhealthy',
    initialized: clientInitialized,
    initializationError: initializationError,
    uptime: `${uptime}秒`,
    stats: {
      totalRequests: stats.totalRequests,
      successfulRequests: stats.successfulRequests,
      failedRequests: stats.failedRequests,
      successRate: `${successRate}%`,
      lastRequestTime: stats.lastRequestTime,
      lastError: stats.lastError
    },
    timestamp: new Date().toISOString()
  });
});

/**
 * GET / - 服务信息
 */
app.get('/', (req, res) => {
  res.json({
    service: 'TradingView数据采集微服务',
    version: '1.0.0',
    status: clientInitialized ? 'running' : 'initializing',
    endpoints: {
      scrape: 'POST /scrape',
      health: 'GET /health'
    }
  });
});

/**
 * 启动服务器
 */
async function startServer() {
  console.log('='.repeat(60));
  console.log('🚀 TradingView数据采集微服务');
  console.log('='.repeat(60));

  // 初始化TradingView客户端
  console.log('[INIT] 正在初始化TradingView客户端...');
  await initializeTradingViewClient();

  // 启动HTTP服务器
  app.listen(PORT, '0.0.0.0', () => {
    console.log('='.repeat(60));
    console.log(`✅ 服务已启动`);
    console.log(`📍 端口: ${PORT}`);
    console.log(`🔗 健康检查: http://localhost:${PORT}/health`);
    console.log(`🔗 采集接口: POST http://localhost:${PORT}/scrape`);
    console.log('='.repeat(60));
    
    if (clientInitialized) {
      console.log('✅ TradingView Session已就绪');
      console.log('🔄 Session将保持在线，无需重新登录');
    } else {
      console.log('⚠️  TradingView Session初始化失败');
      console.log('❌ 请检查环境变量: TRADINGVIEW_SESSION_ID');
    }
    console.log('='.repeat(60));
  });
}

// 优雅关闭
process.on('SIGINT', () => {
  console.log('\n[SHUTDOWN] 正在关闭服务...');
  process.exit(0);
});

process.on('SIGTERM', () => {
  console.log('\n[SHUTDOWN] 正在关闭服务...');
  process.exit(0);
});

// 启动
startServer().catch(error => {
  console.error('[FATAL] 服务启动失败:', error);
  process.exit(1);
});
