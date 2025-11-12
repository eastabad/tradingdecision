"""
日志收集器 - 双模式支持
开发环境：读取 /tmp/logs/ 文件
生产环境：收集 stdout 日志到内存
"""
import os
import sys
from collections import deque
from datetime import datetime
from typing import List, Dict
import logging

# 内存日志缓冲区（生产环境使用）
_memory_log_buffer = deque(maxlen=1000)  # 保留最近1000条日志
_is_production = os.getenv('REPL_DEPLOYMENT', '') != ''  # 检测是否在生产环境

class MemoryLogHandler(logging.Handler):
    """
    内存日志处理器
    捕获所有日志到内存缓冲区，用于生产环境
    """
    def emit(self, record):
        try:
            log_entry = {
                'timestamp': datetime.fromtimestamp(record.created).strftime('%Y-%m-%d %H:%M:%S'),
                'level': record.levelname,
                'name': record.name,
                'message': self.format(record),
                'raw': f"{record.levelname} - {record.name} - {record.getMessage()}"
            }
            _memory_log_buffer.append(log_entry)
        except Exception:
            self.handleError(record)


def setup_memory_logging():
    """
    设置内存日志收集
    在生产环境自动启用
    """
    if _is_production:
        # 添加内存处理器到根logger
        memory_handler = MemoryLogHandler()
        memory_handler.setLevel(logging.DEBUG)
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        memory_handler.setFormatter(formatter)
        
        root_logger = logging.getLogger()
        root_logger.addHandler(memory_handler)
        
        print(f"✅ 生产环境检测：内存日志收集已启用（缓冲区大小：1000条）")


def get_logs(level: str = "ALL", search: str = "", lines: int = 500) -> List[Dict]:
    """
    获取日志（自动选择来源）
    
    返回格式：
    [
        {
            'timestamp': '2025-11-12 22:30:00',
            'level': 'INFO',
            'name': 'main',
            'message': '...',
            'raw': 'INFO - main - ...'
        },
        ...
    ]
    """
    if _is_production:
        # 生产环境：从内存缓冲区读取
        logs = list(_memory_log_buffer)
        
        # 过滤级别
        if level != "ALL":
            logs = [log for log in logs if log['level'] == level]
        
        # 搜索关键词
        if search:
            logs = [log for log in logs if search.lower() in log['message'].lower()]
        
        # 限制数量
        logs = logs[-lines:] if len(logs) > lines else logs
        
        return logs
    else:
        # 开发环境：从文件读取（现有逻辑）
        return []


def get_log_stats() -> Dict:
    """
    获取日志统计
    """
    if _is_production:
        logs = list(_memory_log_buffer)
        return {
            'total': len(logs),
            'errors': sum(1 for log in logs if log['level'] == 'ERROR'),
            'warnings': sum(1 for log in logs if log['level'] == 'WARNING'),
            'source': 'memory'
        }
    else:
        return {
            'total': 0,
            'errors': 0,
            'warnings': 0,
            'source': 'file'
        }


def is_production() -> bool:
    """检测是否在生产环境"""
    return _is_production


# 自动初始化
if _is_production:
    setup_memory_logging()
