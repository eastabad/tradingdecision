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
const TradingView = require('./vendor/tradingview');
const https = require('https');

const app = express();
app.use(express.json());
app.use(require('cors')());

// 🔥 生产环境内存日志系统
const MAX_LOG_ENTRIES = 1000;  // 保留最近1000条日志
const memoryLogs = [];  // 内存日志缓冲区
const isProduction = !!process.env.REPL_DEPLOYMENT;  // 检测生产环境

// 重写console方法以捕获所有日志
const originalConsoleLog = console.log;
const originalConsoleError = console.error;
const originalConsoleWarn = console.warn;

function captureLog(level, args) {
  const timestamp = new Date().toISOString();
  const message = args.map(arg => 
    typeof arg === 'object' ? JSON.stringify(arg) : String(arg)
  ).join(' ');
  
  // 添加到内存缓冲区
  memoryLogs.push({
    timestamp,
    level,
    message
  });
  
  // 保持缓冲区大小
  if (memoryLogs.length > MAX_LOG_ENTRIES) {
    memoryLogs.shift();
  }
}

// 只在生产环境拦截console输出
if (isProduction) {
  console.log = function(...args) {
    captureLog('INFO', args);
    originalConsoleLog.apply(console, args);
  };
  
  console.error = function(...args) {
    captureLog('ERROR', args);
    originalConsoleError.apply(console, args);
  };
  
  console.warn = function(...args) {
    captureLog('WARN', args);
    originalConsoleWarn.apply(console, args);
  };
  
  originalConsoleLog('✅ 生产环境内存日志系统已启用（缓冲区：1000条）');
}

const PORT = process.env.TRADINGVIEW_SERVICE_PORT || 3001;

// 全局TradingView客户端（复用session）
let tvClient = null;
let clientInitialized = false;
let initializationError = null;

// 🔥 指标metadata持久化缓存（一次查询，永久使用）
// ⚠️ 重要：不缓存indicator instance对象，因为每个Chart需要独立的instance
//    缓存metadata对象，每次通过metadata.get()获取新实例
let cachedIndicatorMetadata = null;  // Indicator metadata对象（包含.get()方法）
const INDICATOR_NAME = '@TDindicator ABAD';  // 目标指标名称
let indicatorMetadataRefreshPromise = null; // 🔒 并发保护：防止同时查询metadata

// Session重连状态
let isReconnecting = false;
let reconnectAttempts = 0;
let lastDisconnectTime = null;
let lastReconnectTime = null;

// 服务统计
const stats = {
  startTime: new Date(),
  totalRequests: 0,
  successfulRequests: 0,
  failedRequests: 0,
  lastRequestTime: null,
  lastError: null,
  reconnectCount: 0,
  activeCharts: 0,  // 🔒 追踪活跃Chart数量（session监控）
  maxConcurrentCharts: 0,  // 🔒 历史最大并发Chart数
  studiesCreated: 0,  // 🔒 累计创建的Study数量
  studiesDeleted: 0,  // 🔒 累计删除的Study数量
  // 📊 当前Session统计（每次重连后重置）
  sessionStudiesCreated: 0,
  sessionStudiesDeleted: 0,
  sessionStartTime: new Date()
};

// 🔒 请求队列：已弃用（保留代码用于回退）
// ✅ 库支持真并发：通过连接多路复用 (Connection Multiplexing)
//    - 单个WebSocket连接
//    - 每个Chart有独立的cs_ID标识符
//    - Client的onmessage分发器保证数据不混淆
let requestQueue = Promise.resolve();
let activeRequests = 0;

/**
 * [已弃用] 串行化执行采集请求
 * 
 * 原因：@mathieuc/tradingview库设计初衷就是支持并发
 * - 协议层面支持多路复用（每个Chart有唯一cs_ID）
 * - Client中央调度器保证数据正确分发
 * - 无需队列限制
 * 
 * 保留此函数用于紧急回退
 */
async function queuedScrapeData(symbol, timeframe, chartId, duration) {
  // 创建当前请求的Promise（独立的）
  const currentRequest = new Promise((resolve, reject) => {
    // 将请求添加到队列末尾
    requestQueue = requestQueue.then(async () => {
      activeRequests++;
      console.log(`[QUEUE] 🔄 处理请求 (队列中: ${activeRequests}个): ${symbol} ${timeframe}分钟`);
      
      try {
        const result = await scrapeData(symbol, timeframe, chartId, duration);
        activeRequests--;
        console.log(`[QUEUE] ✅ 请求完成 (剩余: ${activeRequests}个)`);
        resolve(result);  // 解析当前请求的Promise
      } catch (error) {
        activeRequests--;
        console.log(`[QUEUE] ❌ 请求失败 (剩余: ${activeRequests}个)`);
        reject(error);  // 拒绝当前请求的Promise
      }
    }).catch(error => {
      // 队列中前面的请求失败，不影响当前请求
      console.warn('[QUEUE] ⚠️ 队列中前置请求失败，继续处理当前请求');
    });
  });
  
  return currentRequest;  // 返回当前请求的独立Promise
}

/**
 * 发送Discord通知（内部吞掉所有错误，永不抛异常）
 */
async function sendDiscordNotification(title, message, color = 0xFF5555) {
  try {
    const webhookUrl = process.env.DISCORD_WEBHOOK_URL;
    if (!webhookUrl) {
      console.warn('[WARN] DISCORD_WEBHOOK_URL未配置，跳过通知');
      return;
    }

    const url = new URL(webhookUrl);
    const payload = JSON.stringify({
      embeds: [{
        title: title,
        description: message,
        color: color,
        timestamp: new Date().toISOString(),
        footer: { text: 'TradingView Microservice' }
      }]
    });

    const options = {
      hostname: url.hostname,
      port: url.port || 443,
      path: url.pathname + url.search,
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Content-Length': Buffer.byteLength(payload)
      }
    };

    await new Promise((resolve, reject) => {
      const req = https.request(options, (res) => {
        if (res.statusCode === 204 || res.statusCode === 200) {
          console.log('[INFO] ✅ Discord通知已发送');
          resolve();
        } else {
          console.warn(`[WARN] Discord通知失败: HTTP ${res.statusCode}`);
          resolve(); // 失败也resolve，不reject
        }
      });

      req.on('error', (error) => {
        console.warn('[WARN] Discord通知发送失败:', error.message);
        resolve(); // 网络错误也resolve
      });

      req.write(payload);
      req.end();
    });
  } catch (error) {
    // 捕获所有异常（如URL解析错误），只记录日志
    console.warn('[WARN] Discord通知异常:', error.message);
  }
  // 函数永远不抛异常
}

/**
 * 初始化TradingView客户端（支持重连）
 */
