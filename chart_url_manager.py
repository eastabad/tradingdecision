#!/usr/bin/env python3
"""
图表URL管理器 - 管理多个TradingView图表URL
Chart URL Manager - Manage multiple TradingView chart URLs
"""

import os
import json
import logging
from typing import List, Dict, Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ChartURLManager:
    """
    图表URL管理器
    
    支持两种配置方式：
    1. 环境变量 CHART_URLS (JSON数组)
    2. 配置文件 chart_urls.json
    """
    
    def __init__(self, config_file: str = 'chart_urls.json'):
        """
        初始化URL管理器
        
        Args:
            config_file: 配置文件路径
        """
        self.config_file = config_file
        self._urls = None
    
    def get_urls(self) -> List[str]:
        """
        获取所有URL
        
        优先级:
        1. 环境变量 CHART_URLS
        2. 配置文件 chart_urls.json
        3. 默认URL
        
        Returns:
            List[str]: URL列表
        """
        if self._urls is not None:
            return self._urls
        
        # 1. 尝试从环境变量读取
        env_urls = os.getenv('CHART_URLS')
        if env_urls:
            try:
                self._urls = json.loads(env_urls)
                logger.info(f"✅ 从环境变量加载 {len(self._urls)} 个URL")
                return self._urls
            except json.JSONDecodeError:
                logger.warning("⚠️ 环境变量 CHART_URLS 格式错误")
        
        # 2. 尝试从配置文件读取
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self._urls = config.get('urls', [])
                    logger.info(f"✅ 从配置文件加载 {len(self._urls)} 个URL")
                    return self._urls
            except Exception as e:
                logger.error(f"❌ 读取配置文件失败: {e}")
        
        # 3. 返回默认URL
        self._urls = [
            'https://www.tradingview.com/chart/H9T0AnUL/',  # 默认URL
        ]
        logger.warning("⚠️ 使用默认URL（建议配置多个URL）")
        return self._urls
    
    def save_urls(self, urls: List[str]) -> bool:
        """
        保存URL到配置文件
        
        Args:
            urls: URL列表
            
        Returns:
            bool: 是否成功
        """
        try:
            config = {
                'urls': urls,
                'description': 'TradingView图表URL列表',
                'updated_at': self._get_timestamp()
            }
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            self._urls = urls
            logger.info(f"✅ 保存 {len(urls)} 个URL到配置文件")
            return True
            
        except Exception as e:
            logger.error(f"❌ 保存配置文件失败: {e}")
            return False
    
    def add_url(self, url: str) -> bool:
        """
        添加一个URL
        
        Args:
            url: TradingView图表URL
            
        Returns:
            bool: 是否成功
        """
        urls = self.get_urls()
        
        if url in urls:
            logger.warning(f"⚠️ URL已存在: {url}")
            return False
        
        urls.append(url)
        return self.save_urls(urls)
    
    def remove_url(self, url: str) -> bool:
        """
        移除一个URL
        
        Args:
            url: 要移除的URL
            
        Returns:
            bool: 是否成功
        """
        urls = self.get_urls()
        
        if url not in urls:
            logger.warning(f"⚠️ URL不存在: {url}")
            return False
        
        urls.remove(url)
        return self.save_urls(urls)
    
    def update_url(self, old_url: str, new_url: str) -> bool:
        """
        更新一个URL
        
        Args:
            old_url: 旧URL
            new_url: 新URL
            
        Returns:
            bool: 是否成功
        """
        urls = self.get_urls()
        
        if old_url not in urls:
            logger.warning(f"⚠️ 旧URL不存在: {old_url}")
            return False
        
        index = urls.index(old_url)
        urls[index] = new_url
        return self.save_urls(urls)
    
    def list_urls(self) -> List[Dict[str, str]]:
        """
        列出所有URL（带索引）
        
        Returns:
            List[Dict]: [{"index": 0, "url": "..."}, ...]
        """
        urls = self.get_urls()
        return [
            {"index": i, "url": url}
            for i, url in enumerate(urls)
        ]
    
    def validate_urls(self) -> Dict[str, bool]:
        """
        验证所有URL格式
        
        Returns:
            Dict[str, bool]: {url: is_valid, ...}
        """
        urls = self.get_urls()
        results = {}
        
        for url in urls:
            # 简单验证：检查是否是TradingView URL
            is_valid = (
                url.startswith('http') and
                'tradingview.com' in url and
                '/chart/' in url
            )
            results[url] = is_valid
        
        return results
    
    def _get_timestamp(self) -> str:
        """获取当前时间戳"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def print_config(self):
        """打印当前配置"""
        print("\n" + "=" * 70)
        print("📋 TradingView图表URL配置")
        print("=" * 70)
        
        urls = self.list_urls()
        
        if not urls:
            print("⚠️ 未配置任何URL")
        else:
            print(f"\n共 {len(urls)} 个URL:\n")
            for item in urls:
                print(f"  {item['index'] + 1}. {item['url']}")
        
        print("\n" + "=" * 70)
        
        # 验证URL
        validation = self.validate_urls()
        invalid_urls = [url for url, valid in validation.items() if not valid]
        
        if invalid_urls:
            print("\n⚠️ 发现无效URL:")
            for url in invalid_urls:
                print(f"  - {url}")
        else:
            print("\n✅ 所有URL格式正确")
        
        print("=" * 70 + "\n")


# 便捷函数
def get_chart_urls() -> List[str]:
    """
    获取配置的图表URL列表（便捷函数）
    
    Returns:
        List[str]: URL列表
    """
    manager = ChartURLManager()
    return manager.get_urls()


def init_chart_urls(urls: List[str]) -> bool:
    """
    初始化/设置图表URL列表（便捷函数）
    
    Args:
        urls: URL列表
        
    Returns:
        bool: 是否成功
    """
    manager = ChartURLManager()
    return manager.save_urls(urls)


if __name__ == "__main__":
    # 交互式配置工具
    print("\n" + "=" * 70)
    print(" " * 20 + "TradingView图表URL配置工具")
    print("=" * 70)
    
    manager = ChartURLManager()
    
    while True:
        print("\n请选择操作:")
        print("  1. 查看当前配置")
        print("  2. 添加URL")
        print("  3. 删除URL")
        print("  4. 批量设置URL（推荐）")
        print("  5. 退出")
        
        choice = input("\n请输入选项 (1-5): ").strip()
        
        if choice == '1':
            manager.print_config()
        
        elif choice == '2':
            url = input("请输入TradingView图表URL: ").strip()
            if manager.add_url(url):
                print(f"✅ 成功添加URL")
            else:
                print(f"❌ 添加失败")
        
        elif choice == '3':
            manager.print_config()
            index = input("请输入要删除的URL编号: ").strip()
            try:
                idx = int(index) - 1
                urls = manager.get_urls()
                if 0 <= idx < len(urls):
                    url = urls[idx]
                    if manager.remove_url(url):
                        print(f"✅ 成功删除URL")
                    else:
                        print(f"❌ 删除失败")
                else:
                    print("❌ 无效的编号")
            except ValueError:
                print("❌ 请输入数字")
        
        elif choice == '4':
            print("\n请输入10个TradingView图表URL（每行一个），输入完成后输入空行:")
            urls = []
            while True:
                url = input(f"URL {len(urls) + 1}: ").strip()
                if not url:
                    break
                urls.append(url)
                if len(urls) >= 10:
                    print("已输入10个URL")
                    break
            
            if urls:
                if manager.save_urls(urls):
                    print(f"\n✅ 成功保存 {len(urls)} 个URL")
                    manager.print_config()
                else:
                    print("\n❌ 保存失败")
            else:
                print("\n⚠️ 未输入任何URL")
        
        elif choice == '5':
            print("\n👋 再见！")
            break
        
        else:
            print("\n❌ 无效选项，请重新选择")
