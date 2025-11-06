"""
Discord Webhook通知模块
用于发送信号过滤结果到Discord
"""

import os
import logging
import psycopg2
from psycopg2.extras import Json
import requests
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


def get_active_webhooks() -> List[Dict]:
    """
    获取所有激活的Discord Webhook配置
    
    Returns:
        Webhook配置列表，每项包含id, name, webhook_url
    """
    database_url = os.getenv('DATABASE_URL')
    conn = psycopg2.connect(database_url)
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT id, name, webhook_url 
            FROM discord_dm_targets 
            WHERE is_active = true
        """)
        
        webhooks = []
        for row in cursor.fetchall():
            webhooks.append({
                'id': row[0],
                'name': row[1],
                'webhook_url': row[2]
            })
        
        return webhooks
        
    finally:
        cursor.close()
        conn.close()


def format_filter_result_message(signal_data: Dict, decision: str, 
                                 reason: str, analysis: Dict) -> Dict:
    """
    基于原始信号重组交易报文，只修改extras.indicator字段
    
    支持的decision类型：
    - forwarded_flat: 平仓信号直接转发
    - reject_prefilter: 预过滤拒绝
    - reject: 高级过滤拒绝（HTF模式）或 智能过滤拒绝（Current-TF模式）
    - pass/strong_pass: 通过所有过滤
    
    智能过滤模式（Current-TF）：
    - 通过：indicator = 评级（A+/A/B）
    - 拒绝：只发送ticker和indicator=C+reject
    
    Args:
        signal_data: 原始信号数据
        decision: 过滤决策
        reason: 决策原因
        analysis: 趋势分析结果（可能包含filter_mode和grade）
        
    Returns:
        交易报文JSON字典
    """
    # 清理ticker：去掉交易所前缀（NASDAQ:TSLA -> TSLA）
    original_ticker = signal_data.get('ticker', '')
    clean_ticker = original_ticker.split(':', 1)[-1] if ':' in original_ticker else original_ticker
    
    # 检查是否为智能过滤模式
    is_intelligent_mode = analysis.get('filter_mode') == 'current'
    grade = analysis.get('grade', 'N/A')
    
    # 智能过滤模式的C级拒绝：只发送ticker和indicator
    if is_intelligent_mode and decision == 'reject' and grade == 'C':
        logger.info(f"📊 智能过滤C级拒绝，发送简化JSON: ticker + indicator")
        return {
            "ticker": clean_ticker,
            "extras": {
                "indicator": "C+reject"
            }
        }
    
    # 优先使用final_rating（新版两阶段过滤）
    final_rating = analysis.get('final_rating')
    
    # 根据decision类型设置indicator值
    if decision == 'forwarded_flat':
        # 平仓信号
        indicator_value = "平仓信号(flat) - 直接转发"
        filter_status = "✅ 直接转发"
    
    elif decision == 'reject_prefilter':
        # 预过滤拒绝
        indicator_value = f"预过滤拒绝: {reason}"
        filter_status = "❌ 预过滤拒绝"
    
    elif final_rating:
        # 新版两阶段过滤：直接使用final_rating（如 "A++strongpass, WMvalue: 22.68"）
        indicator_value = final_rating
        if decision in ['pass', 'strongpass']:
            filter_status = f"✅ 通过 ({decision})"
        elif decision == 'reject':
            filter_status = f"❌ 拒绝"
        else:
            filter_status = f"⚠️ {decision}"
    
    elif is_intelligent_mode and decision == 'reject':
        # 智能过滤拒绝（不是C级的情况，理论上不会到这里）
        indicator_value = f"{grade}+reject"
        filter_status = f"❌ 智能过滤拒绝 ({grade})"
    
    elif is_intelligent_mode and decision in ['pass', 'strong_pass']:
        # 智能过滤通过：indicator = 评级（A+/A/B）
        indicator_value = grade
        filter_status = f"✅ 智能过滤通过 ({grade})"
    
    elif decision in ['reject', 'reject_htf_direction', 'reject_htf_tsi']:
        # HTF模式拒绝（方向检查、TSI检查或趋势匹配失败）
        indicator_value = f"HTF拒绝: {reason}"
        filter_status = f"❌ HTF过滤拒绝"
    
    elif decision in ['pass', 'strong_pass']:
        # HTF模式通过：indicator = "规则名 + pass/strong"
        matched_rule = "未知规则"
        if '匹配规则' in reason and '「' in reason and '」' in reason:
            # 从 "匹配规则「Long做多规则」..." 中提取规则名
            start = reason.find('「') + 1
            end = reason.find('」')
            if start > 0 and end > start:
                matched_rule = reason[start:end]
        
        # 组合：规则名 + pass/strong
        indicator_value = f"{matched_rule}+{decision}"
        filter_status = f"✅ HTF通过 ({decision})"
    
    else:
        # 其他情况（不应该到这里）
        indicator_value = f"未知状态: {decision}"
        filter_status = f"⚠️ 未知 ({decision})"
    
    # 基于原始信号重组报文（保留所有字段）
    trading_signal = {}
    
    # 复制所有原始字段（除了extras和ticker，我们单独处理）
    for key, value in signal_data.items():
        if key not in ['extras', 'ticker', 'direction', 'exchange', 'source', 'user_id', 'payload_json', 'status']:
            trading_signal[key] = value
    
    # 使用清理后的ticker（已去掉交易所前缀）
    trading_signal['ticker'] = clean_ticker
    
    # 设置action（优先从action字段，其次从direction）
    if 'action' in signal_data:
        trading_signal['action'] = signal_data['action']
    elif 'direction' in signal_data:
        trading_signal['action'] = signal_data['direction']
    
    # 处理extras：保留原有字段，只修改indicator
    extras = signal_data.get('extras', {}).copy() if signal_data.get('extras') else {}
    
    # 添加过滤状态信息
    extras['indicator'] = indicator_value
    extras['filter_status'] = filter_status
    extras['filter_decision'] = decision
    
    # 智能过滤模式：添加评级信息
    if is_intelligent_mode:
        extras['grade'] = grade
    
    # 如果是预过滤拒绝，附加预过滤分析结果
    if decision == 'reject_prefilter' and 'wave' in analysis:
        extras['prefilter_wave'] = analysis.get('wave')
        extras['prefilter_tsima'] = analysis.get('tsima')
        extras['prefilter_rsiha'] = analysis.get('rsiha')
        extras['prefilter_tsi'] = analysis.get('tsi')
    
    trading_signal['extras'] = extras
    
    return trading_signal


async def send_filter_result_to_discord(signal_id: int, signal_data: Dict,
                                        decision: str, reason: str, analysis: Dict):
    """
    发送过滤结果到所有激活的Discord Webhooks
    
    Args:
        signal_id: 信号ID
        signal_data: 原始信号数据
        decision: 过滤决策
        reason: 决策原因
        analysis: 趋势分析结果
    """
    try:
        # 获取所有激活的webhooks
        webhooks = get_active_webhooks()
        
        if not webhooks:
            logger.warning(f"⚠️ 没有配置激活的Discord webhook")
            return
        
        # 格式化消息（基于原始信号重组）
        message = format_filter_result_message(
            signal_data, decision, reason, analysis
        )
        
        # 发送到所有webhook
        for webhook in webhooks:
            success = False
            status_code = None
            error_message = None
            
            try:
                response = requests.post(webhook['webhook_url'], json=message, timeout=10)
                status_code = response.status_code
                
                # 接受200和204作为成功状态码
                # 200: 自定义API（如TARGET_API_URL）
                # 204: Discord标准webhook
                if response.status_code in [200, 204]:
                    success = True
                    logger.info(f"✅ Discord通知已发送到 {webhook['name']} (信号 {signal_id}, 状态码: {response.status_code})")
                else:
                    error_message = f"HTTP {response.status_code}: {response.text[:200]}"
                    logger.error(f"❌ Discord发送失败 ({webhook['name']}): {response.status_code} - {response.text}")
            
            except Exception as e:
                error_message = str(e)
                logger.error(f"❌ 发送到 {webhook['name']} 失败: {e}")
            
            # 记录发送历史到数据库
            try:
                database_url = os.getenv('DATABASE_URL')
                conn = psycopg2.connect(database_url)
                cursor = conn.cursor()
                
                cursor.execute("""
                    INSERT INTO discord_notification_logs 
                    (signal_id, webhook_name, webhook_url, status_code, success, error_message, payload)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (
                    signal_id,
                    webhook['name'],
                    webhook['webhook_url'],
                    status_code,
                    success,
                    error_message,
                    Json(message)
                ))
                
                conn.commit()
                cursor.close()
                conn.close()
            except Exception as log_error:
                logger.error(f"❌ 记录Discord发送日志失败: {log_error}")
        
    except Exception as e:
        logger.error(f"❌ 发送Discord通知失败: {e}", exc_info=True)