async function initializeTradingViewClient(isReconnect = false) {
  try {
    const sessionId = process.env.TRADINGVIEW_SESSION_ID;
    const signature = process.env.TRADINGVIEW_SESSIONID_SIGN;

    if (!sessionId) {
      throw new Error('TRADINGVIEW_SESSION_ID environment variable is required');
    }

    // 🔒 关键修复：重连时完全关闭旧client
    if (isReconnect && tvClient) {
      try {
        console.log('[INFO] 正在关闭旧的TradingView客户端...');
        if (tvClient.end) {
          await tvClient.end();
        }
        tvClient = null;
        console.log('[INFO] ✅ 旧客户端已关闭');
      } catch (err) {
        console.warn('[WARN] 关闭旧客户端失败:', err.message);
      }
    }

    const clientConfig = { 
      token: sessionId
      // DEBUG: true  // 已禁用（排查完成）
    };
    if (signature) {
      clientConfig.signature = signature;
    }

    tvClient = new TradingView.Client(clientConfig);
    
    // 监听客户端错误和断开事件
    if (tvClient && tvClient.onError) {
      tvClient.onError((...args) => {
        // 🔒 过滤预期的 chart delete 确认包（避免误报）
        const errorStr = JSON.stringify(args);
        if (errorStr.includes('unknown_session_id') && errorStr.includes('chart_delete_session')) {
          console.log('[INFO] ✅ Chart delete确认包（正常，忽略）');
          return;
        }
        
        // 🔥 关键监控：检测"maximum studies"错误并立即重启client
        // 🔒 Architect建议：使用更精确的匹配条件，避免误报
        const errorStrLower = errorStr.toLowerCase();
        const isMaxStudiesError = 
          errorStrLower.includes('maximum') && 
          errorStrLower.includes('studies') && 
          errorStrLower.includes('chart');
        
        if (isMaxStudiesError) {
          // 🔒 Architect建议：检查isReconnecting标志，防止重复告警
          if (isReconnecting) {
            console.log('[INFO] ⚠️ 检测到maximum studies错误，但已在重连中，跳过重复处理');
            return;
          }
          
          console.error('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');
          console.error('[CRITICAL] 🚨 检测到Study泄漏错误！');
          console.error('[CRITICAL] 错误: The maximum number of studies per chart has been reached');
          console.error('[CRITICAL] 原因: Chart未正确清理，Studies累积超过TradingView限制');
          console.error('[CRITICAL] 操作: 立即重启TradingView Client以清空所有Studies');
          console.error('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');
          
          // 🔒 Architect建议：使用Session级别统计，更准确反映当前泄漏情况
          const sessionLeak = stats.sessionStudiesCreated - stats.sessionStudiesDeleted;
          const totalLeak = stats.studiesCreated - stats.studiesDeleted;
          const sessionDuration = ((Date.now() - stats.sessionStartTime.getTime()) / 1000 / 60).toFixed(1);
          
          console.error(`[STATS] 当前Session (运行${sessionDuration}分钟):`);
          console.error(`[STATS]   - 创建: ${stats.sessionStudiesCreated}, 删除: ${stats.sessionStudiesDeleted}, 泄漏: ${sessionLeak}`);
          console.error(`[STATS] 历史累计:`);
          console.error(`[STATS]   - 创建: ${stats.studiesCreated}, 删除: ${stats.studiesDeleted}, 泄漏: ${totalLeak}`);
          console.error(`[STATS] activeCharts=${stats.activeCharts}`);
          
          // 发送Discord告警通知（非阻塞）
          sendDiscordNotification(
            '🚨 Study泄漏检测 - Client自动重启',
            `检测到TradingView "maximum studies" 错误\n\n` +
            `**当前Session (${sessionDuration}分钟)**\n` +
            `- 创建: ${stats.sessionStudiesCreated} Studies\n` +
            `- 删除: ${stats.sessionStudiesDeleted} Studies\n` +
            `- 泄漏: ${sessionLeak} Studies\n\n` +
            `**历史累计**\n` +
            `- 总泄漏: ${totalLeak} Studies\n` +
            `- 活跃Charts: ${stats.activeCharts}\n\n` +
            `✅ 正在自动重启Client以清空所有Studies`,
            0xFFA500 // 橙色告警
          );
          
          // 立即触发Client重启（完全清空所有Studies）
          console.error('[CRITICAL] ⚡ 触发Client重启...');
          handleClientDisconnect();
          return;
        }
        
        // 🔍 详细错误日志（捕获所有参数）
        console.error('[ERROR] ❌ TradingView客户端错误（详细）:');
        console.error('[ERROR] 参数数量:', args.length);
        
        args.forEach((arg, index) => {
          console.error(`[ERROR] 参数[${index}] 类型:`, typeof arg);
          console.error(`[ERROR] 参数[${index}] 内容:`, arg);
          
          if (arg && typeof arg === 'object') {
            console.error(`[ERROR] 参数[${index}] 键值:`, Object.keys(arg));
            console.error(`[ERROR] 参数[${index}] JSON:`, JSON.stringify(arg, null, 2));
          }
        });
        
        // 特别关注packet.p（第二个参数）
        if (args.length > 1) {
          console.error('[ERROR] 🔑 关键信息 packet.p:', args[1]);
          
          // 🔒 关键修复：忽略unknown_session_id错误
          // 这是Chart删除时的预期错误（TradingView服务器已自动清理session）
          const packetData = JSON.stringify(args[1]);
          if (packetData.includes('unknown_session_id') && packetData.includes('chart_delete_session')) {
            console.log('[INFO] ℹ️ 忽略Chart删除错误（session已被服务器清理，这是正常现象）');
            console.log('[INFO] ✅ 不触发断开重连，保持连接');
            return; // 不触发handleClientDisconnect()
          }
        }
        
        // 只有非预期错误才触发断开重连
        console.error('[ERROR] ⚠️ 检测到非预期错误，触发断开重连');
        handleClientDisconnect();
      });
    }
    
    clientInitialized = true;
    initializationError = null;
    
    // 🚀 v1.3.3 初始化Confirmation Manager
    cleanupConfirmationManager.init(tvClient);
    
    if (isReconnect) {
      lastReconnectTime = new Date();
      stats.reconnectCount++;
      
      // 🔒 Architect建议：重置Session级别统计
      stats.sessionStudiesCreated = 0;
      stats.sessionStudiesDeleted = 0;
      stats.sessionStartTime = new Date();
      
      console.log('[INFO] 🔄 TradingView Session重连成功');
      console.log('[INFO] 📊 Session统计已重置（用于准确追踪泄漏）');
      
      reconnectAttempts = 0;
      isReconnecting = false;
      
      // 不再发送Discord通知（已禁用）
      // await sendDiscordNotification(
      //   '✅ TradingView Session重连成功',
      //   `微服务已恢复正常\n` +
      //   `重连尝试: ${stats.reconnectCount}\n` +
      //   `离线时长: ${lastDisconnectTime ? Math.floor((Date.now() - lastDisconnectTime.getTime()) / 1000) : 0}秒`,
      //   0x00FF00 // 绿色
      // );
    } else {
      console.log('[INFO] ✅ TradingView客户端初始化成功（Session已建立）');
      console.log('[INFO] 🔄 Session将在服务运行期间保持连接');
    }
    
    return true;
  } catch (error) {
    initializationError = error.message;
    console.error('[ERROR] ❌ TradingView客户端初始化失败:', error);
    return false;
  }
}

/**
 * 处理客户端断开（触发自动重连）
 */
async function handleClientDisconnect() {
  if (isReconnecting) {
    console.log('[INFO] 已在重连中，跳过');
    return;
  }

  lastDisconnectTime = new Date();
  clientInitialized = false;
  isReconnecting = true;
  reconnectAttempts = 0;

  console.error('[ERROR] ⚠️ TradingView Session断开，开始自动重连...');

  // 不再发送Discord通知（已禁用）
  // await sendDiscordNotification(
  //   '⚠️ TradingView Session离线',
  //   `微服务检测到Session断开\n` +
  //   `时间: ${lastDisconnectTime.toLocaleString('zh-CN', { timeZone: 'America/New_York' })} EST\n` +
  //   `正在尝试自动重连...`,
  //   0xFF5555 // 红色
  // );

  // 启动指数退避重连
  attemptReconnect();
}

