#!/usr/bin/env node
/**
 * 测试：同一个TradingView Client的多个Chart实例是否可以并发运行
 * 
 * 测试场景：
 * - Chart 1: AAPL 15分钟
 * - Chart 2: AAPL 60分钟
 * - 同时启动，看是否会数据混淆
 */

const TradingView = require('@mathieuc/tradingview');

async function testConcurrentCharts() {
  console.log('🧪 测试：并发采集两个时间框架');
  console.log('=' .repeat(80));
  
  // 创建唯一的Client
  const client = new TradingView.Client({
    sessionid: process.env.TRADINGVIEW_SESSION_ID,
    signature: process.env.TRADINGVIEW_SESSIONID_SIGN
  });

  // 等待登录
  await new Promise(resolve => {
    client.onLogin(() => {
      console.log('✅ TradingView登录成功');
      resolve();
    });
  });

  // 创建两个独立的chart
  const chart15m = new client.Session.Chart();
  const chart60m = new client.Session.Chart();

  const results = {
    chart15m: null,
    chart60m: null
  };

  // Promise包装chart数据采集
  const collectData = (chart, timeframe, name) => {
    return new Promise((resolve, reject) => {
      const timeout = setTimeout(() => {
        reject(new Error(`${name} 超时`));
      }, 25000);

      chart.onError((...err) => {
        clearTimeout(timeout);
        reject(new Error(`${name} 错误: ${err.join(' ')}`));
      });

      chart.setMarket('NASDAQ:AAPL', {
        timeframe: timeframe,
        range: 2,
        session: "extended"
      });

      chart.onSymbolLoaded(async () => {
        console.log(`[${name}] 市场加载成功`);

        try {
          const sessionId = process.env.TRADINGVIEW_SESSION_ID;
          const indicatorsList = await TradingView.getPrivateIndicators(sessionId);
          
          const targetIndicator = indicatorsList.find(ind => 
            ind.name && ind.name.includes('@TDindicator ABAD')
          );

          if (!targetIndicator) {
            throw new Error('未找到指标');
          }

          console.log(`[${name}] 正在加载指标...`);
          const indicatorInstance = await targetIndicator.get();
          const study = new chart.Study(indicatorInstance);

          let updateCount = 0;
          study.onUpdate(() => {
            updateCount++;
            if (updateCount === 1 && study.periods && study.periods.length > 0) {
              const latestPeriod = study.periods[0];
              const TSI = latestPeriod.TSI;
              const Wavematrixtrend = latestPeriod.Wavematrixtrend;
              
              console.log(`[${name}] ✅ 数据采集成功: TSI=${TSI?.toFixed(2)}, Wave=${Wavematrixtrend}`);
              
              clearTimeout(timeout);
              resolve({
                name,
                timeframe,
                TSI,
                Wavematrixtrend,
                time: latestPeriod.$time
              });
            }
          });

          // 20秒后如果还没有数据就超时
          setTimeout(() => {
            if (updateCount === 0) {
              clearTimeout(timeout);
              reject(new Error(`${name} 20秒内未收到数据`));
            }
          }, 20000);

        } catch (error) {
          clearTimeout(timeout);
          reject(error);
        }
      });
    });
  };

  try {
    console.log('\n🚀 开始并发采集（同时启动两个chart）...\n');
    const startTime = Date.now();

    // 🔥 关键测试：同时启动两个chart采集
    const [result15m, result60m] = await Promise.all([
      collectData(chart15m, '15', '15分钟'),
      collectData(chart60m, '60', '60分钟')
    ]);

    const duration = ((Date.now() - startTime) / 1000).toFixed(2);

    console.log('\n' + '='.repeat(80));
    console.log('📊 并发采集结果：');
    console.log('='.repeat(80));
    console.log(`⏱️  总耗时: ${duration}秒`);
    console.log(`\n15分钟结果:`);
    console.log(`  - TSI: ${result15m.TSI?.toFixed(2)}`);
    console.log(`  - Wavematrixtrend: ${result15m.Wavematrixtrend}`);
    console.log(`  - 时间: ${new Date(result15m.time).toISOString()}`);
    console.log(`\n60分钟结果:`);
    console.log(`  - TSI: ${result60m.TSI?.toFixed(2)}`);
    console.log(`  - Wavematrixtrend: ${result60m.Wavematrixtrend}`);
    console.log(`  - 时间: ${new Date(result60m.time).toISOString()}`);

    // 验证数据是否混淆
    console.log('\n🔍 数据验证：');
    if (result15m.time === result60m.time) {
      console.log('  ⚠️  警告：两个时间框架的时间戳相同！可能数据混淆');
    } else {
      console.log('  ✅ 时间戳不同，数据隔离正常');
    }

    if (Math.abs(result15m.TSI - result60m.TSI) < 0.1) {
      console.log('  ⚠️  警告：两个时间框架的TSI几乎相同！可能数据混淆');
    } else {
      console.log('  ✅ TSI值不同，数据隔离正常');
    }

    console.log('\n✅ 测试完成！并发采集成功！');
    
  } catch (error) {
    console.error('\n❌ 测试失败:', error.message);
  } finally {
    client.end();
  }
}

testConcurrentCharts();