def add_webhook(name: str, webhook_url: str) -> bool:
    """
    添加Discord Webhook配置
    
    Args:
        name: Webhook名称
        webhook_url: Discord Webhook URL
        
    Returns:
        是否成功
    """
    database_url = os.getenv('DATABASE_URL')
    conn = psycopg2.connect(database_url)
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO discord_dm_targets (name, webhook_url, is_active)
            VALUES (%s, %s, true)
        """, (name, webhook_url))
        
        conn.commit()
        logger.info(f"✅ 添加Webhook: {name}")
        return True
        
    except Exception as e:
        conn.rollback()
        logger.error(f"❌ 添加Webhook失败: {e}")
        return False
    finally:
        cursor.close()
        conn.close()


def remove_webhook(webhook_id: int) -> bool:
    """
    移除Discord Webhook配置
    
    Args:
        webhook_id: Webhook ID
        
    Returns:
        是否成功
    """
    database_url = os.getenv('DATABASE_URL')
    conn = psycopg2.connect(database_url)
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            DELETE FROM discord_dm_targets 
            WHERE id = %s
        """, (webhook_id,))
        
        conn.commit()
        logger.info(f"✅ 移除Webhook ID: {webhook_id}")
        return True
        
    except Exception as e:
        conn.rollback()
        logger.error(f"❌ 移除Webhook失败: {e}")
        return False
    finally:
        cursor.close()
        conn.close()