/**
 * 尝试重连（指数退避策略）
 */
async function attemptReconnect() {
  reconnectAttempts++;
  const delay = Math.min(1000 * Math.pow(2, reconnectAttempts - 1), 60000); // 最大60秒
  
  console.log(`[INFO] 第${reconnectAttempts}次重连尝试，${delay / 1000}秒后执行...`);

  setTimeout(async () => {
    try {
      const success = await initializeTradingViewClient(true);
      
      if (!success && reconnectAttempts < 10) {
        // 失败且未超过最大次数，继续重试
        attemptReconnect();
      } else if (reconnectAttempts >= 10) {
        console.error('[ERROR] ❌ 重连失败超过10次，停止重试');
        isReconnecting = false;
        
        // 不再发送Discord通知（已禁用）
        // await sendDiscordNotification(
        //   '❌ TradingView Session重连失败',
        //   `已尝试${reconnectAttempts}次重连，均失败\n` +
        //   `请检查TradingView凭证或手动重启服务`,
        //   0xFF0000 // 深红色
        // );
      }
    } catch (error) {
      // 捕获所有意外异常，确保重试不中断
      console.error('[ERROR] 重连尝试异常:', error);
      if (reconnectAttempts < 10) {
        attemptReconnect(); // 继续重试
      }
    }
  }, delay);
}

/**
 * 获取指标实例（为每个Chart创建独立instance）
 * 
 * ⚠️ 关键修复：每个Chart必须有独立的indicator instance
 *    - 共享instance会导致TradingView拒绝Chart初始化
 *    - 只缓存ID，每次通过TradingView.getIndicator(id)获取新instance
 * 
 * 优化特性：
 * 1. 🔒 并发保护：多个请求同时查询ID时，只有一个会查询410个指标
 * 2. 🔄 失败重试：获取失败时重试3次
 * 3. ✅ 持久化：ID一旦获取，永久缓存
 */
async function getCachedIndicatorInstance() {
  // 🔥 步骤1：确保metadata已缓存（首次会查询410个指标）
  if (!cachedIndicatorMetadata) {
    cachedIndicatorMetadata = await getCachedIndicatorMetadata();
  }
  
  // 🔥 步骤2：使用metadata的.get()方法获取新instance（每个Chart独立）
  console.log('[INFO] 🚀 为当前Chart创建独立的indicator instance');
  console.log(`[INFO] 使用指标: ${cachedIndicatorMetadata.name}`);
  
  try {
    const indicatorLoadPromise = cachedIndicatorMetadata.get();
    const timeoutPromise = new Promise((_, reject) => 
      setTimeout(() => reject(new Error('指标加载超时')), 30000)
    );
    
    const indicatorInstance = await Promise.race([indicatorLoadPromise, timeoutPromise]);
    
    if (!indicatorInstance) {
      throw new Error('指标实例为空');
    }
    
    console.log(`[INFO] ✅ 独立indicator instance创建成功`);
    return indicatorInstance;
    
  } catch (error) {
    console.error(`[ERROR] 获取indicator instance失败: ${error.message}`);
    // 如果获取失败，清除缓存强制下次重新查询
    cachedIndicatorMetadata = null;
    throw error;
  }
}

/**
 * 获取并缓存指标metadata对象（仅在首次或失效时查询410个指标）
 * 
 * ⚠️ 关键修复：私有指标必须通过getPrivateIndicators获取metadata对象
 *    - 不能直接调用TradingView.getIndicator(id)（仅支持公开指标）
 *    - 缓存indicator metadata对象，每个Chart调用.get()获取instance
 */
async function getCachedIndicatorMetadata() {
  if (cachedIndicatorMetadata) {
    return cachedIndicatorMetadata;
  }
  
  // 🔒 并发保护：如果已经有查询正在进行，等待它完成
  if (indicatorMetadataRefreshPromise) {
    console.log('[INFO] ⏳ 等待其他请求完成指标metadata查询...');
    return await indicatorMetadataRefreshPromise;
  }
  
  // 创建查询Promise（其他并发请求会等待这个）
  indicatorMetadataRefreshPromise = (async () => {
    console.log('[INFO] 📡 查询私有指标metadata（将永久缓存）');
    
    // 🔄 重试逻辑：最多重试3次
    const maxRetries = 3;
    let lastError = null;
    
    for (let attempt = 1; attempt <= maxRetries; attempt++) {
      try {
        const sessionId = process.env.TRADINGVIEW_SESSION_ID;
        const indicatorsList = await TradingView.getPrivateIndicators(sessionId);
        
        if (!indicatorsList || indicatorsList.length === 0) {
          throw new Error('未找到私有指标列表');
        }
        
        console.log(`[INFO] 发现 ${indicatorsList.length} 个私有指标`);
        
        // 匹配目标指标
        let matchedIndicator = null;
        
        for (const ind of indicatorsList) {
          if (ind.name && ind.name.includes(INDICATOR_NAME)) {
            matchedIndicator = ind;
            break;
          }
        }
        
        if (!matchedIndicator) {
          throw new Error(`未找到匹配的指标: ${INDICATOR_NAME}`);
        }
        
        if (!matchedIndicator.id) {
          throw new Error('指标没有ID字段');
        }
        
        // ✅ 成功：缓存metadata对象（永久）
        cachedIndicatorMetadata = matchedIndicator;
        console.log(`[INFO] ✅ 指标metadata已缓存: ${matchedIndicator.name} (ID: ${matchedIndicator.id})`);
        
        return cachedIndicatorMetadata;
        
      } catch (error) {
        lastError = error;
        console.error(`[ERROR] 指标metadata查询失败（第${attempt}/${maxRetries}次）: ${error.message}`);
        
        if (attempt < maxRetries) {
          // 指数退避重试
          const waitTime = Math.pow(2, attempt - 1) * 1000;
          console.log(`[INFO] ⏳ ${waitTime}ms后重试...`);
          await new Promise(resolve => setTimeout(resolve, waitTime));
        }
      }
    }
    
    // 所有重试都失败
    throw new Error(`无法获取指标metadata: ${lastError?.message || '未知错误'}`);
    
  })();
  
  try {
    const result = await indicatorMetadataRefreshPromise;
    return result;
  } finally {
    // 清除查询Promise，允许下次查询
    indicatorMetadataRefreshPromise = null;
  }
}

/**
 * 手动使缓存失效（当检测到TradingView错误时调用）
 */
function invalidateIndicatorCache() {
  console.warn('[WARN] 🗑️ 指标metadata缓存已失效（检测到TradingView错误）');
  cachedIndicatorMetadata = null;
  indicatorMetadataRefreshPromise = null;
}

/**
 * 🚀 v1.3.3 Confirmation Manager（混合cleanup机制 - Architect设计）
 * 
 * 简化设计（利用v1.3.2串行化特性）：
 * - v1.3.2已经完全串行化（maxConcurrentCharts=1）
 * - 同一时间只有一个cleanup运行 → 不需要per-session tracking
 * - 监听下一个study/chart删除确认包
 * - 1200ms fallback timeout（Architect建议）
 * 
 * 优势：
 * - 更快：确认后立即继续（不盲等1.8s）
 * - 简单：单一pending state（无并发冲突）
 * - 确定性：fallback确保Promise总会resolve
 */
