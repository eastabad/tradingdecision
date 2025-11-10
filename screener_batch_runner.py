#!/usr/bin/env python3
"""
Screener批量运行器
支持从配置文件读取多个screener URL并批量执行
"""

import asyncio
import json
import logging
from typing import List, Dict, Optional
from datetime import datetime
import os
from screener_scraper import ScreenerScraper
from screener_manager import ScreenerManager
from discord_screener_notifier import send_screener_notification

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ScreenerBatchRunner:
    """Screener批量运行器"""
    
    def __init__(self, config_path: str = 'screener_config.json'):
        """
        初始化批量运行器
        
        Args:
            config_path: 配置文件路径
        """
        self.config_path = config_path
        self.config = self._load_config()
        self.scraper = ScreenerScraper()
        self.manager = ScreenerManager()
    
    def _load_config(self) -> Dict:
        """加载配置文件"""
        try:
            if not os.path.exists(self.config_path):
                logger.error(f"Configuration file not found: {self.config_path}")
                return {"screeners": [], "settings": {}}
            
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            logger.info(f"✅ Loaded configuration from {self.config_path}")
            return config
        except Exception as e:
            logger.error(f"Failed to load configuration: {e}")
            return {"screeners": [], "settings": {}}
    
    def get_enabled_screeners(self) -> List[Dict]:
        """获取所有启用的screener配置"""
        screeners = self.config.get('screeners', [])
        enabled = [s for s in screeners if s.get('enabled', False)]
        logger.info(f"Found {len(enabled)} enabled screeners out of {len(screeners)} total")
        return enabled
    
    async def run_single_screener(self, screener_config: Dict) -> Dict:
        """
        运行单个screener
        
        Args:
            screener_config: Screener配置
        
        Returns:
            结果字典
        """
        name = screener_config.get('name', 'unknown')
        url = screener_config.get('url')
        source = screener_config.get('source', 'main')
        direction = screener_config.get('direction', 'long')
        
        logger.info(f"=" * 70)
        logger.info(f"🚀 Running screener: {name} (source={source}, direction={direction})")
        logger.info(f"=" * 70)
        
        result = {
            'name': name,
            'source': source,
            'direction': direction,
            'success': False,
            'stocks_count': 0,
            'top10': [],
            'image_path': None,
            'error': None
        }
        
        try:
            # Step 1: 爬取数据
            settings = self.config.get('settings', {})
            timeout = settings.get('timeout_ms', 120000)
            
            logger.info(f"📊 Step 1: Scraping {url}...")
            success, csv_data, error = await self.scraper.scrape_screener(url, timeout=timeout)
            
            if not success:
                result['error'] = f"Scraping failed: {error}"
                logger.error(result['error'])
                return result
            
            logger.info(f"✅ Scraped {len(csv_data)} bytes")
            
            # Step 2: 解析并保存
            logger.info(f"💾 Step 2: Parsing and saving to database...")
            success, count, stocks = self.manager.parse_and_save_stocks(
                csv_data=csv_data,
                source=source,
                direction=direction
            )
            
            if not success:
                result['error'] = "Failed to parse and save stocks"
                logger.error(result['error'])
                return result
            
            result['stocks_count'] = count
            logger.info(f"✅ Saved {count} stocks")
            
            # Step 3: 清理旧数据（如果启用）
            if settings.get('auto_clean_old_data', True):
                retention_days = settings.get('retention_days', 10)
                logger.info(f"🧹 Step 3: Cleaning old data (>{retention_days} days)...")
                success, deleted = self.manager.clean_old_records(
                    source=source,
                    direction=direction,
                    days=retention_days
                )
                logger.info(f"✅ Deleted {deleted} old records")
            
            # Step 4: 频率分析
            logger.info(f"📈 Step 4: Analyzing stock frequency...")
            retention_days = settings.get('retention_days', 10)
            success, analysis, top10 = self.manager.analyze_stock_frequency(
                current_stocks=stocks,
                source=source,
                direction=direction,
                days=retention_days
            )
            
            if not success:
                result['error'] = "Frequency analysis failed"
                logger.error(result['error'])
                return result
            
            result['top10'] = top10
            logger.info(f"✅ Top 10: {top10}")
            
            # Step 5: 生成图片（如果启用）
            if settings.get('generate_images', True):
                logger.info(f"🎨 Step 5: Generating table image...")
                img_success, image_path = self.manager.generate_stock_table_image(
                    analysis=analysis,
                    top10_symbols=top10,
                    source=source,
                    direction=direction
                )
                
                if img_success:
                    result['image_path'] = image_path
                    logger.info(f"✅ Generated image: {image_path}")
                else:
                    logger.warning("⚠️ Image generation failed")
            
            result['success'] = True
            logger.info(f"🎉 Screener '{name}' completed successfully!")
            
        except Exception as e:
            result['error'] = str(e)
            logger.error(f"❌ Screener '{name}' failed with exception: {e}", exc_info=True)
        
        return result
    
    async def run_all_enabled(self, send_discord: bool = True) -> List[Dict]:
        """
        运行所有启用的screeners
        
        Args:
            send_discord: 是否发送Discord通知
        
        Returns:
            所有运行结果的列表
        """
        enabled_screeners = self.get_enabled_screeners()
        
        if not enabled_screeners:
            logger.warning("⚠️ No enabled screeners found in configuration")
            return []
        
        logger.info(f"🚀 Starting batch run for {len(enabled_screeners)} screeners...")
        start_time = datetime.now()
        
        # 串行运行每个screener（避免Puppeteer并发问题）
        results = []
        for screener_config in enabled_screeners:
            result = await self.run_single_screener(screener_config)
            results.append(result)
            
            # 如果启用Discord通知且有图片，发送到两个专用频道
            if send_discord and result['success'] and result.get('image_path'):
                webhooks = [
                    ('DISCORD_SCREENER_LONG_WEBHOOK', 'Screener频道1'),
                    ('DISCORD_SCREENER_SHORT_WEBHOOK', 'Screener频道2')
                ]
                
                sent_count = 0
                for webhook_key, channel_name in webhooks:
                    try:
                        webhook_url = os.getenv(webhook_key)
                        if webhook_url:
                            send_screener_notification(
                                webhook_url=webhook_url,
                                image_path=result['image_path'],
                                top10_symbols=result['top10'],
                                total_stocks=result['stocks_count'],
                                source=result['source']
                            )
                            sent_count += 1
                            logger.info(f"📤 Sent to {channel_name} for '{result['name']}'")
                        else:
                            logger.warning(f"⚠️ {webhook_key} not configured")
                    except Exception as e:
                        logger.error(f"Failed to send to {channel_name}: {e}")
                
                if sent_count > 0:
                    logger.info(f"✅ Discord notifications sent to {sent_count}/2 channels")
                else:
                    logger.warning("⚠️ No screener webhooks configured")
        
        # 总结
        elapsed = (datetime.now() - start_time).total_seconds()
        successful = sum(1 for r in results if r['success'])
        failed = len(results) - successful
        
        logger.info("=" * 70)
        logger.info(f"📊 Batch Run Summary")
        logger.info("=" * 70)
        logger.info(f"Total screeners: {len(results)}")
        logger.info(f"✅ Successful: {successful}")
        logger.info(f"❌ Failed: {failed}")
        logger.info(f"⏱️ Total time: {elapsed:.1f}s")
        logger.info("=" * 70)
        
        return results
    
    async def run_by_name(self, name: str, send_discord: bool = True) -> Optional[Dict]:
        """
        按名称运行指定的screener
        
        Args:
            name: Screener名称
            send_discord: 是否发送Discord通知
        
        Returns:
            运行结果
        """
        screeners = self.config.get('screeners', [])
        screener_config = next((s for s in screeners if s.get('name') == name), None)
        
        if not screener_config:
            logger.error(f"Screener '{name}' not found in configuration")
            return None
        
        if not screener_config.get('enabled', False):
            logger.warning(f"Screener '{name}' is disabled in configuration")
        
        result = await self.run_single_screener(screener_config)
        
        # 发送Discord通知到两个专用频道
        if send_discord and result['success'] and result.get('image_path'):
            webhooks = [
                ('DISCORD_SCREENER_LONG_WEBHOOK', 'Screener频道1'),
                ('DISCORD_SCREENER_SHORT_WEBHOOK', 'Screener频道2')
            ]
            
            sent_count = 0
            for webhook_key, channel_name in webhooks:
                try:
                    webhook_url = os.getenv(webhook_key)
                    if webhook_url:
                        send_screener_notification(
                            webhook_url=webhook_url,
                            image_path=result['image_path'],
                            top10_symbols=result['top10'],
                            total_stocks=result['stocks_count'],
                            source=result['source']
                        )
                        sent_count += 1
                        logger.info(f"📤 Sent to {channel_name}")
                    else:
                        logger.warning(f"⚠️ {webhook_key} not configured")
                except Exception as e:
                    logger.error(f"Failed to send to {channel_name}: {e}")
            
            if sent_count > 0:
                logger.info(f"✅ Discord notifications sent to {sent_count}/2 channels")
            else:
                logger.warning("⚠️ No screener webhooks configured")
        
        return result


