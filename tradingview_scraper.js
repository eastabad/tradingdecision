#!/usr/bin/env node
/**
 * TradingView Data Scraper - 支持 invite-only 指标
 * 使用 @mathieuc/tradingview 库
 * 
 * 参考官方示例：
 * - https://github.com/Mathieu2301/TradingView-API/blob/main/examples/AllPrivateIndicators.js
 * - https://github.com/Mathieu2301/TradingView-API/issues/15
 */

const TradingView = require('@mathieuc/tradingview');

// 从命令行参数获取配置
const args = process.argv.slice(2);
const config = {
  sessionid: process.env.TRADINGVIEW_SESSION_ID || args[0],
  signature: process.env.TRADINGVIEW_SESSIONID_SIGN || '',
  symbol: args[1] || 'BINANCE:BTCUSDT',
  timeframe: args[2] || '60',  // 默认1小时
  chartId: args[3] || null,
  duration: parseInt(args[4]) || 30,
  indicatorFilter: args[5] || '',  // 指标名称过滤器（可选）
};

console.error(`[INFO] 配置:`, JSON.stringify({
  symbol: config.symbol,
  timeframe: config.timeframe,
  chartId: config.chartId,
  duration: config.duration,
  indicatorFilter: config.indicatorFilter || '(所有指标)'
}, null, 2));