def toggle_webhook(webhook_id: int, is_active: bool) -> bool:
    """
    切换Webhook激活状态
    
    Args:
        webhook_id: Webhook ID
        is_active: 是否激活
        
    Returns:
        是否成功
    """
    database_url = os.getenv('DATABASE_URL')
    conn = psycopg2.connect(database_url)
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            UPDATE discord_dm_targets 
            SET is_active = %s, updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
        """, (is_active, webhook_id))
        
        conn.commit()
        status = "激活" if is_active else "停用"
        logger.info(f"✅ {status}Webhook ID: {webhook_id}")
        return True
        
    except Exception as e:
        conn.rollback()
        logger.error(f"❌ 切换Webhook状态失败: {e}")
        return False
    finally:
        cursor.close()
        conn.close()


def get_all_webhooks():
    """
    获取所有Webhook配置
    
    Returns:
        Webhook列表
    """
    database_url = os.getenv('DATABASE_URL')
    conn = psycopg2.connect(database_url)
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT id, name, webhook_url, is_active, created_at, updated_at
            FROM discord_dm_targets
            ORDER BY created_at DESC
        """)
        
        webhooks = []
        for row in cursor.fetchall():
            webhooks.append({
                'id': row[0],
                'name': row[1],
                'webhook_url': row[2],
                'is_active': row[3],
                'created_at': row[4],
                'updated_at': row[5]
            })
        
        return webhooks
        
    finally:
        cursor.close()
        conn.close()


if __name__ == '__main__':
    # 测试
    logging.basicConfig(level=logging.INFO)
    
    print("=== Discord DM通知模块测试 ===\n")
    
    # 测试消息格式化
    test_analysis = {
        'overall_trend': type('obj', (object,), {'value': 'bullish'})(),
        'confidence': 0.85,
        'trend_strength': 0.92,
        'indicators': {
            'wavematrix': 1.5,
            'maintrend': 'uptrend'
        }
    }
    
    message = format_filter_result_message(
        ticker='AAPL',
        timeframe='15',
        direction='long',
        decision='strong_pass',
        reason='信号与强劲主趋势一致',
        analysis=test_analysis
    )
    
    print("格式化的消息:")
    import json
    print(json.dumps(message, indent=2, ensure_ascii=False))
