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
const https = require('https');

const app = express();
app.use(express.json());
app.use(require('cors')());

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

/**
 * 🚀 Cleanup Confirmation Manager（支持并发批量采集）
 * 
 * 功能：监听TradingView删除确认包，确保chart/study真正删除
 * 设计：支持多个cleanup同时运行，通过chart/study ID匹配确认包
 * Fallback：1500ms超时（Architect建议，考虑高负载情况）
 */
class CleanupConfirmationManager {
  #pendingCleanups = new Map();  // key: uniqueId, value: { chartId, studyId, studyConfirmed, chartConfirmed, resolve, timeout, startTime }
  #isInitialized = false;
  #onDataUnsubscribe = null;
  
  /**
   * 初始化管理器（支持reinitialization for client reconnects）
   * 
   * Architect要求：reconnect时重新注册onData监听器
   * - Unsubscribe旧listener
   * - 注册新listener到新client
   * - Reset state（timeout pending cleanups）
   */
  init(tvClient) {
    // 🔒 Architect critical fix: 支持reinitialization
    if (this.#isInitialized) {
      console.log('[CLEANUP_MGR] 🔄 Reconnect检测，重新初始化...');
      
      // Unsubscribe旧listener
      if (this.#onDataUnsubscribe) {
        try {
          this.#onDataUnsubscribe();
          console.log('[CLEANUP_MGR] ✅ 旧onData listener已unsubscribe');
        } catch (err) {
          console.warn('[CLEANUP_MGR] ⚠️ Unsubscribe失败:', err.message);
        }
      }
      
      // Timeout所有pending cleanups（旧client已断开）
      for (const [uniqueId, cleanup] of this.#pendingCleanups.entries()) {
        console.warn(`[CLEANUP_MGR] ⚠️ Reconnect导致cleanup timeout: ${uniqueId}`);
        this.#complete(uniqueId, 'timeout');
      }
    }
    
    this.#isInitialized = true;
    
    console.log('[CLEANUP_MGR] 📡 初始化cleanup确认管理器（并发模式）');
    console.log('[CLEANUP_MGR] ℹ️  删除确认通过tvClient.onData (study_deleted包)');
    
    // onData监听器 - 处理study_deleted/chart_deleted确认包（Architect要求）
    this.#onDataUnsubscribe = tvClient.onData((packet) => {
      // 只处理study_deleted和chart_deleted包（忽略其他packets以保持日志清洁）
      if (!packet || !packet.m) return;
      
      // 🚀 处理Study删除确认包（Architect要求：FIFO匹配，避免并发错误）
      if (packet && packet.m === 'study_deleted' && packet.p && packet.p.length >= 2) {
        const chartId = packet.p[0];  // cs_xxx
        const studyId = packet.p[1];  // st_xxx
        console.log(`[TVDATA] ✅ Study删除确认: chart=${chartId}, study=${studyId}`);
        
        // 🔒 Architect critical fix: FIFO匹配策略
        // 1. 优先匹配真实ID（strict match）
        // 2. 否则匹配第一个unknown cleanup（FIFO）
        // 3. 匹配后立即更新真实ID
        let matched = false;
        
        // Pass 1: 尝试strict match（真实ID相同）
        for (const [uniqueId, cleanup] of this.#pendingCleanups.entries()) {
          if ((cleanup.chartId === chartId && chartId !== 'unknown') || 
              (cleanup.studyId === studyId && studyId !== 'unknown')) {
            cleanup.studyConfirmed = true;
            this.#checkComplete(uniqueId);
            matched = true;
            console.log(`[TVDATA] 📊 Study确认已标记(strict): ${uniqueId}`);
            break;
          }
        }
        
        // Pass 2: 如果没有strict match，匹配第一个unknown（FIFO）
        if (!matched) {
          for (const [uniqueId, cleanup] of this.#pendingCleanups.entries()) {
            if (cleanup.chartId === 'unknown') {
              // 更新真实ID
              cleanup.chartId = chartId;
              cleanup.studyId = studyId;
              console.log(`[TVDATA] 🔄 FIFO匹配并更新真实ID: chart=${chartId}, study=${studyId}`);
              
              cleanup.studyConfirmed = true;
              this.#checkComplete(uniqueId);
              matched = true;
              console.log(`[TVDATA] 📊 Study确认已标记(FIFO): ${uniqueId}`);
              break;  // FIFO: 只匹配第一个
            }
          }
        }
        
        if (!matched) {
          console.warn(`[TVDATA] ⚠️ Study确认无法匹配pending cleanup (chart=${chartId})`);
        }
      }
      
      // 🚀 处理Chart删除确认包（Architect要求：FIFO匹配）
      if (packet && packet.m === 'chart_deleted' && packet.p && packet.p.length >= 1) {
        const chartId = packet.p[0];  // cs_xxx
        console.log(`[TVDATA] ✅ Chart删除确认: chart=${chartId}`);
        
        // 🔒 Architect critical fix: FIFO匹配策略
        let matched = false;
        
        // Pass 1: 尝试strict match
        for (const [uniqueId, cleanup] of this.#pendingCleanups.entries()) {
          if (cleanup.chartId === chartId && chartId !== 'unknown') {
            cleanup.chartConfirmed = true;
            this.#checkComplete(uniqueId);
            matched = true;
            console.log(`[TVDATA] 📊 Chart确认已标记(strict): ${uniqueId}`);
            break;
          }
        }
        
        // Pass 2: 如果没有strict match，匹配第一个unknown（FIFO）
        if (!matched) {
          for (const [uniqueId, cleanup] of this.#pendingCleanups.entries()) {
            if (cleanup.chartId === 'unknown') {
              cleanup.chartId = chartId;
              console.log(`[TVDATA] 🔄 FIFO匹配并更新chartId: ${chartId}`);
              
              cleanup.chartConfirmed = true;
              this.#checkComplete(uniqueId);
              matched = true;
              console.log(`[TVDATA] 📊 Chart确认已标记(FIFO): ${uniqueId}`);
              break;
            }
          }
        }
        
        if (!matched) {
          console.warn(`[TVDATA] ⚠️ Chart确认无法匹配pending cleanup (chart=${chartId})`);
        }
      }
    });
  }
  
  /**
   * 处理来自onError的删除确认（由initializeTradingViewClient调用）
   * 
   * TradingView在删除chart/study后返回unknown_session_id错误
   * 这实际上是删除成功的确认信号
   * 
   * Error格式示例: ['unknown_symbol', { m: 'chart_delete_session', p: ['cs_xxx'] }]
   */
  handleCleanupConfirmation(errorArgs) {
    try {
      // 🔍 Debug: 查看error payload结构
      console.log('[CLEANUP_MGR] 🔍 Error args:', JSON.stringify(errorArgs));
      
      const errorStr = JSON.stringify(errorArgs);
      
      // 检查是否为chart删除确认
      if (errorStr.includes('unknown_session_id') && errorStr.includes('chart_delete_session')) {
        console.log('[CLEANUP_MGR] ✅ Chart删除确认收到（via onError）');
        
        // 🚀 尝试从error payload中提取chart ID
        let extractedChartId = null;
        if (errorArgs.length > 1 && errorArgs[1] && errorArgs[1].p && errorArgs[1].p[0]) {
          extractedChartId = errorArgs[1].p[0];
          console.log('[CLEANUP_MGR] 🔍 提取到Chart ID:', extractedChartId);
        }
        
        // 标记匹配的cleanup（如果能匹配ID）或所有pending cleanup
        let matched = false;
        for (const [uniqueId, cleanup] of this.#pendingCleanups.entries()) {
          if (!extractedChartId || cleanup.chartId === extractedChartId || cleanup.chartId === 'unknown') {
            cleanup.chartConfirmed = true;
            this.#checkComplete(uniqueId);
            matched = true;
          }
        }
        
        console.log('[CLEANUP_MGR] 📊 Chart确认匹配:', matched ? '成功' : '无pending cleanup');
        return true;  // 表示已处理
      }
      
      // 检查是否为study删除确认
      if (errorStr.includes('unknown_session_id') && errorStr.includes('study_delete_session')) {
        console.log('[CLEANUP_MGR] ✅ Study删除确认收到（via onError）');
        
        // 🚀 尝试从error payload中提取study ID
        let extractedStudyId = null;
        if (errorArgs.length > 1 && errorArgs[1] && errorArgs[1].p && errorArgs[1].p[0]) {
          extractedStudyId = errorArgs[1].p[0];
          console.log('[CLEANUP_MGR] 🔍 提取到Study ID:', extractedStudyId);
        }
        
        // 标记匹配的cleanup（如果能匹配ID）或所有pending cleanup
        let matched = false;
        for (const [uniqueId, cleanup] of this.#pendingCleanups.entries()) {
          if (!extractedStudyId || cleanup.studyId === extractedStudyId || cleanup.studyId === 'unknown') {
            cleanup.studyConfirmed = true;
            this.#checkComplete(uniqueId);
            matched = true;
          }
        }
        
        console.log('[CLEANUP_MGR] 📊 Study确认匹配:', matched ? '成功' : '无pending cleanup');
        return true;  // 表示已处理
      }
      
      return false;  // 未处理
    } catch (err) {
      console.warn('[CLEANUP_MGR] ⚠️ 确认包处理错误:', err.message);
      return false;
    }
  }
  
  /**
   * 处理Study删除确认包
   */
  #handleStudyConfirmation(studyId) {
    for (const [uniqueId, cleanup] of this.#pendingCleanups.entries()) {
      if (cleanup.studyId === studyId) {
        cleanup.studyConfirmed = true;
        const elapsed = ((Date.now() - cleanup.startTime) / 1000).toFixed(2);
        console.log(`[CLEANUP_MGR] ✅ Study删除确认收到 (${elapsed}s) - ${studyId}`);
        this.#checkComplete(uniqueId);
        break;
      }
    }
  }
  
  /**
   * 处理Chart删除确认包
   */
  #handleChartConfirmation(chartId) {
    for (const [uniqueId, cleanup] of this.#pendingCleanups.entries()) {
      if (cleanup.chartId === chartId) {
        cleanup.chartConfirmed = true;
        const elapsed = ((Date.now() - cleanup.startTime) / 1000).toFixed(2);
        console.log(`[CLEANUP_MGR] ✅ Chart删除确认收到 (${elapsed}s) - ${chartId}`);
        this.#checkComplete(uniqueId);
        break;
      }
    }
  }
  
  /**
   * 检查是否收到确认（Architect要求：OR逻辑，因为chart_deleted包不存在）
   */
  #checkComplete(uniqueId) {
    const cleanup = this.#pendingCleanups.get(uniqueId);
    if (!cleanup || cleanup.completed) return;
    
    // 🚀 Architect要求：只要Study或Chart任一确认就完成
    // 原因：runtime证据显示chart_deleted包从未到达，只等待study即可
    if (cleanup.studyConfirmed || cleanup.chartConfirmed) {
      this.#complete(uniqueId, 'confirmations_received');
    }
  }
  
  /**
   * 完成cleanup（确认收到或超时）
   */
  #complete(uniqueId, reason) {
    const cleanup = this.#pendingCleanups.get(uniqueId);
    if (!cleanup || cleanup.completed) return;
    
    cleanup.completed = true;
    clearTimeout(cleanup.timeout);
    
    const elapsed = ((Date.now() - cleanup.startTime) / 1000).toFixed(2);
    
    if (reason === 'confirmations_received') {
      console.log(`[CLEANUP_MGR] ✅ 删除完全确认 (耗时: ${elapsed}s)`);
    } else if (reason === 'timeout') {
      stats.cleanupTimeouts++;
      console.warn(`[CLEANUP_MGR] ⏱️ 确认超时，使用fallback (${elapsed}s)`);
      console.warn(`[CLEANUP_MGR]    Study: ${cleanup.studyConfirmed}, Chart: ${cleanup.chartConfirmed}`);
    }
    
    this.#pendingCleanups.delete(uniqueId);
    cleanup.resolve();
  }
  
  /**
   * 等待cleanup完成（确认包到达 或 fallback timeout）
   * 
   * 注：Cleanup自然顺序执行（await阻塞），避免并发冲突
   * 每个cleanup独立收到study_deleted确认包，无需stagger延迟
   */
  async waitForCleanup(studyInstance, chart, fallbackTimeout = 1500) {
    const uniqueId = `cleanup_${Date.now()}_${Math.random()}`;
    
    // 获取chart和study的ID（chart对象不暴露ID，初始为unknown）
    const chartId = chart?._chartSessionID || chart?.id || chart?.chartSessionID || 'unknown';
    const studyId = studyInstance?.id || studyInstance?._id || 'unknown';
    
    return new Promise((resolve) => {
      // 记录当前cleanup state
      const cleanup = {
        chartId,
        studyId,
        studyConfirmed: !studyInstance,  // 没有study时标记为已确认
        chartConfirmed: false,
        resolve,
        timeout: null,
        startTime: Date.now(),
        completed: false
      };
      
      this.#pendingCleanups.set(uniqueId, cleanup);
      
      // 设置fallback timeout（Architect建议1500ms考虑高负载）
      cleanup.timeout = setTimeout(() => {
        this.#complete(uniqueId, 'timeout');
      }, fallbackTimeout);
      
      console.log(`[CLEANUP_MGR] 🗑️ 开始cleanup (fallback: ${fallbackTimeout}ms, chartId: ${chartId})`);
      
      // 发送删除命令
      try {
        if (studyInstance && studyInstance.remove) {
          studyInstance.remove();
          stats.studiesDeleted++;
          console.log(`[CLEANUP_MGR]    Study删除命令已发送 (总删除: ${stats.studiesDeleted}, ID: ${studyId})`);
        }
      } catch (err) {
        console.warn(`[CLEANUP_MGR] ⚠️ Study删除警告: ${err.message}`);
        cleanup.studyConfirmed = true;
      }
      
      try {
        if (chart && chart.delete) {
          chart.delete();
          console.log(`[CLEANUP_MGR]    Chart删除命令已发送 (ID: ${chartId})`);
        }
      } catch (err) {
        console.warn(`[CLEANUP_MGR] ⚠️ Chart删除警告: ${err.message}`);
        cleanup.chartConfirmed = true;
      }
      
      // 检查是否可以立即完成
      this.#checkComplete(uniqueId);
    });
  }
}