# CLI接口
async def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='TradingView Screener Batch Runner')
    parser.add_argument('--config', default='screener_config.json', help='Configuration file path')
    parser.add_argument('--name', help='Run specific screener by name')
    parser.add_argument('--all', action='store_true', help='Run all enabled screeners')
    parser.add_argument('--no-discord', action='store_true', help='Disable Discord notifications')
    parser.add_argument('--list', action='store_true', help='List all screeners in config')
    
    args = parser.parse_args()
    
    runner = ScreenerBatchRunner(config_path=args.config)
    
    # 列出所有screeners
    if args.list:
        screeners = runner.config.get('screeners', [])
        print("\n📋 Available Screeners:")
        print("=" * 70)
        for s in screeners:
            status = "✅ ENABLED" if s.get('enabled') else "❌ DISABLED"
            print(f"{status} | {s['name']:<20} | {s['source']:<15} | {s['direction']:<6} | {s.get('description', '')}")
        print("=" * 70)
        return
    
    send_discord = not args.no_discord
    
    # 运行所有启用的screeners
    if args.all:
        results = await runner.run_all_enabled(send_discord=send_discord)
        return
    
    # 运行指定名称的screener
    if args.name:
        result = await runner.run_by_name(args.name, send_discord=send_discord)
        if result:
            print(f"\n✅ Result: {result}")
        return
    
    # 默认：运行所有启用的screeners
    results = await runner.run_all_enabled(send_discord=send_discord)


if __name__ == '__main__':
    asyncio.run(main())