// 主函数
async function scrapeData() {
  // 设置全局超时保护（duration + 10秒缓冲）
  const globalTimeout = setTimeout(() => {
    console.error(`[ERROR] 全局超时：脚本运行时间超过 ${config.duration + 10} 秒`);
    process.exit(1);
  }, (config.duration + 10) * 1000);
  
  try {
    // 创建客户端（使用 sessionid 和 signature）
    const clientConfig = {
      token: config.sessionid,
    };
    
    // 如果有 signature，添加到配置中
    if (config.signature) {
      clientConfig.signature = config.signature;
    }
    
    const client = new TradingView.Client(clientConfig);
    console.error(`[INFO] TradingView 客户端已创建`);

    // 创建图表会话
    const chart = new client.Session.Chart();
    
    console.error(`[INFO] 设置市场: ${config.symbol}, 时间框架: ${config.timeframe}, Session: extended (包含盘前盘后), 仅获取2根K线`);
    
    // 设置市场和时间框架
    chart.setMarket(config.symbol, {
      timeframe: config.timeframe,
      range: 2,  // 只获取2根K线（最新的两根）
      session: "extended",  // 使用extended session（包含盘前盘后交易时段）
    });

    // 存储所有数据
    const collectedData = {
      symbol: config.symbol,
      timeframe: config.timeframe,
      chartId: config.chartId,
      ohlcv: [],
      studies: [],
      error: null,
    };

    // 错误处理
    chart.onError((...err) => {
      console.error('[ERROR] Chart error:', ...err);
      collectedData.error = err.join(' ');
    });

    // 监听符号加载完成
    chart.onSymbolLoaded(() => {
      console.error(`[INFO] 市场 "${chart.infos.description}" 加载成功`);
    });
    
    // 监听图表数据更新（调试用）
    chart.onUpdate(() => {
      if (chart.periods && chart.periods.length > 0) {
        const lastPeriod = chart.periods[chart.periods.length - 1];
        const lastTime = new Date((lastPeriod.time || lastPeriod.$time) * 1000).toISOString();
        console.error(`[DEBUG] 图表数据已更新: ${chart.periods.length} 个周期, 最新时间=${lastTime}`);
      }
    });

    // 不需要 OHLCV 数据，注释掉以提高性能
    // chart.onUpdate(() => {
    //   const periods = chart.periods;
    //   if (periods && periods.length > 0) {
    //     collectedData.ohlcv = periods.map(p => ({
    //       time: p.time,
    //       open: p.open,
    //       high: p.high,
    //       low: p.low,
    //       close: p.close,
    //       volume: p.volume,
    //     }));
    //     console.error(`[INFO] OHLCV 数据已更新: ${periods.length} 条K线`);
    //   }
    // });

    // 如果提供了 chartId，加载所有私有指标（invite-only 支持）
    if (config.chartId) {
      console.error(`[INFO] 正在加载用户的私有指标（支持 invite-only）...`);
      
      try {
        // 获取所有私有指标列表
        const indicatorsList = await TradingView.getPrivateIndicators(config.sessionid);
        
        if (!indicatorsList || indicatorsList.length === 0) {
          console.error(`[WARN] 未找到私有指标`);
        } else {
          console.error(`[INFO] 发现 ${indicatorsList.length} 个私有指标`);
          
          // 调试：打印第一个指标的所有属性
          if (indicatorsList.length > 0) {
            const firstIndic = indicatorsList[0];
            console.error(`[DEBUG] 指标对象示例属性: ${JSON.stringify(Object.keys(firstIndic))}`);
            console.error(`[DEBUG] 示例指标: name="${firstIndic.name}", id="${firstIndic.id || 'undefined'}", pineId="${firstIndic.pineId || 'undefined'}"`);
            
            // 调试：查找包含 Volatility 的指标并显示其 ID
            const volatilityIndicators = indicatorsList.filter(ind => 
              ind.name && ind.name.toLowerCase().includes('volatility')
            );
            if (volatilityIndicators.length > 0) {
              console.error(`[DEBUG] 找到 ${volatilityIndicators.length} 个包含 'volatility' 的指标:`);
              volatilityIndicators.slice(0, 3).forEach((ind, idx) => {
                console.error(`  ${idx + 1}. name="${ind.name}", id="${ind.id}"`);
              });
            }
          }
          
          // 如果提供了过滤器，则过滤指标列表
          let filteredList = indicatorsList;
          if (config.indicatorFilter) {
            const filterLower = config.indicatorFilter.toLowerCase();
            
            // 1. 优先通过 pine_id 精确匹配（格式：USER;xxxxxx, PUB;xxxxxx, 或 STD;xxxxxx）
            // 注意：ID 匹配区分大小写！
            let idMatches = indicatorsList.filter(indic => 
              indic.id && indic.id === config.indicatorFilter
            );
            
            if (idMatches.length > 0) {
              // 通过 ID 精确匹配到指标
              filteredList = idMatches;
              console.error(`[INFO] 通过 pine_id 精确匹配 ${filteredList.length} 个指标（ID="${config.indicatorFilter}"）`);
            } else {
              // 2. 尝试通过名称精确匹配
              let exactMatches = indicatorsList.filter(indic => 
                indic.name.toLowerCase() === filterLower
              );
              
              if (exactMatches.length > 0) {
                // 找到精确名称匹配
                filteredList = exactMatches;
                console.error(`[INFO] 通过名称精确匹配 ${filteredList.length} 个指标（"${config.indicatorFilter}"）`);
              } else {
                // 3. 使用子串匹配（兜底）
                filteredList = indicatorsList.filter(indic => 
                  indic.name.toLowerCase().includes(filterLower)
                );
                console.error(`[INFO] 通过名称子串匹配 ${filteredList.length} 个指标（包含 "${config.indicatorFilter}"）`);
                
                // 显示所有匹配到的指标名称和 ID（方便用户精确选择）
                if (filteredList.length > 0) {
                  console.error(`[INFO] 匹配到的指标列表:`);
                  filteredList.forEach((indic, idx) => {
                    console.error(`  ${idx + 1}. 名称: "${indic.name}"`);
                    console.error(`      ID: ${indic.id || 'N/A'}`);
                  });
                }
              }
            }
            
            if (filteredList.length === 0) {
              console.error(`[WARN] 未找到匹配的指标，将不加载任何指标`);
            }
          }
          
          // 存储已加载的指标 Study 对象
          const loadedStudies = [];
          
          // 🔒 数据收集状态追踪
          let dataCollected = false;
          let updateCount = 0;
          
          // 遍历过滤后的私有指标（添加超时保护）
          for (const indicMeta of filteredList) {
            try {
              console.error(`[INFO] 正在加载指标: ${indicMeta.name}`);
              
              // 添加单个指标加载的超时保护（10秒）
              const indicatorLoadPromise = indicMeta.get();
              const timeoutPromise = new Promise((_, reject) => 
                setTimeout(() => reject(new Error('指标加载超时')), 10000)
              );
              
              // 获取指标实例（带超时）
              const privateIndic = await Promise.race([indicatorLoadPromise, timeoutPromise]);
              
              // 创建 Study 实例
              const study = new chart.Study(privateIndic);
              
              // 保存到列表中，等待数据收集完成后读取
              loadedStudies.push({
                study: study,
                name: indicMeta.name,
                id: indicMeta.id
              });
              
              study.onReady(() => {
                console.error(`[INFO] 指标 "${indicMeta.name}" 已就绪`);
              });
              
              // 🔒 智能等待：监听study更新，检测数据是否已收集
              study.onUpdate(() => {
                updateCount++;
                console.error(`[DEBUG] study.onUpdate() 触发 (第${updateCount}次)`);
                
                if (study.periods && study.periods.length > 0) {
                  const latestPeriod = study.periods[0];
                  if (latestPeriod) {
                    const plotKeys = Object.keys(latestPeriod).filter(key => 
                      key !== 'time' && key !== '$time' && !key.endsWith('_colorer')
                    );
                    
                    if (plotKeys.length > 0) {
                      dataCollected = true;
                      console.error(`[INFO] ✅ 检测到数据已收集: ${plotKeys.length} 个指标`);
                    }
                  }
                }
              });
              
            } catch (err) {
              console.error(`[WARN] 无法加载指标 ${indicMeta.name}: ${err.message}`);
            }
          }
          
          // 保存 loadedStudies 到外层作用域，等待数据收集后使用
          collectedData.loadedStudies = loadedStudies;
          collectedData.dataCollected = dataCollected;
        }
      } catch (err) {
        console.error(`[WARN] 获取私有指标失败: ${err.message}`);
        console.error(`[INFO] 将继续获取基础 OHLCV 数据`);
      }
    } else {
      console.error(`[INFO] 未提供 chartId，将仅收集 OHLCV 数据`);
    }

    // 🔄 智能等待：检查数据是否已收集，避免傻等
    console.error(`[INFO] 收集数据中，最长等待 ${config.duration} 秒（数据收集完成后会提前结束）...`);
    
    const startTime = Date.now();
    const checkInterval = 500; // 每500ms检查一次
    let dataCollected = collectedData.dataCollected || false;
    
    await new Promise(resolve => {
      const intervalId = setInterval(() => {
        const elapsed = (Date.now() - startTime) / 1000;
        
        // 检查数据是否已收集
        if (collectedData.dataCollected) {
          dataCollected = true;
          console.error(`[INFO] ✅ 数据已收集，提前结束等待（用时${elapsed.toFixed(2)}秒）`);
          clearInterval(intervalId);
          resolve();
          return;
        }
        
        // 检查是否超时
        if (elapsed >= config.duration) {
          console.error(`[WARN] ⚠️ 等待${config.duration}秒后未收集到数据`);
          clearInterval(intervalId);
          resolve();
        }
      }, checkInterval);
    });

    // 等待完成后，读取所有指标的最新值
    if (collectedData.loadedStudies && collectedData.loadedStudies.length > 0) {
      console.error(`[INFO] 正在读取所有指标的最新值...`);
      
      for (const {study, name, id} of collectedData.loadedStudies) {
        try {
          if (study.periods && study.periods.length > 0) {
            // study.periods 是倒序排列（从新到旧）！
            // 索引0是最新的数据，最后一个索引是最旧的数据
            const latestPeriod = study.periods[0];  // ✅ 取索引0（最新）
            
            console.error(`[DEBUG] 指标 "${name}" 共${study.periods.length}个period, 最新时间戳: ${new Date((latestPeriod.$time || latestPeriod.time) * 1000).toISOString()}`);
            
            // 调试：打印 period 的所有键
            const allKeys = Object.keys(latestPeriod);
            console.error(`[DEBUG] period 所有键 (${allKeys.length}个):`, JSON.stringify(allKeys));
            
            // 提取所有 plot 键（排除时间和 colorer 字段）
            const plotKeys = Object.keys(latestPeriod).filter(key => {
              if (key === 'time' || key === '$time') return false;
              if (key.endsWith('_colorer') || key === 'Background_Color') return false;
              return true;
            });
            
            console.error(`[DEBUG] 过滤后的 plot 键 (${plotKeys.length}个):`, JSON.stringify(plotKeys));
            
            // 已设置只获取2根K线，直接使用
            const recentPeriods = study.periods.slice(0, 2);
            console.error(`[INFO] 获取到${study.periods.length}根K线，使用最近${recentPeriods.length}根`);
            
            // 显示最近2根K线的数据
            console.error(`[DEBUG] 最近2根K线:`);
            for (let i = 0; i < recentPeriods.length; i++) {
              const p = recentPeriods[i];
              const time = new Date((p.$time || p.time) * 1000).toISOString();
              console.error(`  [${i}] vol_stop=${p['volatility_stop']?.toFixed(2)}, prev_monthly=${p['Previous_Monthly_POC']}, TSI=${p['TSI']?.toFixed(2)}, time=${time}`);
            }
            
            // 默认使用最新的一根（索引0）
            const selectedPeriod = latestPeriod;
            console.error(`[INFO] 使用最新K线 (索引0)`);
            
            // 读取每个 plot 的值
            const plots = plotKeys.map(plotKey => {
              const value = selectedPeriod[plotKey];
              const isValid = value !== null && value !== undefined && Math.abs(value) < 1e+99;
              
              return {
                name: plotKey,
                time: selectedPeriod.$time || selectedPeriod.time,
                value: isValid ? value : null
              };
            });
            
            collectedData.studies.push({
              name: name,
              id: id,
              plots: plots,
              // strategyReport 字段太大（可能超过 64KB），已移除
            });
            
            console.error(`[INFO] 指标 "${name}": ${plots.length} 个plot线, 时间=${new Date((selectedPeriod.$time || selectedPeriod.time) * 1000).toISOString()}`);
          } else {
            console.error(`[WARN] 指标 "${name}" 没有 periods 数据`);
          }
        } catch (err) {
          console.error(`[WARN] 读取指标 "${name}" 数据失败: ${err.message}`);
        }
      }
      
      // 清理临时数据
      delete collectedData.loadedStudies;
    }

    // 输出收集的数据（紧凑 JSON 格式以减小大小）
    console.log(JSON.stringify(collectedData));
    
    console.error(`[INFO] 数据收集完成`);
    console.error(`[INFO] - OHLCV: ${collectedData.ohlcv.length} 条K线`);
    console.error(`[INFO] - 指标: ${collectedData.studies.length} 个`);

    // 清除全局超时
    clearTimeout(globalTimeout);
    
    // 关闭连接
    client.end();
    process.exit(0);

  } catch (error) {
    console.error(`[ERROR] ${error.message}`);
    console.error(error.stack);
    clearTimeout(globalTimeout);
    process.exit(1);
  }
}

// 检查必需参数
if (!config.sessionid || config.sessionid === 'unauthorized_user_token') {
  console.error('[ERROR] 缺少 TradingView sessionid');
  console.error('[INFO] 用法: node tradingview_scraper.js <sessionid> <symbol> <timeframe> <chartId> <duration>');
  console.error('[INFO] 或设置环境变量: TRADINGVIEW_SESSION_ID');
  process.exit(1);
}

// 运行
scrapeData();