class CleanupConfirmationManager {
  #currentCleanup = null; // { studyConfirmed, chartConfirmed, resolve, timeout, startTime }
  #isInitialized = false;
  
  /**
   * 初始化管理器（只调用一次，注册全局onData监听器）
   */
  init(tvClient) {
    if (this.#isInitialized) return;
    this.#isInitialized = true;
    
    console.log('[CONFIRM_MGR] 📡 初始化cleanup确认管理器（串行模式）');
    
    // 注册全局消息监听器（监听删除确认包）
    tvClient.onData((packet) => {
      // 确认包格式: { m: 'study_deleted', p: [chartId, studyId, ...] }
      if (packet.m === 'study_deleted') {
        this.#handleStudyConfirmation();
      } else if (packet.m === 'chart_deleted') {
        this.#handleChartConfirmation();
      }
    });
  }
  
  /**
   * 处理Study删除确认包
   */
  #handleStudyConfirmation() {
    if (!this.#currentCleanup) return;
    
    this.#currentCleanup.studyConfirmed = true;
    const elapsed = ((Date.now() - this.#currentCleanup.startTime) / 1000).toFixed(2);
    console.log(`[CONFIRM_MGR] ✅ Study删除确认收到 (${elapsed}s)`);
    
    this.#checkComplete();
  }
  
  /**
   * 处理Chart删除确认包
   */
  #handleChartConfirmation() {
    if (!this.#currentCleanup) return;
    
    this.#currentCleanup.chartConfirmed = true;
    const elapsed = ((Date.now() - this.#currentCleanup.startTime) / 1000).toFixed(2);
    console.log(`[CONFIRM_MGR] ✅ Chart删除确认收到 (${elapsed}s)`);
    
    this.#checkComplete();
  }
  
  /**
   * 检查是否都确认了（Study确认包 + Chart 200ms延迟）
   */
  #checkComplete() {
    if (!this.#currentCleanup) return;
    
    if (this.#currentCleanup.studyConfirmed && this.#currentCleanup.chartConfirmed) {
      const elapsed = ((Date.now() - this.#currentCleanup.startTime) / 1000).toFixed(2);
      this.#complete('confirmations_received');
    }
  }
  
  /**
   * 完成cleanup（Study确认包 + Chart固定延迟）
   */
  #complete(reason) {
    if (!this.#currentCleanup || this.#currentCleanup.completed) return;
    
    this.#currentCleanup.completed = true;
    clearTimeout(this.#currentCleanup.timeout);
    
    const elapsed = ((Date.now() - this.#currentCleanup.startTime) / 1000).toFixed(2);
    
    if (reason === 'confirmations_received') {
      console.log(`[CONFIRM_MGR] ✅ Cleanup完成 (耗时: ${elapsed}s, Study确认包+Chart固定延迟)`);
    } else if (reason === 'timeout') {
      console.warn(`[CONFIRM_MGR] ⏱️ Study确认超时，使用fallback (${elapsed}s)`);
      console.warn(`[CONFIRM_MGR]    Study: ${this.#currentCleanup.studyConfirmed}, Chart: ${this.#currentCleanup.chartConfirmed}`);
    }
    
    const resolveFunc = this.#currentCleanup.resolve;
    this.#currentCleanup = null; // 清理状态
    resolveFunc(); // 释放Promise
  }
  
  /**
   * 等待cleanup完成（Study确认包 + Chart固定延迟）
   * 
   * 方案1优化：
   * - Study: 等待确认包（~80ms）
   * - Chart: 固定200ms延迟（服务器端删除时间）
   * - 总耗时: ~280ms（比v1.3.2快84%）
   */
  async waitForCleanup(studyInstance, chart, fallbackTimeout = 500) {
    return new Promise((resolve) => {
      // 记录当前cleanup state
      this.#currentCleanup = {
        studyConfirmed: !studyInstance, // 没有study时标记为已确认
        chartConfirmed: false,
        resolve,
        timeout: null,
        startTime: Date.now(),
        completed: false
      };
      
      // 设置fallback timeout（仅为Study确认的安全网）
      this.#currentCleanup.timeout = setTimeout(() => {
        this.#complete('timeout');
      }, fallbackTimeout);
      
      console.log(`[CONFIRM_MGR] 🗑️ 开始cleanup（Study等待确认，Chart固定200ms）`);
      
      // 发送Study删除命令（等待确认包）
      try {
        if (studyInstance && studyInstance.remove) {
          studyInstance.remove();
          stats.studiesDeleted++;
          stats.sessionStudiesDeleted++;  // 📊 Session统计
          console.log(`[CONFIRM_MGR]    Study删除命令已发送 (总删除: ${stats.studiesDeleted}, Session: ${stats.sessionStudiesDeleted})`);
        }
      } catch (err) {
        console.warn(`[CONFIRM_MGR] ⚠️ Study删除警告: ${err.message}`);
        this.#currentCleanup.studyConfirmed = true;
      }
      
      // 发送Chart删除命令 + 固定200ms延迟后标记为确认
      try {
        if (chart && chart.delete) {
          chart.delete();
          console.log(`[CONFIRM_MGR]    Chart删除命令已发送`);
          
          // Chart不等待确认包，200ms后直接标记为完成
          setTimeout(() => {
            if (this.#currentCleanup && !this.#currentCleanup.completed) {
              this.#currentCleanup.chartConfirmed = true;
              console.log(`[CONFIRM_MGR] ✅ Chart删除完成 (固定200ms延迟)`);
              this.#checkComplete();
            }
          }, 200);
        }
      } catch (err) {
        console.warn(`[CONFIRM_MGR] ⚠️ Chart删除警告: ${err.message}`);
        this.#currentCleanup.chartConfirmed = true;
      }
      
      // 检查是否可以立即完成
      this.#checkComplete();
    });
  }
}

// 全局单例
const cleanupConfirmationManager = new CleanupConfirmationManager();

/**
 * 🚀 v1.3.2 全局Promise链（完整串行化 - Architect修正版）
 * 
 * Pre-launch throttle机制（Architect要求）：
 * - 将整个scrape lifecycle（包括cleanup）包装到Promise链
 * - 确保下一个请求在前一个完全结束（包括cleanup）后才开始
 * - 防止并发请求在cleanup期间创建新chart
 */
let lastOperationPromise = Promise.resolve();

/**
 * 采集TradingView数据（核心逻辑）
 */
async function scrapeData(symbol, timeframe, chartId, duration = 15) {
  // 🔒 关键修复：在重连期间阻塞所有请求
  if (isReconnecting) {
    throw new Error('Service temporarily unavailable: TradingView client is reconnecting');
  }
  
  if (!clientInitialized || !tvClient) {
    throw new Error('TradingView client not initialized');
  }

  // 🚀 Plan B完整实现：包装整个scrape lifecycle到Promise链
  // 关键：lastOperationPromise在整个操作（包括cleanup）完成后才resolve
  return new Promise((outerResolve, outerReject) => {
    lastOperationPromise = lastOperationPromise
      .finally(async () => {
        console.log('[THROTTLE] ✅ 获得执行权限，开始500ms预检延迟');
        await new Promise(resolve => setTimeout(resolve, 500));
        console.log('[THROTTLE] ✅ 预检延迟完成，开始创建Chart');
        
        // 执行完整的scrape操作
        try {
          const result = await runScrapeOperation(symbol, timeframe, chartId, duration);
          outerResolve(result);
        } catch (error) {
          outerReject(error);
        }
      });
  });
}

/**
 * 🔒 执行单次scrape操作（完整lifecycle）
 * 这个函数包含chart创建、数据采集、cleanup的完整流程
 */
async function runScrapeOperation(symbol, timeframe, chartId, duration) {

  // 创建新的图表会话（复用已登录的client）
  const chart = new tvClient.Session.Chart();
  
  // 🔒 Session监控：追踪活跃Chart数量
  stats.activeCharts++;
  stats.maxConcurrentCharts = Math.max(stats.maxConcurrentCharts, stats.activeCharts);
  
  // ⚠️ 警告：如果活跃Chart过多，可能超过TradingView限制
  if (stats.activeCharts > 10) {
    console.warn(`[WARN] ⚠️ 活跃Chart数量过多: ${stats.activeCharts} (可能接近TradingView限制)`);
  }

  const collectedData = {
    symbol,
    timeframe,
    chartId,
    studies: [],
    error: null,
  };

  // 🔒 Study实例引用（必须在cleanup中显式删除）
  let studyInstance = null;

  // 🔒 确保cleanup只执行一次（防止重复调用）
  let cleanupCalled = false;
  
  /**
   * 🚀 v1.3.3 混合cleanup: 确认包监听 + 1.2s fallback（Architect设计）
   * 
   * 关键改进（v1.3.2 → v1.3.3）：
   * - v1.3.2: 盲等1800ms ❌
   * - v1.3.3: 监听删除确认包，收到后立即继续 ✅
   * - fallback: 1200ms（Architect建议，比1.8s更快）
   * 
   * 优势：
   * - 更快：平均~200-400ms（vs 1800ms盲等）
   * - 更可靠：基于实际确认而非时间估算
   * - 确定性：fallback确保Promise总会resolve
   */
  const cleanup = async () => {
    if (cleanupCalled) return;
    cleanupCalled = true;
    
    const cleanupStartTime = Date.now();
    
    // 🚀 调用Confirmation Manager等待删除确认
    // v1.3.3-opt: Study确认包(~80ms) + Chart固定延迟(200ms) = ~280ms总耗时
    await cleanupConfirmationManager.waitForCleanup(studyInstance, chart, 500);
    
    // 更新统计
    stats.activeCharts = Math.max(0, stats.activeCharts - 1);
    const elapsed = Date.now() - cleanupStartTime;
    console.log(`[CLEANUP] ✅ 清理完成（活跃Charts: ${stats.activeCharts}, 总耗时: ${elapsed}ms）`);
  };

  return new Promise(async (resolve, reject) => {
    // 设置超时保护
    const timeout = setTimeout(async () => {
      await cleanup();  // 等待cleanup完成
      reject(new Error(`采集超时（${duration + 10}秒）`));
    }, (duration + 10) * 1000);

    // 🔒 关键修复：监控tvClient状态变化
    const clientStateCheckInterval = setInterval(async () => {
      if (!clientInitialized || isReconnecting) {
        console.error('[ERROR] ⚠️ 检测到tvClient断开，立即终止Chart采集');
        clearInterval(clientStateCheckInterval);
        clearTimeout(timeout);
        await cleanup();  // 等待cleanup完成
        reject(new Error('TradingView client disconnected during data collection'));
      }
    }, 500);  // 每500ms检查一次

    // 错误处理
    chart.onError(async (...err) => {
      clearInterval(clientStateCheckInterval);
      clearTimeout(timeout);
      await cleanup();  // 等待cleanup完成
      console.error('[ERROR] Chart error:', ...err);
      collectedData.error = err.join(' ');
      reject(new Error(collectedData.error));
    });

    // 🔒 关键修复：在setMarket()之前设置onSymbolLoaded()监听器
    //    - 必须在触发事件前设置监听器，否则可能错过事件
    //    - 添加超时fallback：如果5秒内未触发，使用固定延迟（防止永久挂起）
    let symbolLoadedResolved = false;
    const symbolLoadedPromise = new Promise((resolveSymbol) => {
      chart.onSymbolLoaded(() => {
        if (!symbolLoadedResolved) {
          symbolLoadedResolved = true;
          console.log(`[INFO] 市场 "${chart.infos.description}" 加载成功`);
          resolveSymbol();  // ✅ 符号加载完成，WebSocket订阅已建立
        }
      });
      
      // 🔒 Fallback: 如果5秒内onSymbolLoaded未触发，视为失败
      //    - 并发情况下onSymbolLoaded延迟/失败说明TradingView拒绝订阅
      //    - 必须abort防止在未初始化Chart上创建Study
      setTimeout(async () => {
        if (!symbolLoadedResolved) {
          symbolLoadedResolved = true;
          clearInterval(clientStateCheckInterval);
          clearTimeout(timeout);
          await cleanup();  // 等待cleanup完成
          console.error(`[ERROR] ⚠️ onSymbolLoaded未在5秒内触发，Chart初始化失败`);
          reject(new Error('Symbol load timeout: chart.setMarket() handshake failed'));
        }
      }, 5000);
    });

    // 设置市场和时间框架（触发onSymbolLoaded事件）
    chart.setMarket(symbol, {
      timeframe: timeframe,
      range: 2,
      session: "extended",
    });

    // 🔥 等待符号加载后，再加载私有指标并创建Study
    (async () => {
      try {
        // 🔥 使用缓存获取指标实例
        const indicatorInstance = await getCachedIndicatorInstance();
        
        if (!indicatorInstance) {
          console.warn('[WARN] 无法获取指标实例');
          setTimeout(async () => {
            clearTimeout(timeout);
            clearInterval(clientStateCheckInterval);
            await cleanup();  // 等待cleanup完成
            resolve(collectedData);
          }, duration * 1000);
          return;
        }
        
        // ✅ 等待符号加载完成（WebSocket订阅已建立）
        console.log(`[INFO] 等待符号加载完成...`);
        await symbolLoadedPromise;
        console.log(`[INFO] ✅ 符号已加载，开始创建Study`);
        
        // 创建Study对象（此时WebSocket订阅已就绪）
        const study = new chart.Study(indicatorInstance);
        stats.studiesCreated++;
        stats.sessionStudiesCreated++;  // 📊 Session统计
        const sessionLeak = stats.sessionStudiesCreated - stats.sessionStudiesDeleted;
        console.log(`[INFO] ✅ Study实例已创建 (总创建: ${stats.studiesCreated}, Session泄漏: ${sessionLeak})`);
        
        // ✅ 保存Study实例引用（用于cleanup删除）
        studyInstance = study;

        // 🔒 数据收集状态追踪
        let dataCollected = false;
        let updateCount = 0;

        study.onReady(() => {
          console.log(`[INFO] 指标 "@TDindicator ABAD" 已就绪`);
        });

        study.onUpdate(() => {
          updateCount++;
          const elapsed = ((Date.now() - stats.lastRequestTime) / 1000).toFixed(2);
          console.log(`[DEBUG] study.onUpdate() 触发 (第${updateCount}次, ${elapsed}秒后)`);
          
          if (!study.periods || study.periods.length === 0) {
            console.log(`[WARN] study.periods 为空或长度为0`);
            return;
          }

          // 🔒 关键修复：study.periods是倒序（从新到旧），索引0是最新数据！
          const latestPeriod = study.periods[0];  // ✅ 取索引0（最新）
          if (!latestPeriod) {
            console.log(`[WARN] latestPeriod 为空`);
            return;
          }

          const plots = [];
          
          Object.keys(latestPeriod).forEach(key => {
            if (key !== '$time' && !key.endsWith('_colorer')) {
              plots.push({
                name: key,
                value: latestPeriod[key]
              });
            }
          });

          if (plots.length > 0) {
            collectedData.studies = [{
              name: '@TDindicator ABAD',
              plots: plots,
            }];
            dataCollected = true;
            console.log(`[INFO] ✅ 采集成功: ${plots.length} 个指标`);
          } else {
            console.log(`[WARN] plots 数组为空，跳过此次更新`);
          }
        });

          // 🔄 智能等待：检查数据是否已收集
          const checkInterval = setInterval(async () => {
            // 🔒 检查tvClient状态
            if (!clientInitialized || isReconnecting) {
              console.error('[ERROR] ⚠️ 检测到tvClient断开，立即终止等待');
              clearInterval(checkInterval);
              clearInterval(clientStateCheckInterval);
              clearTimeout(timeout);
              await cleanup();  // 等待cleanup完成
              reject(new Error('TradingView client disconnected during data collection'));
              return;
            }

            if (dataCollected) {
              console.log(`[INFO] 数据已收集，提前结束等待`);
              clearInterval(checkInterval);
              clearInterval(clientStateCheckInterval);
              clearTimeout(timeout);
              await cleanup();  // 等待cleanup完成
              resolve(collectedData);
            }
          }, 1000);  // 每秒检查一次

          // 等待数据收集（最长等待时间）
          setTimeout(async () => {
            clearInterval(checkInterval);
            clearInterval(clientStateCheckInterval);
            clearTimeout(timeout);
            
            if (dataCollected) {
              console.log(`[INFO] 数据收集完成（用时${duration}秒）`);
            } else {
              console.warn(`[WARN] ⚠️ 等待${duration}秒后未收集到数据！`);
              console.warn(`[WARN] onUpdate()触发次数: ${updateCount}`);
              console.warn(`[WARN] study.periods长度: ${study.periods ? study.periods.length : 'undefined'}`);
              console.warn(`[WARN] tvClient状态: initialized=${clientInitialized}, reconnecting=${isReconnecting}`);
            }
            
            await cleanup();  // 等待cleanup完成
            resolve(collectedData);
          }, duration * 1000);

        } catch (error) {
          clearTimeout(timeout);
          clearInterval(clientStateCheckInterval);
          await cleanup();  // 等待cleanup完成
          reject(error);
        }
      })();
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
    
    // 🚨 Plan A: 降低阈值到20，更早触发reset（原50太晚）
    const activeStudies = stats.studiesCreated - stats.studiesDeleted;
    if (activeStudies > 20) {
      console.warn(`[WARN] 🔥 检测到Study泄漏 (活跃: ${activeStudies})，立即触发强制重置...`);
      console.warn(`[WARN] Plan A防护：阈值从50降至20，防止TradingView限制`);
      await handleClientDisconnect();
      // 重置统计
      stats.studiesCreated = 0;
      stats.studiesDeleted = 0;
      stats.activeCharts = 0;
      console.log('[RESET] ✅ 自动重置完成，继续采集');
    }

    // 🚀 直接采集（库支持并发 - 连接多路复用）
    // 每个Chart有独立的cs_ID，Client的onmessage会正确分发数据
    const data = await scrapeData(symbol, timeframe, chartId, duration || 15);

    // 🔄 扁平化数据：将 studies[0].plots 数组转换为字典
    const flatData = {
      symbol: data.symbol,
      timeframe: data.timeframe,
      chartId: data.chartId,
      error: data.error
    };
    
    if (data.studies && data.studies.length > 0 && data.studies[0].plots) {
      data.studies[0].plots.forEach(plot => {
        flatData[plot.name] = plot.value;
      });
    }

    stats.successfulRequests++;
    res.json({
      success: true,
      data: flatData  // 返回扁平化的数据
    });

  } catch (error) {
    stats.failedRequests++;
    stats.lastError = {
      message: error.message,
      timestamp: new Date()
    };

    console.error('[ERROR] 采集失败:', error);
    
    // 🚨 Plan A: 检测"maximum studies"错误，立即触发reset
    if (error.message && error.message.toLowerCase().includes('maximum number of studies')) {
      console.error('[ERROR] 🔥 检测到TradingView Study限制错误！');
      console.error(`[ERROR] 本地计数: 创建=${stats.studiesCreated}, 删除=${stats.studiesDeleted}, 活跃=${stats.studiesCreated - stats.studiesDeleted}`);
      console.error('[ERROR] 服务器端Study累积过多，立即触发完全重置...');
      
      // 不等待，立即触发重连
      handleClientDisconnect();
      
      return res.status(503).json({
        success: false,
        error: 'TradingView study limit reached - service resetting',
        retryAfter: 10, // 建议10秒后重试（给reset时间）
        details: 'Maximum studies per chart exceeded. System is clearing all resources.'
      });
    }
    
    // 🔒 关键修复：重连期间返回503，让客户端知道需要重试
    if (error.message.includes('temporarily unavailable') || error.message.includes('reconnecting')) {
      return res.status(503).json({
        success: false,
        error: 'Service temporarily unavailable during reconnection',
        retryAfter: 5 // 建议5秒后重试
      });
    }
    
    // 检测Session相关错误，触发重连
    const sessionErrors = ['not initialized', 'session', 'unauthorized', 'authentication', 'invalid symbol'];
    const isSessionError = sessionErrors.some(keyword => 
      error.message.toLowerCase().includes(keyword)
    );
    
    if (isSessionError && !isReconnecting) {
      console.error('[ERROR] 检测到Session错误，触发自动重连');
      handleClientDisconnect();
    }
    
    res.status(500).json({
      success: false,
      error: error.message
    });
  }
});

/**
 * POST /reset - 强制重置TradingView连接（清理所有残留资源）
 */
app.post('/reset', async (req, res) => {
  try {
    console.log('[RESET] 🔄 收到强制重置请求，清理所有资源...');
    
    // 强制重连，清空所有Study和Chart
    await handleClientDisconnect();
    
    res.json({
      success: true,
      message: 'TradingView连接已重置，所有残留资源已清理',
      stats: {
        studiesCleared: stats.studiesCreated - stats.studiesDeleted,
        chartsCleared: stats.activeCharts
      }
    });
    
    // 重置统计计数器
    stats.studiesCreated = 0;
    stats.studiesDeleted = 0;
    stats.activeCharts = 0;
    
    console.log('[RESET] ✅ 资源清理完成，统计计数器已重置');
  } catch (error) {
    console.error('[RESET] ❌ 重置失败:', error);
    res.status(500).json({
      success: false,
      error: error.message
    });
  }
});

/**
 * GET /health - 健康检查端点
 */
// 🔥 生产环境日志查询端点
app.get('/logs', (req, res) => {
  const { level = 'ALL', search = '', lines = '500' } = req.query;
  const maxLines = Math.min(parseInt(lines) || 500, 1000);
  
  let filteredLogs = [...memoryLogs];
  
  // 过滤级别
  if (level !== 'ALL') {
    filteredLogs = filteredLogs.filter(log => log.level === level);
  }
  
  // 搜索关键词
  if (search) {
    const searchLower = search.toLowerCase();
    filteredLogs = filteredLogs.filter(log => 
      log.message.toLowerCase().includes(searchLower)
    );
  }
  
  // 限制数量（返回最新的N条）
  const result = filteredLogs.slice(-maxLines);
  
  res.json({
    total: memoryLogs.length,
    filtered: filteredLogs.length,
    returned: result.length,
    logs: result
  });
});

app.get('/health', (req, res) => {
  const uptime = Math.floor((new Date() - stats.startTime) / 1000);
  const successRate = stats.totalRequests > 0 
    ? (stats.successfulRequests / stats.totalRequests * 100).toFixed(2)
    : 0;
  
  const activeStudies = stats.studiesCreated - stats.studiesDeleted;
  
  // 🚨 检测Study泄漏警告
  let warning = null;
  if (activeStudies > 10) {
    warning = `检测到Study泄漏！活跃Study数: ${activeStudies}，建议调用 POST /reset 清理资源`;
  }

  res.json({
    status: clientInitialized ? 'healthy' : (isReconnecting ? 'reconnecting' : 'unhealthy'),
    initialized: clientInitialized,
    initializationError: initializationError,
    uptime: `${uptime}秒`,
    warning: warning,  // 🚨 泄漏警告
    reconnect: {
      isReconnecting: isReconnecting,
      reconnectAttempts: reconnectAttempts,
      totalReconnects: stats.reconnectCount,
      lastDisconnectTime: lastDisconnectTime,
      lastReconnectTime: lastReconnectTime
    },
    stats: {
      totalRequests: stats.totalRequests,
      successfulRequests: stats.successfulRequests,
      failedRequests: stats.failedRequests,
      successRate: `${successRate}%`,
      lastRequestTime: stats.lastRequestTime,
      lastError: stats.lastError,
      activeCharts: stats.activeCharts,  // 🔒 当前活跃Chart数量（session监控）
      maxConcurrentCharts: stats.maxConcurrentCharts,  // 🔒 历史最大并发Chart数
      studiesCreated: stats.studiesCreated,  // 🔒 累计创建的Study数量
      studiesDeleted: stats.studiesDeleted,  // 🔒 累计删除的Study数量
      activeStudies: activeStudies  // 🔒 当前活跃Study数量
    },
    timestamp: new Date().toISOString()
  });
});

/**
 * GET /diagnose - Session诊断工具
 * 
 * 检测：
 * 1. Session是否有效
 * 2. 私有指标访问权限
 * 3. Chart/Study创建能力
 */
app.get('/diagnose', async (req, res) => {
  console.log('[DIAGNOSE] 🔍 开始Session诊断...');
  
  const diagnosticResult = {
    timestamp: new Date().toISOString(),
    tests: [],
    summary: {
      passed: 0,
      failed: 0,
      warnings: 0
    },
    recommendation: ''
  };
  
  // 测试1：检查环境变量
  const test1 = {
    name: 'Environment Variables',
    status: 'unknown',
    details: {}
  };
  
  const sessionId = process.env.TRADINGVIEW_SESSION_ID;
  const signature = process.env.TRADINGVIEW_SESSIONID_SIGN;
  
  if (!sessionId) {
    test1.status = 'failed';
    test1.details.error = 'TRADINGVIEW_SESSION_ID not configured';
    diagnosticResult.summary.failed++;
  } else {
    test1.status = 'passed';
    test1.details.sessionIdLength = sessionId.length;
    test1.details.hasSignature = !!signature;
    diagnosticResult.summary.passed++;
  }
  
  diagnosticResult.tests.push(test1);
  
  // 测试2：检查TradingView Client状态
  const test2 = {
    name: 'TradingView Client Initialization',
    status: 'unknown',
    details: {}
  };
  
  if (!clientInitialized) {
    test2.status = 'failed';
    test2.details.error = 'Client not initialized';
    test2.details.initializationError = initializationError;
    diagnosticResult.summary.failed++;
  } else if (!tvClient) {
    test2.status = 'failed';
    test2.details.error = 'Client object is null';
    diagnosticResult.summary.failed++;
  } else {
    test2.status = 'passed';
    test2.details.reconnecting = isReconnecting;
    test2.details.totalReconnects = stats.reconnectCount;
    diagnosticResult.summary.passed++;
  }
  
  diagnosticResult.tests.push(test2);
  
  // 测试3：检查私有指标访问权限
  const test3 = {
    name: 'Private Indicator Access',
    status: 'unknown',
    details: {}
  };
  
  if (clientInitialized && sessionId) {
    try {
      console.log('[DIAGNOSE] 🔍 测试私有指标访问...');
      const indicatorsList = await TradingView.getPrivateIndicators(sessionId);
      
      if (!indicatorsList || indicatorsList.length === 0) {
        test3.status = 'failed';
        test3.details.error = 'No private indicators found - Session may be invalid or expired';
        test3.details.hint = 'Please update TRADINGVIEW_SESSION_ID secret';
        diagnosticResult.summary.failed++;
      } else {
        test3.status = 'passed';
        test3.details.totalIndicators = indicatorsList.length;
        
        // 查找目标指标
        const targetIndicator = indicatorsList.find(ind => 
          ind.name && ind.name.includes(INDICATOR_NAME)
        );
        
        if (targetIndicator) {
          test3.details.targetIndicatorFound = true;
          test3.details.indicatorName = targetIndicator.name;
          test3.details.indicatorId = targetIndicator.id;
          diagnosticResult.summary.passed++;
        } else {
          test3.status = 'warning';
          test3.details.targetIndicatorFound = false;
          test3.details.error = `Target indicator "${INDICATOR_NAME}" not found in your account`;
          test3.details.hint = 'Check if you have access to this private indicator';
          diagnosticResult.summary.warnings++;
        }
      }
    } catch (error) {
      test3.status = 'failed';
      test3.details.error = error.message;
      test3.details.hint = 'Session is likely expired or invalid';
      diagnosticResult.summary.failed++;
    }
  } else {
    test3.status = 'skipped';
    test3.details.reason = 'Client not initialized or session ID missing';
  }
  
  diagnosticResult.tests.push(test3);
  
  // 测试4：检查Study泄漏
  const test4 = {
    name: 'Study Leak Detection',
    status: 'unknown',
    details: {}
  };
  
  const activeStudies = stats.studiesCreated - stats.studiesDeleted;
  test4.details.activeStudies = activeStudies;
  test4.details.studiesCreated = stats.studiesCreated;
  test4.details.studiesDeleted = stats.studiesDeleted;
  
  if (activeStudies === 0) {
    test4.status = 'passed';
    test4.details.message = 'No study leaks detected';
    diagnosticResult.summary.passed++;
  } else if (activeStudies <= 10) {
    test4.status = 'warning';
    test4.details.message = `${activeStudies} active studies detected (acceptable)`;
    diagnosticResult.summary.warnings++;
  } else {
    test4.status = 'failed';
    test4.details.error = `${activeStudies} active studies - Severe leak!`;
    test4.details.hint = 'Call POST /reset to clean up';
    diagnosticResult.summary.failed++;
  }
  
  diagnosticResult.tests.push(test4);
  
  // 测试5：实际采集测试（最关键）
  const test5 = {
    name: 'Live Chart/Study Data Flow',
    status: 'unknown',
    details: {},
    timings: {}
  };
  
  if (clientInitialized && tvClient && test3.status === 'passed') {
    try {
      console.log('[DIAGNOSE] 🔍 执行实际采集测试（NASDAQ:AAPL 15分钟）...');
      
      const testStartTime = Date.now();
      let symbolLoadedTime = null;
      let onReadyTime = null;
      let onUpdateTime = null;
      let onUpdateCount = 0;
      let websocketErrors = [];
      
      // 临时监听websocket错误
      const errorHandler = (...args) => {
        const errorStr = JSON.stringify(args);
        if (!errorStr.includes('chart_delete_session')) {
          websocketErrors.push({
            timestamp: new Date().toISOString(),
            args: args
          });
        }
      };
      
      if (tvClient && tvClient.onError) {
        tvClient.onError(errorHandler);
      }
      
      // 创建Chart（使用正确的API）
      const testChart = new tvClient.Session.Chart();
      test5.details.chartCreated = true;
      
      // 设置Symbol和Timeframe
      testChart.setMarket('NASDAQ:AAPL', { timeframe: '15' });
      
      // 等待Symbol加载
      await new Promise((resolve, reject) => {
        const timeout = setTimeout(() => {
          reject(new Error('Symbol加载超时（5秒）'));
        }, 5000);
        
        testChart.onSymbolLoaded(() => {
          symbolLoadedTime = Date.now() - testStartTime;
          clearTimeout(timeout);
          resolve();
        });
      });
      
      test5.timings.symbolLoaded = `${symbolLoadedTime}ms`;
      test5.details.symbolLoaded = true;
      
      // 获取指标metadata
      const indicatorMetadata = await getCachedIndicatorMetadata();
      const indicator = await indicatorMetadata.get(testChart);
      
      test5.details.indicatorCreated = true;
      
      // 创建Study（使用正确的API）
      const testStudy = new testChart.Study(indicator);
      
      test5.details.studyCreated = true;
      stats.studiesCreated++; // 临时增加计数
      stats.sessionStudiesCreated++;  // 📊 Session统计
      
      // 等待数据流（最关键）
      const dataReceived = await new Promise((resolve) => {
        const dataTimeout = setTimeout(() => {
          resolve(false); // 10秒后超时
        }, 10000);
        
        testStudy.onReady(() => {
          onReadyTime = Date.now() - testStartTime;
          console.log(`[DIAGNOSE] ✅ Study.onReady() 触发 (${onReadyTime}ms)`);
        });
        
        testStudy.onUpdate(() => {
          onUpdateCount++;
          if (onUpdateCount === 1) {
            onUpdateTime = Date.now() - testStartTime;
          }
          
          if (testStudy.periods && testStudy.periods.length > 0) {
            clearTimeout(dataTimeout);
            resolve(true);
          }
        });
      });
      
      test5.timings.onReady = onReadyTime ? `${onReadyTime}ms` : 'NOT TRIGGERED';
      test5.timings.firstOnUpdate = onUpdateTime ? `${onUpdateTime}ms` : 'NOT TRIGGERED';
      test5.details.onUpdateCount = onUpdateCount;
      test5.details.periodsLength = testStudy.periods ? testStudy.periods.length : 0;
      test5.details.websocketErrors = websocketErrors;
      
      // 清理
      try {
        testStudy.remove();
        stats.studiesDeleted++;
        stats.sessionStudiesDeleted++;  // 📊 Session统计
        testChart.delete();
      } catch (e) {
        console.warn('[DIAGNOSE] 清理失败:', e.message);
      }
      
      // 判断结果
      if (dataReceived && onUpdateCount > 0) {
        test5.status = 'passed';
        test5.details.message = 'Study successfully received data!';
        diagnosticResult.summary.passed++;
      } else if (onUpdateCount === 0) {
        test5.status = 'failed';
        test5.details.error = 'onUpdate() NEVER TRIGGERED - Session is likely EXPIRED or IP blocked';
        test5.details.hint = 'Update TRADINGVIEW_SESSION_ID and TRADINGVIEW_SESSIONID_SIGN secrets';
        diagnosticResult.summary.failed++;
      } else {
        test5.status = 'warning';
        test5.details.error = `onUpdate triggered ${onUpdateCount} times but no valid data`;
        diagnosticResult.summary.warnings++;
      }
      
    } catch (error) {
      test5.status = 'failed';
      test5.details.error = error.message;
      test5.details.stack = error.stack;
      diagnosticResult.summary.failed++;
    }
  } else {
    test5.status = 'skipped';
    test5.details.reason = 'Prerequisites not met (client not initialized or private indicator failed)';
  }
  
  diagnosticResult.tests.push(test5);
  
  // 生成建议
  if (diagnosticResult.summary.failed === 0 && diagnosticResult.summary.warnings === 0) {
    diagnosticResult.recommendation = '✅ All tests passed! Your TradingView session is healthy and data flow works.';
  } else if (test5.status === 'failed' && test5.details.error && test5.details.error.includes('NEVER TRIGGERED')) {
    diagnosticResult.recommendation = '🚨 CRITICAL: onUpdate() never triggered - Session cookies are EXPIRED or INVALID. Update TRADINGVIEW_SESSION_ID and TRADINGVIEW_SESSIONID_SIGN secrets immediately, then restart the service.';
  } else if (test3.status === 'failed') {
    diagnosticResult.recommendation = '🚨 Session is INVALID or EXPIRED. Please update TRADINGVIEW_SESSION_ID, TRADINGVIEW_SESSIONID_SIGN secrets and restart the service.';
  } else if (test4.status === 'failed') {
    diagnosticResult.recommendation = '⚠️ Study leak detected. Call POST /reset to clean up resources.';
  } else {
    diagnosticResult.recommendation = '⚠️ Some issues detected. Check test details above.';
  }
  
  console.log('[DIAGNOSE] ✅ 诊断完成');
  console.log(`[DIAGNOSE] 结果: ${diagnosticResult.summary.passed} passed, ${diagnosticResult.summary.failed} failed, ${diagnosticResult.summary.warnings} warnings`);
  
  res.json(diagnosticResult);
});

/**
 * GET / - 服务信息
 */
app.get('/', (req, res) => {
  res.json({
    service: 'TradingView数据采集微服务',
    version: '1.3.3',
    status: clientInitialized ? 'running' : 'initializing',
    endpoints: {
      scrape: 'POST /scrape - 采集指标数据',
      health: 'GET /health - 健康检查（含泄漏检测）',
      diagnose: 'GET /diagnose - Session诊断工具（检测认证和权限问题）',
      reset: 'POST /reset - 强制重置连接（清理所有残留资源）'
    },
    features: [
      '零冷启动（session复用）',
      '串行采集（Promise链完全串行化）',
      '混合cleanup（确认包监听 + 1.2s fallback，Architect设计）',
      '更快cleanup（~200-400ms vs 1.8s盲等）',
      '自动重连（session断线恢复）',
      'maximum studies错误自动重置'
    ]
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