// 全局单例
const cleanupConfirmationManager = new CleanupConfirmationManager();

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
  cleanupCount: 0,  // 🚀 Cleanup遥测：总次数
  cleanupTotalTime: 0,  // 🚀 Cleanup遥测：累计耗时(ms)
  cleanupAvgTime: 0,  // 🚀 Cleanup遥测：平均耗时(ms)
  cleanupTimeouts: 0  // 🚀 Cleanup遥测：超时fallback次数（Architect建议）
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

    const clientConfig = { token: sessionId };
    if (signature) {
      clientConfig.signature = signature;
    }

    tvClient = new TradingView.Client(clientConfig);
    
    // 🚀 初始化Cleanup Confirmation Manager（Architect要求）
    cleanupConfirmationManager.init(tvClient);
    console.log('[INFO] ✅ Cleanup Confirmation Manager已初始化');
    
    // 监听客户端错误和断开事件
    if (tvClient && tvClient.onError) {
      tvClient.onError((...args) => {
        // 🚀 首先尝试作为cleanup确认包处理（Architect要求）
        const isCleanupConfirmation = cleanupConfirmationManager.handleCleanupConfirmation(args);
        if (isCleanupConfirmation) {
          // 这是删除确认包，已被Manager处理
          return;
        }
        
        // 🔒 过滤预期的 chart delete 确认包（避免误报）- 保留作为fallback
        const errorStr = JSON.stringify(args);
        if (errorStr.includes('unknown_session_id') && errorStr.includes('chart_delete_session')) {
          console.log('[INFO] ✅ Chart delete确认包（正常，忽略，但Manager应该已处理）');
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
    
    if (isReconnect) {
      lastReconnectTime = new Date();
      stats.reconnectCount++;
      console.log('[INFO] 🔄 TradingView Session重连成功');
      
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
   * 🚀 Cleanup函数（Architect审核要求：监听确认包）
   * 
   * 关键修复：监听TradingView服务器删除确认包
   * - chart.delete()和study.remove()是同步void函数，只发送删除命令
   * - TradingView服务器需要200-800ms异步处理删除（高负载可能超过2s）
   * - 使用CleanupConfirmationManager监听确认包（fallback 1500ms）
   * - 支持并发批量采集（通过chart/study ID匹配确认包）
   * 
   * @returns {Promise<void>} 等待删除确认后resolve
   */
  const cleanup = async () => {
    if (cleanupCalled) return;
    cleanupCalled = true;
    
    const cleanupStartTime = Date.now();
    
    // 记录cleanup前的活跃Charts数量（Architect建议的防御性遥测）
    const chartsBeforeCleanup = stats.activeCharts;
    
    // 减少活跃Charts计数
    stats.activeCharts = Math.max(0, stats.activeCharts - 1);
    
    // 🚀 使用CleanupConfirmationManager等待删除确认
    // - 自动发送删除命令
    // - 监听确认包（study_deleted - chart_deleted基本不存在）
    // - fallback timeout: 1500ms（Architect要求：高负载场景的保守值）
    await cleanupConfirmationManager.waitForCleanup(studyInstance, chart, 1500);
    
    // 🚀 Cleanup遥测：记录统计
    const elapsedMs = Date.now() - cleanupStartTime;
    const elapsed = (elapsedMs / 1000).toFixed(2);
    stats.cleanupCount++;
    stats.cleanupTotalTime += elapsedMs;
    stats.cleanupAvgTime = Math.round(stats.cleanupTotalTime / stats.cleanupCount);
    
    // Architect建议的防御性遥测：记录cleanup前后的Charts数量
    console.log(`[CLEANUP] ✅ Cleanup完成 (耗时: ${elapsed}s, 平均: ${stats.cleanupAvgTime}ms, Charts前: ${chartsBeforeCleanup} → 后: ${stats.activeCharts})`);
  };

  return new Promise((resolve, reject) => {
    // 设置超时保护
    const timeout = setTimeout(async () => {
      await cleanup();
      reject(new Error(`采集超时（${duration + 10}秒）`));
    }, (duration + 10) * 1000);

    // 🔒 关键修复：监控tvClient状态变化
    const clientStateCheckInterval = setInterval(async () => {
      if (!clientInitialized || isReconnecting) {
        console.error('[ERROR] ⚠️ 检测到tvClient断开，立即终止Chart采集');
        clearInterval(clientStateCheckInterval);
        clearTimeout(timeout);
        await cleanup();
        reject(new Error('TradingView client disconnected during data collection'));
      }
    }, 500);  // 每500ms检查一次

    // 错误处理
    chart.onError(async (...err) => {
      // 🔍 Debug: 捕获chart.onError的所有事件
      console.log('[CHART_ERROR] 🔍 收到chart error:', JSON.stringify(err));
      console.log('[CHART_ERROR] 🔍 Error类型:', err.map(e => typeof e));
      
      // 🚀 检查是否为删除确认包（Architect建议）
      const errorStr = JSON.stringify(err);
      if (errorStr.includes('unknown_session_id') && errorStr.includes('chart_delete_session')) {
        console.log('[CHART_ERROR] ✅ 这是chart删除确认包，不是真正的错误！');
        // TODO: 调用cleanupConfirmationManager.handleCleanupConfirmation(err)
        return;  // 不触发cleanup和reject
      }
      
      // 真正的错误：cleanup并reject
      clearInterval(clientStateCheckInterval);
      clearTimeout(timeout);
      await cleanup();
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
          await cleanup();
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
            await cleanup();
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
        console.log(`[INFO] ✅ Study实例已创建 (总创建: ${stats.studiesCreated}, 活跃: ${stats.studiesCreated - stats.studiesDeleted})`);
        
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
              await cleanup();
              reject(new Error('TradingView client disconnected during data collection'));
              return;
            }

            if (dataCollected) {
              console.log(`[INFO] 数据已收集，提前结束等待`);
              clearInterval(checkInterval);
              clearInterval(clientStateCheckInterval);
              clearTimeout(timeout);
              await cleanup();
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
            
            await cleanup();
            resolve(collectedData);
          }, duration * 1000);

        } catch (error) {
          clearTimeout(timeout);
          clearInterval(clientStateCheckInterval);
          await cleanup();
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
 * GET /health - 健康检查端点
 */
app.get('/health', (req, res) => {
  const uptime = Math.floor((new Date() - stats.startTime) / 1000);
  const successRate = stats.totalRequests > 0 
    ? (stats.successfulRequests / stats.totalRequests * 100).toFixed(2)
    : 0;

  res.json({
    status: clientInitialized ? 'healthy' : (isReconnecting ? 'reconnecting' : 'unhealthy'),
    initialized: clientInitialized,
    initializationError: initializationError,
    uptime: `${uptime}秒`,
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
      activeStudies: stats.studiesCreated - stats.studiesDeleted  // 🔒 当前活跃Study数量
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
