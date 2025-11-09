#!/usr/bin/env python3
"""
Discord通知模块 - 发送批次分析结果到Discord
"""

import requests
import json
from datetime import datetime
import pytz

def format_trend_summary_table(filtered_results, template_name):
    """
    格式化筛选结果为Discord消息格式
    
    Args:
        filtered_results: 筛选后的结果列表
        template_name: 模板名称
    
    Returns:
        formatted message string
    """
    if not filtered_results:
        return f"📊 **{template_name}** - 无符合条件的股票"
    
    # 构建消息
    lines = []
    lines.append(f"📊 **批次分析报告** - {template_name}")
    lines.append(f"⏰ 时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"📈 符合条件: {len(filtered_results)} 只股票")
    lines.append("")
    lines.append("```")
    lines.append("排名 股票代码              总趋势  MTS  Wave HTF")
    lines.append("=" * 60)
    
    for idx, result in enumerate(filtered_results[:20], 1):  # 限制前20条
        symbol = result['symbol']
        summary = result.get('new_summary', {})
        
        # 获取各维度的值
        total_trend = summary.get('总趋势', {})
        wave = summary.get('Wave', {})
        main_trend = summary.get('MainTrend', {})
        htf = summary.get('HTFTrend', {})
        
        # 格式化数值，保留2位小数
        total_val = f"{total_trend.get('value', 0):>6.2f}" if total_trend.get('value') is not None else "  N/A "
        wave_val = f"{wave.get('value', 0):>4.0f}" if wave.get('value') is not None else " N/A"
        main_val = f"{main_trend.get('value', 0):>4.0f}" if main_trend.get('value') is not None else " N/A"
        htf_val = f"{htf.get('value', 0):>3.0f}" if htf.get('value') is not None else "N/A"
        
        # 格式化行
        line = f"{idx:>3}. {symbol:<20} {total_val} {main_val} {wave_val} {htf_val}"
        lines.append(line)
    
    lines.append("```")
    
    if len(filtered_results) > 20:
        lines.append(f"\n... 还有 {len(filtered_results) - 20} 只股票未显示")
    
    return "\n".join(lines)

def send_to_discord(webhook_url, message):
    """
    发送消息到Discord
    
    Args:
        webhook_url: Discord Webhook URL
        message: 消息内容
    
    Returns:
        (success, message)
    """
    if not webhook_url:
        return False, "未配置Discord Webhook URL"
    
    try:
        # Discord webhook payload
        payload = {
            "content": message,
            "username": "TradingView数据采集器"
        }
        
        # 发送请求
        response = requests.post(
            webhook_url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        if response.status_code == 204:
            return True, "发送成功"
        else:
            return False, f"发送失败: HTTP {response.status_code}"
            
    except Exception as e:
        return False, f"发送失败: {str(e)}"

def send_discord_embed(webhook_url, embed):
    """
    发送Embed格式消息到Discord
    
    Args:
        webhook_url: Discord Webhook URL
        embed: Embed对象（字典格式）
    
    Returns:
        (success, message)
    """
    if not webhook_url:
        return False, "未配置Discord Webhook URL"
    
    try:
        # Discord webhook payload with embed
        payload = {
            "embeds": [embed],
            "username": "TDindicator AIdata Analyst report"
        }
        
        # 发送请求
        response = requests.post(
            webhook_url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        if response.status_code == 204:
            return True, "发送成功"
        else:
            return False, f"发送失败: HTTP {response.status_code}"
            
    except Exception as e:
        return False, f"发送失败: {str(e)}"

def format_batch_analysis_embed(filtered_results, template_name, batch_ts1=None, batch_ts2=None):
    """
    格式化批次分析结果为Discord Embed消息
    
    Args:
        filtered_results: 筛选后的结果列表
        template_name: 模板名称
        batch_ts1: 旧批次时间戳（可选）
        batch_ts2: 新批次时间戳（可选）
    
    Returns:
        Embed对象（字典格式）
    """
    if not filtered_results:
        return None
    
    # 限制为前20条
    top_20 = filtered_results[:20]
    total_count = len(filtered_results)
    
    # 使用新批次时间戳，如果没有则使用当前时间
    if batch_ts2:
        # 将批次时间戳转换为纽约时间
        if batch_ts2.tzinfo is None:
            utc_time = pytz.UTC.localize(batch_ts2)
        else:
            utc_time = batch_ts2.astimezone(pytz.UTC)
        ny_time = utc_time.astimezone(pytz.timezone('America/New_York'))
    else:
        # 使用当前纽约时间
        utc_now = datetime.now(pytz.UTC)
        ny_time = utc_now.astimezone(pytz.timezone('America/New_York'))
    
    # 创建Embed格式的消息
    embed = {
        "title": "📊 批次分析报告",
        "color": 0x00ff00,  # 绿色
        "fields": [
            {
                "name": "📋 筛选规则",
                "value": template_name,
                "inline": True
            },
            {
                "name": "⏰ 批次时间",
                "value": ny_time.strftime('%Y-%m-%d %H:%M:%S'),
                "inline": True
            },
            {
                "name": "📈 符合条件",
                "value": f"{total_count} 只" + (f" (显示前20条)" if total_count > 20 else ""),
                "inline": True
            }
        ],
        "footer": {
            "text": "TDindicator AIdata Analyst report"
        },
        "timestamp": ny_time.isoformat()
    }
    
    # 趋势变化emoji映射
    trend_emoji = {
        'improved': '⬆️',
        'weakened': '⬇️',
        'unchanged': '➡️'
    }
    
    # 添加股票数据字段
    stocks_text = ""
    for idx, result in enumerate(top_20, 1):
        symbol = result['symbol']
        new_summary = result.get('new_summary', {})
        old_summary = result.get('old_summary', {})
        trend_changes = result.get('trend_changes', {})
        
        # 获取新批次的四个维度得分
        total_score = new_summary.get('总趋势', {}).get('value', 0)
        main_trend = new_summary.get('MainTrend', {}).get('value', 0)
        wave = new_summary.get('Wave', {}).get('value', 0)
        htf = new_summary.get('HTFTrend', {}).get('value', 0)
        
        # 获取旧批次的总分用于显示变化
        old_total_score = old_summary.get('总趋势', {}).get('value', 0)
        
        # 格式化数值
        try:
            total_score = float(total_score)
            old_total_score = float(old_total_score)
            score_change = total_score - old_total_score
        except (ValueError, TypeError):
            total_score = 0
            old_total_score = 0
            score_change = 0
        
        try:
            main_trend = float(main_trend)
        except (ValueError, TypeError):
            main_trend = 0
        
        try:
            wave = float(wave)
        except (ValueError, TypeError):
            wave = 0
        
        try:
            htf = float(htf)
        except (ValueError, TypeError):
            htf = 0
        
        # 使用emoji增强显示
        rank_emoji = "🥇" if idx == 1 else "🥈" if idx == 2 else "🥉" if idx == 3 else f"{idx}."
        
        # 显示分数变化
        change_sign = "+" if score_change > 0 else ""
        change_text = f"({change_sign}{score_change:.0f}分: {old_total_score:.0f}→{total_score:.0f})"
        
        stocks_text += f"{rank_emoji} **{symbol}** {change_text}\n"
        stocks_text += f"├ 总分: `{total_score:.0f}` | MainTrend: `{main_trend:.0f}` | Wave: `{wave:.0f}` | HTF: `{htf:.0f}`\n"
        
        # 显示趋势变化
        total_trend_change = trend_emoji.get(trend_changes.get('总趋势', 'unchanged'), '➡️')
        main_trend_change = trend_emoji.get(trend_changes.get('MainTrend', 'unchanged'), '➡️')
        wave_change = trend_emoji.get(trend_changes.get('Wave', 'unchanged'), '➡️')
        htf_change = trend_emoji.get(trend_changes.get('HTFTrend', 'unchanged'), '➡️')
        
        stocks_text += f"└ 趋势: {total_trend_change}总趋势 {main_trend_change}MTS {wave_change}Wave {htf_change}HTF\n"
        
        if idx < len(top_20):
            stocks_text += "\n"
    
    # 将股票数据添加到embed中
    # Discord字段值限制为1024字符
    if len(stocks_text) <= 1024:
        embed["fields"].append({
            "name": "🎯 批次对比结果（按总分降序）",
            "value": stocks_text,
            "inline": False
        })
    else:
        # 如果太长，分成多个字段
        chunk_size = 1024
        chunks = [stocks_text[i:i+chunk_size] for i in range(0, len(stocks_text), chunk_size)]
        for i, chunk in enumerate(chunks[:3]):  # 最多3个字段
            embed["fields"].append({
                "name": f"🎯 批次对比结果 (第{i+1}部分)" if i > 0 else "🎯 批次对比结果（按总分降序）",
                "value": chunk,
                "inline": False
            })
    
    return embed

def send_batch_analysis_to_discord(webhook_url, filtered_results, template_name, batch_ts1=None, batch_ts2=None):
    """
    发送批次分析结果到Discord（Embed格式）
    
    Args:
        webhook_url: Discord Webhook URL
        filtered_results: 筛选后的结果列表
        template_name: 模板名称
        batch_ts1: 旧批次时间戳（可选）
        batch_ts2: 新批次时间戳（可选）
    
    Returns:
        (success, message)
    """
    # 格式化为Embed消息
    embed = format_batch_analysis_embed(filtered_results, template_name, batch_ts1, batch_ts2)
    
    if not embed:
        return False, "无符合条件的数据"
    
    # 发送到Discord（使用Embed格式）
    return send_discord_embed(webhook_url, embed)

def send_error_to_discord(webhook_url, error_message):
    """
    发送错误信息到Discord
    
    Args:
        webhook_url: Discord Webhook URL
        error_message: 错误消息
    
    Returns:
        (success, message)
    """
    message = f"⚠️ **错误通知**\n⏰ 时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n```\n{error_message}\n```"
    return send_to_discord(webhook_url, message)

def clean_ai_report(ai_report):
    """
    清理AI报告中的开场白和无关内容
    
    Args:
        ai_report: 原始AI报告
    
    Returns:
        清理后的报告
    """
    # 常见的开场白模式
    opening_patterns = [
        "好的，根据您提供的数据，我将为您生成一份详细的金融分析报告。",
        "好的，根据您提供的数据，",
        "好的，我将为您生成",
        "好的，",
        "根据提供的技术指标数据，",
        "根据您提供的数据，",
        "以下是详细的分析报告：",
        "以下是分析报告：",
        "让我为您生成",
    ]
    
    # 去除开场白
    cleaned = ai_report
    for pattern in opening_patterns:
        if cleaned.startswith(pattern):
            cleaned = cleaned[len(pattern):].strip()
    
    # 去除第一段如果是开场白
    lines = cleaned.split('\n')
    if lines and len(lines[0]) < 100 and any(phrase in lines[0] for phrase in ["根据", "好的", "分析报告", "以下"]):
        cleaned = '\n'.join(lines[1:]).strip()
    
    return cleaned

def send_ai_report_to_discord(webhook_url, symbol, batch_time, interpretation_text, ai_report):
    """
    发送AI分析报告到Discord（Embed格式）
    
    Args:
        webhook_url: Discord Webhook URL
        symbol: 股票代码
        batch_time: 批次时间（字符串格式）
        interpretation_text: 数据解读文本
        ai_report: AI生成的分析报告
    
    Returns:
        (success, message)
    """
    if not webhook_url:
        return False, "未配置Discord Webhook URL"
    
    try:
        # 清理AI报告中的开场白
        cleaned_report = clean_ai_report(ai_report)
        
        # 获取纽约时间
        utc_now = datetime.now(pytz.UTC)
        ny_time = utc_now.astimezone(pytz.timezone('America/New_York'))
        
        # 分割AI报告为多个字段（Discord Embed字段有1024字符限制）
        # 将报告按段落分割
        report_parts = cleaned_report.split('\n\n')
        
        # 创建Embed
        embed = {
            "title": f"🤖 AI智能分析报告 - {symbol}",
            "color": 0x5865F2,  # Discord蓝色
            "fields": [],
            "footer": {
                "text": "TDindicator AIdata Analyst report"
            },
            "timestamp": ny_time.isoformat()
        }
        
        # 添加基本信息
        embed["fields"].append({
            "name": "📊 股票代码",
            "value": symbol,
            "inline": True
        })
        
        embed["fields"].append({
            "name": "⏰ 批次时间",
            "value": batch_time,
            "inline": True
        })
        
        # 添加AI报告内容
        # Discord Embed字段值限制为1024字符，描述限制为4096字符
        # 我们使用description字段来存放完整报告
        if len(cleaned_report) <= 4096:
            embed["description"] = cleaned_report
        else:
            # 如果报告太长，截取前4000字符并添加省略号
            embed["description"] = cleaned_report[:4000] + "\n\n... (报告过长，已截断)"
        
        # 发送到Discord
        return send_discord_embed(webhook_url, embed)
    
    except Exception as e:
        return False, f"发送失败: {str(e)}"

def send_screener_notification(webhook_url, image_path, top10_symbols, total_stocks, source='main', indicators_data=None):
    """
    发送Screener结果到Discord（带图片和指标数据）
    与原TypeScript实现保持一致
    
    Args:
        webhook_url: Discord Webhook URL
        image_path: 表格图片路径
        top10_symbols: Top 10股票代码列表
        total_stocks: 总股票数
        source: 数据源 (main/tdindicator/short/short15)
        indicators_data: Top 10股票的指标数据 (Dict[symbol -> indicator_values])
    
    Returns:
        (success, message)
    """
    import os
    
    if not webhook_url:
        return False, "未配置Discord Webhook URL"
    
    try:
        if not os.path.exists(image_path):
            return False, f"图片文件不存在: {image_path}"
        
        # 获取当前日期和纽约时间
        current_date = datetime.now().strftime('%Y-%m-%d')
        utc_now = datetime.now(pytz.UTC)
        ny_time = utc_now.astimezone(pytz.timezone('America/New_York'))
        ny_time_str = ny_time.strftime('%H:%M')
        
        # 根据source创建特定标题
        source_titles = {
            'main': 'TD AI Scanner 1H (long)',
            'tdindicator': 'TD AI Scanner 15M (swing long)',
            'short': 'TD AI Scanner 1H (short)',
            'short15': 'TD AI Scanner 15M (swing short)'
        }
        source_title = source_titles.get(source, 'TD AI Scanner 1H (long)')
        
        # 准备multipart/form-data - 只上传表格图片
        files = {}
        
        # 添加stock table图片
        with open(image_path, 'rb') as f:
            files['files[0]'] = ('stock-table.png', f.read(), 'image/png')
        
        # 构建description（包含指标数据）
        description_parts = [
            f'**{total_stocks} stocks** scanned at **{ny_time_str} NY time**\n'
        ]
        
        # 如果有指标数据，添加Top 10指标信息
        if indicators_data and len(indicators_data) > 0:
            description_parts.append('**📊 Top 10 Indicators (60m)**')
            for idx, symbol in enumerate(top10_symbols[:10], 1):
                ind_data = indicators_data.get(symbol)
                if ind_data:
                    total_score = ind_data.get('total_score', 'N/A')
                    main_trend = ind_data.get('main_trend', 'N/A')
                    wave = ind_data.get('wave', 'N/A')
                    htf = ind_data.get('htf', 'N/A')
                    wavevalue = ind_data.get('wavevalue', 'N/A')
                    
                    # WAVE AIHA 和 WAVE AIMA (1=bullish, -1=bearish)
                    wave_aiha_val = ind_data.get('wave_aiha')
                    wave_aima_val = ind_data.get('wave_aima')
                    
                    wave_aiha = 'bullish' if wave_aiha_val == 1 else 'bearish' if wave_aiha_val == -1 else 'N/A'
                    wave_aima = 'bullish' if wave_aima_val == 1 else 'bearish' if wave_aima_val == -1 else 'N/A'
                    
                    description_parts.append(
                        f'`{idx:2d}. {symbol:6s}` 总分: {total_score} | MTS: {main_trend} | Wave: {wave} | HTF: {htf} | wavevalue: {wavevalue}'
                    )
                    description_parts.append(
                        f'    └ WAVE AIHA: {wave_aiha} | WAVE AIMA: {wave_aima}'
                    )
                else:
                    description_parts.append(f'`{idx:2d}. {symbol:6s}` (数据采集中...)')
            description_parts.append('')  # 空行
        
        description_parts.extend([
            '⚠️ **免责声明**',
            '本列表为SP500&NQ100中初选，自行通过TDbot指标确认趋势，寻找最佳入场点，切勿依据此列表盲目入场。\n',
            '💡 **使用指南**',
            '使用TD AIassistant的chart-request功能查看各种级别的趋势和OB&mongeyflow状态。\n',
            '📝 **命令格式示例**',
            '`CT NVDA,1h;OB NVDA,15m`'
        ])
        
        # 创建embed（不包含thumbnail，去掉右上角头像）
        embed = {
            'title': f'📊 {source_title} - {current_date}',
            'description': '\n'.join(description_parts),
            'color': 0x5865F2,
            'image': {
                'url': 'attachment://stock-table.png'
            },
            'timestamp': datetime.now().isoformat()
        }
        
        # 准备payload
        payload = {
            'username': 'TD AIassistant',
            'embeds': [embed]
        }
        
        # 发送请求（multipart/form-data）
        import requests
        
        # 构建files字典
        files_dict = {
            key: (filename, content, mimetype)
            for key, (filename, content, mimetype) in files.items()
        }
        
        # 添加payload_json
        files_dict['payload_json'] = (None, json.dumps(payload), 'application/json')
        
        response = requests.post(
            webhook_url,
            files=files_dict,
            timeout=30
        )
        
        if response.status_code in [200, 204]:
            return True, f"成功发送 {total_stocks} 只股票的表格图片到Discord"
        else:
            error_text = response.text
            return False, f"Discord webhook失败: {response.status_code} - {error_text}"
            
    except Exception as e:
        return False, f"发送失败: {str(e)}"


def send_table_notification(webhook_url, image_path, top10_symbols, total_stocks, source='main'):
    """
    发送表格图片和Top 10列表（第一阶段通知）
    
    Args:
        webhook_url: Discord Webhook URL
        image_path: 表格图片路径
        top10_symbols: Top 10股票代码列表
        total_stocks: 总股票数
        source: 数据源 (main/tdindicator/short/short15)
    
    Returns:
        (success, message)
    """
    import os
    
    if not webhook_url:
        return False, "未配置Discord Webhook URL"
    
    try:
        if not os.path.exists(image_path):
            return False, f"图片文件不存在: {image_path}"
        
        # 获取当前日期和纽约时间
        current_date = datetime.now().strftime('%Y-%m-%d')
        utc_now = datetime.now(pytz.UTC)
        ny_time = utc_now.astimezone(pytz.timezone('America/New_York'))
        ny_time_str = ny_time.strftime('%H:%M')
        
        # 根据source创建特定标题
        source_titles = {
            'main': 'TD AI Scanner 1H (long)',
            'tdindicator': 'TD AI Scanner 15M (swing long)',
            'short': 'TD AI Scanner 1H (short)',
            'short15': 'TD AI Scanner 15M (swing short)'
        }
        source_title = source_titles.get(source, 'TD AI Scanner 1H (long)')
        
        # 准备multipart/form-data
        files = {}
        
        # 添加stock table图片
        with open(image_path, 'rb') as f:
            files['files[0]'] = ('stock-table.png', f.read(), 'image/png')
        
        # 构建description
        description_parts = [
            f'**{total_stocks} stocks** scanned at **{ny_time_str} NY time**\n',
            '⚠️ **免责声明**',
            '本列表为SP500&NQ100中初选，',
            '自行通过TDbot指标确认趋势，',
            '寻找最佳入场点，',
            '切勿依据此列表盲目入场。'
        ]
        
        # 创建embed
        embed = {
            'title': f'📊 {source_title} - {current_date}',
            'description': '\n'.join(description_parts),
            'color': 0x5865F2,
            'image': {
                'url': 'attachment://stock-table.png'
            },
            'timestamp': datetime.now().isoformat()
        }
        
        # 准备payload
        payload = {
            'username': 'TD AIassistant',
            'embeds': [embed]
        }
        
        # 发送请求
        import requests
        import json
        
        files_dict = {
            key: (filename, content, mimetype)
            for key, (filename, content, mimetype) in files.items()
        }
        files_dict['payload_json'] = (None, json.dumps(payload), 'application/json')
        
        response = requests.post(
            webhook_url,
            files=files_dict,
            timeout=30
        )
        
        if response.status_code in [200, 204]:
            return True, f"成功发送 {total_stocks} 只股票的表格到Discord"
        else:
            return False, f"Discord API返回错误: {response.status_code} - {response.text}"
    
    except Exception as e:
        return False, f"发送失败: {str(e)}"


def send_indicator_update(webhook_url, top10_symbols, indicators_data, source='main'):
    """
    发送指标数据更新（第二阶段通知，美化格式）
    
    Args:
        webhook_url: Discord Webhook URL
        top10_symbols: Top 10股票代码列表
        indicators_data: Top 10股票的指标数据 (Dict[symbol -> indicator_values])
        source: 数据源
    
    Returns:
        (success, message)
    """
    if not webhook_url:
        return False, "未配置Discord Webhook URL"
    
    try:
        # 获取纽约时间
        utc_now = datetime.now(pytz.UTC)
        ny_time = utc_now.astimezone(pytz.timezone('America/New_York'))
        ny_time_str = ny_time.strftime('%H:%M')
        
        # 根据source创建标题
        source_titles = {
            'main': '1H (long)',
            'tdindicator': '15M (swing long)',
            'short': '1H (short)',
            'short15': '15M (swing short)'
        }
        source_title = source_titles.get(source, '1H (long)')
        
        # 创建embed
        embed = {
            'title': f'📊 60分钟指标数据 - {source_title}',
            'color': 0x00D166,  # 绿色表示更新
            'fields': [],
            'footer': {
                'text': 'TD AIassistant AIdata'
            },
            'timestamp': datetime.now().isoformat()
        }
        
        # 为每只股票创建一个字段
        collected_count = 0
        for idx, symbol in enumerate(top10_symbols[:10], 1):
            ind_data = indicators_data.get(symbol)
            
            if ind_data:
                collected_count += 1
                total_score = ind_data.get('total_score', 'N/A')
                main_trend = ind_data.get('main_trend', 'N/A')
                wave = ind_data.get('wave', 'N/A')
                htf = ind_data.get('htf', 'N/A')
                wavevalue = ind_data.get('wavevalue', 'N/A')
                
                # WAVE AIHA 和 WAVE AIMA
                wave_aiha_val = ind_data.get('wave_aiha')
                wave_aima_val = ind_data.get('wave_aima')
                
                wave_aiha = '🟢 bullish' if wave_aiha_val == 1 else '🔴 bearish' if wave_aiha_val == -1 else '⚪ N/A'
                wave_aima = '🟢 bullish' if wave_aima_val == 1 else '🔴 bearish' if wave_aima_val == -1 else '⚪ N/A'
                
                # 创建字段值
                field_value = (
                    f'**Score**: 总分 `{total_score}` | MTS `{main_trend}` | Wave `{wave}` | HTF `{htf}`\n'
                    f'**wavevalue**: `{wavevalue}` | **AIHA**: {wave_aiha} | **AIMA**: {wave_aima}'
                )
                
                embed['fields'].append({
                    'name': f'{idx}. {symbol}',
                    'value': field_value,
                    'inline': False
                })
            else:
                embed['fields'].append({
                    'name': f'{idx}. {symbol}',
                    'value': '⚠️ 数据采集失败',
                    'inline': False
                })
        
        # 添加采集状态摘要
        embed['description'] = f'✅ 成功采集 **{collected_count}/{len(top10_symbols[:10])}** 只股票的指标数据'
        
        # 准备payload
        import requests
        import json
        
        payload = {
            'username': 'TD AIassistant',
            'embeds': [embed]
        }
        
        response = requests.post(
            webhook_url,
            json=payload,
            timeout=30
        )
        
        if response.status_code in [200, 204]:
            return True, f"成功发送 {collected_count}/{len(top10_symbols[:10])} 只股票的指标数据到Discord"
        else:
            return False, f"Discord API返回错误: {response.status_code} - {response.text}"
    
    except Exception as e:
        return False, f"发送失败: {str(e)}"


def send_new_stocks_indicator(webhook_url, new_stocks_list, indicators_data, source='main'):
    """
    发送新股票指标数据（出现次数<3次的股票）
    Discord embed限制为25个fields，自动分批发送
    
    Args:
        webhook_url: Discord Webhook URL
        new_stocks_list: 新股票列表 (List[Dict] with symbol, days, total)
        indicators_data: 股票的指标数据 (Dict[symbol -> indicator_values])
        source: 数据源
    
    Returns:
        (success, message)
    """
    if not webhook_url:
        return False, "未配置Discord Webhook URL"
    
    if not new_stocks_list:
        return True, "没有新股票需要发送"
    
    try:
        # Discord限制：每个embed最多25个fields
        MAX_FIELDS_PER_EMBED = 25
        total_stocks = len(new_stocks_list)
        
        # 如果超过25只，分批发送
        if total_stocks > MAX_FIELDS_PER_EMBED:
            import math
            batches = math.ceil(total_stocks / MAX_FIELDS_PER_EMBED)
            success_count = 0
            
            for batch_num in range(batches):
                start_idx = batch_num * MAX_FIELDS_PER_EMBED
                end_idx = min((batch_num + 1) * MAX_FIELDS_PER_EMBED, total_stocks)
                batch_list = new_stocks_list[start_idx:end_idx]
                
                success, msg = _send_new_stocks_batch(
                    webhook_url, batch_list, indicators_data, source, 
                    batch_num + 1, batches
                )
                
                if success:
                    success_count += len(batch_list)
                else:
                    return False, f"批次{batch_num + 1}发送失败: {msg}"
            
            return True, f"成功分{batches}批发送 {success_count}/{total_stocks} 只新股票的指标数据"
        else:
            # 25只以内，单次发送
            return _send_new_stocks_batch(
                webhook_url, new_stocks_list, indicators_data, source, 1, 1
            )
            
    except Exception as e:
        return False, f"发送失败: {str(e)}"


def _send_new_stocks_batch(webhook_url, batch_list, indicators_data, source, batch_num, total_batches):
    """
    发送单批新股票数据（内部函数）
    """
    try:
        # 获取纽约时间
        utc_now = datetime.now(pytz.UTC)
        ny_time = utc_now.astimezone(pytz.timezone('America/New_York'))
        ny_time_str = ny_time.strftime('%H:%M')
        
        # 根据source创建标题
        source_titles = {
            'main': '1H (long)',
            'tdindicator': '15M (swing long)',
            'short': '1H (short)',
            'short15': '15M (swing short)'
        }
        source_title = source_titles.get(source, '1H (long)')
        
        # 批次标题
        batch_info = f" (批次{batch_num}/{total_batches})" if total_batches > 1 else ""
        
        # 创建embed
        embed = {
            'title': f'🆕 新股票指标数据 - {source_title}{batch_info}',
            'color': 0xFFA500,  # 橙色表示新股票
            'fields': [],
            'footer': {
                'text': 'TD AIassistant AIdata • 新发现'
            },
            'timestamp': datetime.now().isoformat()
        }
        
        # 为每只股票创建一个字段
        collected_count = 0
        for idx, stock_info in enumerate(batch_list, 1):
            symbol = stock_info['symbol']
            days = stock_info['days']
            total = stock_info['total']
            ind_data = indicators_data.get(symbol)
            
            if ind_data:
                collected_count += 1
                total_score = ind_data.get('total_score', 'N/A')
                main_trend = ind_data.get('main_trend', 'N/A')
                wave = ind_data.get('wave', 'N/A')
                htf = ind_data.get('htf', 'N/A')
                wavevalue = ind_data.get('wavevalue', 'N/A')
                
                # WAVE AIHA 和 WAVE AIMA
                wave_aiha_val = ind_data.get('wave_aiha')
                wave_aima_val = ind_data.get('wave_aima')
                
                wave_aiha = '🟢 bullish' if wave_aiha_val == 1 else '🔴 bearish' if wave_aiha_val == -1 else '⚪ N/A'
                wave_aima = '🟢 bullish' if wave_aima_val == 1 else '🔴 bearish' if wave_aima_val == -1 else '⚪ N/A'
                
                # 创建字段值（包含出现次数信息）
                field_value = (
                    f'**出现**: {days}天/{total}次\n'
                    f'**Score**: 总分 `{total_score}` | MTS `{main_trend}` | Wave `{wave}` | HTF `{htf}`\n'
                    f'**wavevalue**: `{wavevalue}` | **AIHA**: {wave_aiha} | **AIMA**: {wave_aima}'
                )
                
                embed['fields'].append({
                    'name': f'{idx}. {symbol}',
                    'value': field_value,
                    'inline': False
                })
            else:
                embed['fields'].append({
                    'name': f'{idx}. {symbol}',
                    'value': f'**出现**: {days}天/{total}次\n⚠️ 数据采集失败',
                    'inline': False
                })
        
        # 添加采集状态摘要
        batch_desc = f"（本批次{len(batch_list)}只）" if total_batches > 1 else ""
        embed['description'] = f'🆕 发现新股票{batch_desc}（出现<3天）\n✅ 成功采集 **{collected_count}/{len(batch_list)}** 只股票的指标数据'
        
        # 准备payload
        import requests
        import json
        
        payload = {
            'username': 'TD AIassistant',
            'embeds': [embed]
        }
        
        response = requests.post(
            webhook_url,
            json=payload,
            timeout=30
        )
        
        if response.status_code in [200, 204]:
            return True, f"成功发送 {collected_count}/{len(batch_list)} 只新股票的指标数据到Discord"
        else:
            return False, f"Discord API返回错误: {response.status_code} - {response.text}"
    
    except Exception as e:
        return False, f"发送失败: {str(e)}"
