#!/usr/bin/env python3
"""
TradingView Screener爬取工具
使用Puppeteer (Node.js) 从TradingView screener页面导出CSV数据
与原始TypeScript实现保持一致
"""

import asyncio
import os
import subprocess
import logging
from typing import Tuple, Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ScreenerScraper:
    """TradingView Screener爬取器 - 使用Puppeteer实现"""
    
    def __init__(self, cookies_env_var: str = 'TRADINGVIEW_COOKIES'):
        """
        初始化爬取器
        
        Args:
            cookies_env_var: 环境变量名，存储TradingView cookies (JSON格式)
        """
        self.cookies_env_var = cookies_env_var
        self.script_path = 'screener_scraper_puppeteer.js'
    
    async def scrape_screener(self, screener_url: str, timeout: int = 90000) -> Tuple[bool, str, Optional[str]]:
        """
        爬取TradingView screener数据（使用Puppeteer）
        
        Args:
            screener_url: Screener页面URL
            timeout: 超时时间(毫秒)
        
        Returns:
            (success, csv_data, error_message)
        """
        try:
            # 检查环境变量
            if not os.getenv(self.cookies_env_var):
                error_msg = f"{self.cookies_env_var} environment variable not found"
                logger.error(f"❌ {error_msg}")
                return False, '', error_msg
            
            # 准备命令
            cmd = [
                'node',
                self.script_path,
                screener_url,
                'main'  # source参数（虽然脚本中未使用，但保持兼容）
            ]
            
            logger.info(f"Executing Node.js scraper: {screener_url}")
            
            # 设置环境变量
            env = os.environ.copy()
            
            # 执行Node.js脚本
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout / 1000,  # 转换为秒
                env=env
            )
            
            # 输出stderr（日志信息）
            if result.stderr:
                for line in result.stderr.split('\n'):
                    if line.strip():
                        logger.info(f"[Puppeteer] {line}")
            
            # 检查返回码
            if result.returncode != 0:
                error_msg = f"Node.js scraper failed with exit code {result.returncode}"
                logger.error(f"❌ {error_msg}")
                return False, '', error_msg
            
            # 获取CSV数据（从stdout）
            csv_data = result.stdout.strip()
            
            if csv_data:
                logger.info(f"✅ Successfully scraped {len(csv_data)} bytes of CSV data")
                return True, csv_data, None
            else:
                return False, '', 'No data returned from scraper'
                    
        except subprocess.TimeoutExpired:
            error_msg = f"Scraper timeout after {timeout}ms"
            logger.error(f"❌ {error_msg}")
            return False, '', error_msg
        except Exception as e:
            error_msg = str(e)
            logger.error(f"❌ Scraping error: {error_msg}")
            return False, '', error_msg
    


async def scrape_tradingview_screener(screener_url: str) -> Tuple[bool, str, Optional[str]]:
    """
    便捷函数：爬取TradingView screener
    
    Args:
        screener_url: Screener URL
    
    Returns:
        (success, csv_data, error_message)
    """
    scraper = ScreenerScraper()
    return await scraper.scrape_screener(screener_url)


if __name__ == '__main__':
    # 测试
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python screener_scraper.py <screener_url>")
        sys.exit(1)
    
    url = sys.argv[1]
    success, csv_data, error = asyncio.run(scrape_tradingview_screener(url))
    
    if success:
        print("✅ Success!")
        print(f"CSV Data ({len(csv_data)} bytes):")
        print(csv_data[:500])  # 显示前500字符
    else:
        print(f"❌ Failed: {error}")
