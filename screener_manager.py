#!/usr/bin/env python3
"""
TradingView Screener管理器
集成爬取、分析、通知等功能
"""

import asyncio
import csv
import io
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import json
import pytz
import psycopg2
from PIL import Image, ImageDraw, ImageFont
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_db_connection():
    """获取数据库连接"""
    return psycopg2.connect(os.getenv('DATABASE_URL'))

# 分布式采集器配置（Feature Flag）
USE_DISTRIBUTED_COLLECTOR = os.getenv('USE_DISTRIBUTED_COLLECTOR', 'true').lower() == 'true'
COLLECTOR_PROCESSES = int(os.getenv('COLLECTOR_PROCESSES', '4'))
COLLECTOR_THREADS_PER_PROCESS = int(os.getenv('COLLECTOR_THREADS_PER_PROCESS', '10'))

if USE_DISTRIBUTED_COLLECTOR:
    try:
        from distributed_helpers import collect_indicators_distributed, collect_screener_distributed, collect_all_in_pipeline
        logger.info(f"✅ Unified distributed framework enabled: {COLLECTOR_PROCESSES}P × {COLLECTOR_THREADS_PER_PROCESS}T = {COLLECTOR_PROCESSES*COLLECTOR_THREADS_PER_PROCESS} concurrency")
    except ImportError:
        logger.warning("⚠️ Distributed framework not available, using serial mode")
        USE_DISTRIBUTED_COLLECTOR = False


class ScreenerManager:
    """Screener数据管理器"""
    
    def __init__(self):
        pass
    
    def parse_and_save_stocks(self, csv_data: str, source: str = 'main', direction: str = 'long') -> Tuple[bool, int, List[Dict]]:
        """
        解析CSV数据并保存到数据库
        
        Args:
            csv_data: CSV格式的股票数据
            source: 数据源 (main/tdindicator/short等)
            direction: 方向 (long/short)
        
        Returns:
            (success, record_count, current_stocks)
        """
        try:
            if not csv_data or not csv_data.strip():
                logger.error("CSV data is empty")
                return False, 0, []
            
            # 解析CSV
            reader = csv.DictReader(io.StringIO(csv_data))
            records = list(reader)
            
            if not records:
                logger.warn("No records found in CSV")
                return False, 0, []
            
            logger.info(f"Parsed {len(records)} records from CSV")
            
            # 当前日期（使用纽约时间）
            ny_tz = pytz.timezone('America/New_York')
            ny_now = datetime.now(pytz.UTC).astimezone(ny_tz)
            scrape_date = ny_now.strftime('%Y-%m-%d')
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            inserted_count = 0
            errors = []
            current_stocks = []
            
            for record in records:
                try:
                    # 获取symbol (支持多种字段名)
                    symbol = (record.get('Symbol') or record.get('Ticker') or 
                             record.get('ticker') or record.get('symbol'))
                    
                    if not symbol:
                        logger.warn(f"Skipping record without symbol: {record}")
                        continue
                    
                    symbol = symbol.strip()
                    
                    # 获取rating (支持多种字段名)
                    rating = None
                    for key in record.keys():
                        if 'Rating' in key or 'rating' in key.lower():
                            rating = record[key]
                            break
                    
                    exchange = record.get('Exchange') or record.get('Market')
                    industry = record.get('Industry') or record.get('Sector')
                    
                    # 保存到数据库 (使用ON CONFLICT更新)
                    cursor.execute("""
                        INSERT INTO stock_records 
                        (symbol, exchange, industry, rating, source, direction, scrape_date, raw_data)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                        ON CONFLICT (symbol, scrape_date, source, direction)
                        DO UPDATE SET
                            exchange = EXCLUDED.exchange,
                            industry = EXCLUDED.industry,
                            rating = EXCLUDED.rating,
                            scraped_at = CURRENT_TIMESTAMP,
                            raw_data = EXCLUDED.raw_data
                    """, (
                        symbol,
                        exchange,
                        industry,
                        rating,
                        source,
                        direction,
                        scrape_date,
                        json.dumps(record)
                    ))
                    
                    inserted_count += 1
                    current_stocks.append({
                        'symbol': symbol,
                        'exchange': exchange,
                        'industry': industry,
                        'rating': rating
                    })
                    
                except Exception as e:
                    error_msg = f"Failed to insert {record.get('Symbol', 'unknown')}: {str(e)}"
                    errors.append(error_msg)
                    logger.error(error_msg)
            
            conn.commit()
            cursor.close()
            conn.close()
            
            if inserted_count > 0:
                logger.info(f"✅ Successfully saved {inserted_count} records")
                return True, inserted_count, current_stocks
            else:
                logger.error(f"Failed to insert any records. Errors: {'; '.join(errors)}")
                return False, 0, []
                
        except Exception as e:
            logger.error(f"Parse and save error: {str(e)}")
            return False, 0, []
    
    def clean_old_records(self, source: str = 'main', direction: str = 'long', days: int = 10) -> Tuple[bool, int]:
        """
        清理N个工作日之前的记录
        
        Args:
            source: 数据源
            direction: 方向
            days: 保留最近N个工作日
        
        Returns:
            (success, deleted_count)
        """
        try:
            # 计算N个工作日前的日期（使用纽约时间）
            ny_tz = pytz.timezone('America/New_York')
            ny_today = datetime.now(pytz.UTC).astimezone(ny_tz)
            business_days_back = 0
            current_date = ny_today
            
            while business_days_back < days:
                current_date = current_date - timedelta(days=1)
                if current_date.weekday() < 5:  # 0-4是周一到周五
                    business_days_back += 1
            
            cutoff_date = current_date.strftime('%Y-%m-%d')
            logger.info(f"Cleaning records before {cutoff_date} (keeping last {days} business days, NY time)")
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                DELETE FROM stock_records
                WHERE scrape_date < %s
                  AND source = %s
                  AND direction = %s
            """, (cutoff_date, source, direction))
            
            deleted_count = cursor.rowcount
            conn.commit()
            cursor.close()
            conn.close()
            
            logger.info(f"✅ Deleted {deleted_count} old records")
            return True, deleted_count
            
        except Exception as e:
            logger.error(f"Clean old records error: {str(e)}")
            return False, 0
    
    def analyze_stock_frequency(self, current_stocks: List[Dict], source: str = 'main', 
                                direction: str = 'long', days: int = 10) -> Tuple[bool, List[Dict], List[str]]:
        """
        分析股票出现频率
        
        Args:
            current_stocks: 当前股票列表
            source: 数据源
            direction: 方向
            days: 分析最近N个工作日
        
        Returns:
            (success, sorted_analysis, top10_symbols)
        """
        try:
            if not current_stocks:
                logger.warn("No current stocks to analyze")
                return False, [], []
            
            # 计算日期范围（使用纽约时间）
            ny_tz = pytz.timezone('America/New_York')
            ny_today = datetime.now(pytz.UTC).astimezone(ny_tz)
            business_days_back = 0
            current_date = ny_today
            
            while business_days_back < days:
                current_date = current_date - timedelta(days=1)
                if current_date.weekday() < 5:
                    business_days_back += 1
            
            start_date = current_date.strftime('%Y-%m-%d')
            logger.info(f"Analyzing frequency from {start_date} to today (NY time)")
            
            # 获取当前股票的symbols
            current_symbols = [s['symbol'] for s in current_stocks]
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # 查询历史频率
            placeholders = ','.join(['%s'] * len(current_symbols))
            cursor.execute(f"""
                SELECT 
                    symbol,
                    COUNT(DISTINCT scrape_date) as days_appeared,
                    COUNT(*) as total_appearances
                FROM stock_records
                WHERE scrape_date >= %s
                  AND source = %s
                  AND direction = %s
                  AND symbol IN ({placeholders})
                GROUP BY symbol
            """, [start_date, source, direction] + current_symbols)
            
            frequency_data = cursor.fetchall()
            cursor.close()
            conn.close()
            
            # 创建频率映射
            frequency_map = {row[0]: {'days': row[1], 'total': row[2]} for row in frequency_data}
            
            # 如果是tdindicator或short15，查询HTF计数
            htf_count_map = {}
            if source in ['tdindicator', 'short15']:
                htf_source = 'main' if source == 'tdindicator' else 'short'
                htf_direction = 'long' if source == 'tdindicator' else 'short'
                logger.info(f"Querying HTF ({htf_source}) counts for {source} stocks...")
                
                # 获取所有symbols
                symbols = list(frequency_map.keys())
                
                if symbols:
                    conn_htf = get_db_connection()
                    cursor_htf = conn_htf.cursor()
                    
                    placeholders = ','.join(['%s'] * len(symbols))
                    cursor_htf.execute(f"""
                        SELECT 
                            symbol,
                            COUNT(*) as htf_count
                        FROM stock_records
                        WHERE scrape_date >= %s
                          AND source = %s
                          AND direction = %s
                          AND symbol IN ({placeholders})
                        GROUP BY symbol
                    """, [start_date, htf_source, htf_direction] + symbols)
                    
                    htf_data = cursor_htf.fetchall()
                    cursor_htf.close()
                    conn_htf.close()
                    
                    htf_count_map = {row[0]: row[1] for row in htf_data}
                    logger.info(f"HTF counts retrieved: {len(htf_count_map)} stocks with HTF data")
            
            # 合并当前股票与频率数据
            analysis = []
            for stock in current_stocks:
                symbol = stock['symbol']
                freq = frequency_map.get(symbol, {'days': 1, 'total': 1})
                
                stock_data = {
                    'symbol': symbol,
                    'exchange': stock.get('exchange'),
                    'industry': stock.get('industry'),
                    'daysAppeared': freq['days'],
                    'totalAppearances': freq['total'],
                    'latestRating': stock.get('rating')
                }
                
                # 添加HTF计数（如果是tdindicator或short15）
                if source in ['tdindicator', 'short15']:
                    stock_data['htfCount'] = htf_count_map.get(symbol, 0)
                
                analysis.append(stock_data)
            
            # 排序：优先按天数降序，其次按总次数降序
            sorted_analysis = sorted(analysis, key=lambda x: (x['daysAppeared'], x['totalAppearances']), reverse=True)
            
            # 获取Top 10
            top10_symbols = [s['symbol'] for s in sorted_analysis[:10]]
            
            logger.info(f"✅ Analyzed {len(sorted_analysis)} stocks, Top 10: {', '.join(top10_symbols)}")
            return True, sorted_analysis, top10_symbols
            
        except Exception as e:
            logger.error(f"Frequency analysis error: {str(e)}")
            return False, [], []
    
    def collect_top10_indicators(self, top10_data: List[Dict], 
                                  chart_url: str = 'https://www.tradingview.com/chart/H9T0AnUL/',
                                  timeframe: str = '60',
                                  duration: int = 60) -> Dict[str, Dict]:
        """
        采集Top 10股票的60分钟指标数据
        
        Args:
            top10_data: Top 10股票数据列表（包含symbol和exchange）
            chart_url: TradingView图表URL
            timeframe: 时间周期（默认60分钟）
            duration: 采集时长（秒）
        
        Returns:
            Dict[symbol -> indicator_data]包含score和wavevalue字段
        """
        from tradingview_js_client import TradingViewJSClient
        import os
        
        # 使用多进程采集模块（更稳定，避免多线程的WebSocket并发限制）
        try:
            from multi_url_collector import collect_with_multiple_urls
            from chart_url_manager import get_chart_urls
            
            logger.info("🚀 Using Multi-Process Collector for Screener")
            
            import pytz
            from datetime import datetime
            ny_tz = pytz.timezone('America/New_York')
            batch_timestamp = datetime.now(ny_tz).strftime('%Y-%m-%d %H:%M:%S')
            
            # 获取Chart URLs
            chart_urls = get_chart_urls()
            
            # 执行采集（多进程）
            result = collect_with_multiple_urls(
                stocks=top10_data,
                chart_urls=chart_urls,
                num_processes=min(10, len(chart_urls)),  # 进程数=min(10, URL数)
                timeframe=timeframe,
                duration=duration,
                indicator_filter='@TDindicator ABAD',
                batch_timestamp=batch_timestamp
            )
            
            success = result.get('success', 0)
            total = len(top10_data)
            
            logger.info(f"✅ Multi-Thread Collector: {success}/{total} success, {result.get('elapsed', 0):.1f}s")
            
            # 从数据库读取刚才保存的数据返回给Screener页面
            indicators_data = {}
            try:
                import psycopg2
                conn = psycopg2.connect(os.getenv('DATABASE_URL'))
                cursor = conn.cursor()
                
                # 读取刚才保存的数据（使用更宽松的时间范围：10分钟内）
                logger.info(f"从数据库读取指标数据（batch_timestamp={batch_timestamp}，允许±10分钟偏差）")
                
                for stock in top10_data:
                    symbol = stock['symbol']
                    exchange = stock.get('exchange', 'NASDAQ')
                    full_symbol = f"{exchange}:{symbol}"
                    
                    # 使用宽松的时间范围查询（±10分钟）
                    # 注意：数据库中symbol列只存储股票代码（如"DRI"），不包含交易所前缀
                    cursor.execute("""
                        SELECT plot_data
                        FROM indicator_readings
                        WHERE symbol = %s 
                          AND timeframe = %s
                          AND created_at >= NOW() - INTERVAL '10 minutes'
                        ORDER BY created_at DESC
                        LIMIT 1
                    """, (symbol, timeframe))
                    
                    row = cursor.fetchone()
                    if row:
                        plot_data = row[0]
                        indicator_values = self._extract_indicator_values_from_plot(plot_data)
                        if indicator_values:
                            indicators_data[symbol] = indicator_values
                            logger.debug(f"✅ 读取到 {symbol} 的指标数据")
                        else:
                            logger.warn(f"⚠️ {symbol} 的plot_data无法解析")
                    else:
                        logger.warn(f"⚠️ 数据库中未找到 {full_symbol} 的数据")
                
                cursor.close()
                conn.close()
                
                logger.info(f"✅ 从数据库成功读取 {len(indicators_data)}/{len(top10_data)} 个股票的指标数据")
                
            except Exception as e:
                logger.error(f"Failed to read indicators from database: {e}", exc_info=True)
            
            return indicators_data
            
        except Exception as e:
            logger.error(f"Multi-Thread Collector failed: {e}, falling back to serial mode")
            # 继续使用原有串行逻辑
        
        # 原有串行采集逻辑（向后兼容）
        indicators_data = {}
        
        session_id = os.getenv('TRADINGVIEW_SESSION_ID')
        if not session_id:
            logger.error("TRADINGVIEW_SESSION_ID not configured")
            return indicators_data
        
        client = TradingViewJSClient(session_id=session_id)
        
        logger.info(f"Collecting 60m indicators for Top 10 stocks... (serial mode)")
        
        for idx, stock_data in enumerate(top10_data, 1):
            symbol = stock_data['symbol']
            exchange = stock_data.get('exchange', 'NASDAQ')  # 默认NASDAQ
            
            try:
                logger.info(f"[{idx}/10] Collecting {symbol} ({exchange})...")
                
                # 使用真实的交易所前缀
                full_symbol = f"{exchange}:{symbol}"
                
                # 调用采集接口 - 只采集@TDindicator ABAD指标
                result = client.scrape_custom_indicators(
                    chart_url=chart_url,
                    symbol=full_symbol,
                    timeframe=timeframe,
                    duration=duration,
                    indicator_filter='@TDindicator ABAD'  # 指定采集ABAD指标
                )
                
                if result and isinstance(result, dict):
                    studies = result.get('studies', [])
                    
                    # 提取score和wavevalue数据
                    indicator_values = self._extract_indicator_values(studies)
                    
                    if indicator_values:
                        indicators_data[symbol] = indicator_values
                        logger.info(f"✅ {symbol}: {indicator_values}")
                    else:
                        logger.warn(f"⚠️ {symbol}: No indicator data found")
                else:
                    logger.warn(f"⚠️ {symbol}: Failed to collect data")
                    
            except Exception as e:
                logger.error(f"❌ {symbol}: {str(e)}")
                continue
        
        logger.info(f"Collected indicators for {len(indicators_data)}/{len(top10_data)} stocks")
        return indicators_data
    
    def _extract_indicator_values_from_plot(self, plot_data: Dict) -> Optional[Dict]:
        """
        从数据库的plot_data提取指标值（使用原始字段名）
        
        Args:
            plot_data: 数据库中的plot_data字段（JSONB）
            
        Returns:
            Dict包含映射后的显示字段名
        """
        try:
            result = {
                'total_score': None,
                'main_trend': None,
                'wave': None,
                'htf': None,
                'wavevalue': None,
                'wave_aiha': None,
                'wave_aima': None
            }
            
            # 从原始字段名映射到显示字段名
            if 'finaltotalScore' in plot_data:
                result['total_score'] = round(float(plot_data['finaltotalScore']), 2)
            if 'Final_maintrendScore' in plot_data:
                result['main_trend'] = round(float(plot_data['Final_maintrendScore']), 2)
            if 'Final_WAVEScore' in plot_data:
                result['wave'] = round(float(plot_data['Final_WAVEScore']), 2)
            if 'Final_HTFScore' in plot_data:
                result['htf'] = round(float(plot_data['Final_HTFScore']), 2)
            if 'TSI' in plot_data:
                result['wavevalue'] = round(float(plot_data['TSI']), 2)
            if 'TSIHA' in plot_data:
                result['wave_aiha'] = int(plot_data['TSIHA'])
            if 'TSIMASTATUS' in plot_data:
                result['wave_aima'] = int(plot_data['TSIMASTATUS'])
            
            # 如果至少有一个字段有值，则返回
            if any(v is not None for v in result.values()):
                return result
            return None
            
        except Exception as e:
            logger.error(f"Error extracting values from plot_data: {e}")
            return None
    
    def _extract_indicator_values(self, studies: List[Dict]) -> Optional[Dict]:
        """
        从studies中提取指标值（@TDindicator ABAD指标）
        
        Args:
            studies: 指标数据列表
        
        Returns:
            包含total_score, main_trend, wave, htf, wavevalue, wave_aiha, wave_aima的字典
        """
        result = {
            'total_score': None,
            'main_trend': None,
            'wave': None,
            'htf': None,
            'wavevalue': None,
            'wave_aiha': None,  # TSIHA: 1=bullish, -1=bearish
            'wave_aima': None   # TSIMASTATUS: 1=bullish, -1=bearish
        }
        
        for study in studies:
            plots = study.get('plots', [])
            
            # 查找各个score字段（@TDindicator ABAD的字段名）
            for plot in plots:
                plot_name = plot.get('name', '')
                value = plot.get('value')
                
                if value is None:
                    continue
                
                try:
                    # 提取ABAD指标的score字段
                    if plot_name == 'finaltotalScore':
                        result['total_score'] = round(float(value), 2)
                    elif plot_name == 'Final_maintrendScore':
                        result['main_trend'] = round(float(value), 2)
                    elif plot_name == 'Final_WAVEScore':
                        result['wave'] = round(float(value), 2)
                    elif plot_name == 'Final_HTFScore':
                        result['htf'] = round(float(value), 2)
                    elif plot_name == 'TSI':
                        result['wavevalue'] = round(float(value), 2)
                    elif plot_name == 'TSIHA':
                        # 1=bullish, -1=bearish
                        result['wave_aiha'] = int(value)
                    elif plot_name == 'TSIMASTATUS':
                        # 1=bullish, -1=bearish
                        result['wave_aima'] = int(value)
                except (ValueError, TypeError):
                    continue
        
        # 如果至少有一个字段有值，则返回
        if any(v is not None for v in result.values()):
            return result
        return None
    
    def generate_stock_table_image(self, analysis: List[Dict], top10_symbols: List[str], 
                                   source: str = 'main', direction: str = 'long') -> Tuple[bool, str]:
        """
        生成股票表格图片
        
        Args:
            analysis: 分析结果
            top10_symbols: Top 10股票列表
            source: 数据源
            direction: 方向（long/short）
        
        Returns:
            (success, image_path)
        """
        try:
            if not analysis:
                logger.warn("No analysis data to generate image")
                return False, ''
            
            # 检测是否需要HTF列
            has_htf = source in ['tdindicator', 'short15']
            
            # 图片尺寸配置
            row_height = 35
            header_height = 45
            padding = 15
            font_size = 16
            header_font_size = 18
            
            # 列宽配置 - 根据是否有HTF调整
            col_widths = {
                'rank': 80,
                'symbol': 120,
                'days': 100,
                'total': 100,
            }
            if has_htf:
                col_widths['htf'] = 100
                col_widths['industry'] = 250
            else:
                col_widths['industry'] = 350
            
            width = sum(col_widths.values())
            height = header_height + (len(analysis) * row_height)
            
            # 创建图片
            img = Image.new('RGB', (width, height), 'white')
            draw = ImageDraw.Draw(img)
            
            # 尝试加载字体
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", font_size)
                font_bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", header_font_size)
            except:
                font = ImageFont.load_default()
                font_bold = font
            
            # 绘制表头 - 根据direction选择颜色
            # Long (做多): Blue #5865F2
            # Short (做空): Red #DC143C
            header_color = '#DC143C' if direction == 'short' else '#5865F2'
            draw.rectangle([0, 0, width, header_height], fill=header_color)
            
            # 表头文本
            if has_htf:
                headers = [
                    ('Rank', col_widths['rank'] / 2),
                    ('Symbol', col_widths['rank'] + col_widths['symbol'] / 2),
                    ('Days', col_widths['rank'] + col_widths['symbol'] + col_widths['days'] / 2),
                    ('Total', col_widths['rank'] + col_widths['symbol'] + col_widths['days'] + col_widths['total'] / 2),
                    ('HTF', col_widths['rank'] + col_widths['symbol'] + col_widths['days'] + col_widths['total'] + col_widths['htf'] / 2),
                    ('Industry', col_widths['rank'] + col_widths['symbol'] + col_widths['days'] + col_widths['total'] + col_widths['htf'] + col_widths['industry'] / 2)
                ]
            else:
                headers = [
                    ('Rank', col_widths['rank'] / 2),
                    ('Symbol', col_widths['rank'] + col_widths['symbol'] / 2),
                    ('Days', col_widths['rank'] + col_widths['symbol'] + col_widths['days'] / 2),
                    ('Total', col_widths['rank'] + col_widths['symbol'] + col_widths['days'] + col_widths['total'] / 2),
                    ('Industry', col_widths['rank'] + col_widths['symbol'] + col_widths['days'] + col_widths['total'] + col_widths['industry'] / 2)
                ]
            
            for header_text, x_pos in headers:
                bbox = draw.textbbox((x_pos, header_height / 2), header_text, font=font_bold, anchor='mm')
                draw.text((x_pos, header_height / 2), header_text, fill='white', font=font_bold, anchor='mm')
            
            # 绘制数据行
            for idx, stock in enumerate(analysis):
                y = header_height + (idx * row_height)
                is_top10 = stock['symbol'] in top10_symbols
                
                # 行背景 - 根据是否Top 10和direction选择颜色
                # Long (做多): Peach #FFE5B4
                # Short (做空): Purple #D8BFD8
                if is_top10:
                    bg_color = '#D8BFD8' if direction == 'short' else '#FFE5B4'
                else:
                    bg_color = '#F5F5F5' if idx % 2 == 0 else '#FFFFFF'
                
                draw.rectangle([0, y, width, y + row_height], fill=bg_color)
                
                # 行边框
                draw.rectangle([0, y, width, y + row_height], outline='#E0E0E0', width=1)
                
                # 文本颜色
                text_color = '#2F3136' if is_top10 else '#4F5660'
                row_y = y + row_height / 2
                
                # Rank
                draw.text((col_widths['rank'] / 2, row_y), str(idx + 1), 
                         fill=text_color, font=font, anchor='mm')
                
                # Symbol (bold for top 10)
                symbol_font = font_bold if is_top10 else font
                draw.text((col_widths['rank'] + col_widths['symbol'] / 2, row_y), 
                         stock['symbol'], fill=text_color, font=symbol_font, anchor='mm')
                
                # Days
                draw.text((col_widths['rank'] + col_widths['symbol'] + col_widths['days'] / 2, row_y),
                         str(stock['daysAppeared']), fill=text_color, font=font, anchor='mm')
                
                # Total
                draw.text((col_widths['rank'] + col_widths['symbol'] + col_widths['days'] + col_widths['total'] / 2, row_y),
                         str(stock['totalAppearances']), fill=text_color, font=font, anchor='mm')
                
                # HTF (if applicable)
                if has_htf:
                    htf_count = stock.get('htfCount', 0)
                    draw.text((col_widths['rank'] + col_widths['symbol'] + col_widths['days'] + col_widths['total'] + col_widths['htf'] / 2, row_y),
                             str(htf_count), fill=text_color, font=font, anchor='mm')
                
                # Industry (left-aligned, truncated)
                industry_text = stock.get('industry') or 'N/A'
                max_length = 25 if has_htf else 40
                truncated = industry_text[:max_length - 3] + '...' if len(industry_text) > max_length else industry_text
                industry_x = (col_widths['rank'] + col_widths['symbol'] + col_widths['days'] + col_widths['total'] + 
                             (col_widths['htf'] if has_htf else 0) + padding)
                draw.text((industry_x, row_y), truncated, fill=text_color, font=font, anchor='lm')
            
            # 绘制列边框
            x_pos = 0
            for col_name in col_widths:
                if x_pos > 0:  # Skip first line
                    draw.line([(x_pos, 0), (x_pos, height)], fill='#D0D0D0', width=1)
                x_pos += col_widths[col_name]
            
            # 保存图片
            os.makedirs('/tmp/stock-tables', exist_ok=True)
            timestamp = datetime.now().isoformat().replace(':', '-')
            image_path = f'/tmp/stock-tables/stock-table-{source}-{timestamp}.png'
            img.save(image_path)
            
            logger.info(f"✅ Generated table image: {image_path}")
            return True, image_path
            
        except Exception as e:
            logger.error(f"Generate image error: {str(e)}")
            return False, ''


async def run_full_screener_workflow(screener_url: str, source: str = 'main', 
                                     direction: str = 'long', 
                                     webhook_url: Optional[str] = None,
                                     webhook_urls: Optional[List[str]] = None):
    """
    运行完整的screener工作流
    
    Args:
        screener_url: Screener URL
        source: 数据源
        direction: 方向
        webhook_url: Discord webhook URL (单个，向后兼容)
        webhook_urls: Discord webhook URLs列表（优先使用此参数）
    """
    logger.info("=" * 60)
    logger.info(f"🚀 Starting screener workflow: {source}")
    logger.info("=" * 60)
    
    manager = ScreenerManager()
    
    # 1. 爬取数据
    from screener_scraper import scrape_tradingview_screener
    logger.info("Step 1: Scraping screener...")
    success, csv_data, error = await scrape_tradingview_screener(screener_url)
    
    if not success:
        logger.error(f"❌ Scraping failed: {error}")
        return
    
    logger.info(f"✅ Scraped {len(csv_data)} bytes of CSV data")
    
    # 2. 解析并保存
    logger.info("Step 2: Parsing and saving to database...")
    success, count, current_stocks = manager.parse_and_save_stocks(csv_data, source, direction)
    
    if not success:
        logger.error("❌ Failed to save stocks")
        return
    
    logger.info(f"✅ Saved {count} stocks")
    
    # 3. 清理旧数据
    logger.info("Step 3: Cleaning old records...")
    success, deleted = manager.clean_old_records(source, direction, days=10)
    logger.info(f"✅ Deleted {deleted} old records")
    
    # 4. 频率分析
    logger.info("Step 4: Analyzing frequency...")
    success, analysis, top10 = manager.analyze_stock_frequency(current_stocks, source, direction, days=10)
    
    if not success:
        logger.error("❌ Frequency analysis failed")
        return
    
    logger.info(f"✅ Analyzed {len(analysis)} stocks, Top 10: {', '.join(top10)}")
    
    # 5. 生成图片
    logger.info("Step 5: Generating table image...")
    success, image_path = manager.generate_stock_table_image(analysis, top10, source, direction)
    
    if not success:
        logger.error("❌ Image generation failed")
        return
    
    logger.info(f"✅ Generated image: {image_path}")
    
    # 确定要发送的webhook列表
    target_webhooks = webhook_urls if webhook_urls else ([webhook_url] if webhook_url else [])
    
    # 6. 立即发送第一条Discord通知（表格图片 + Top 10列表）
    if target_webhooks:
        logger.info(f"Step 6: Sending initial Discord notification to {len(target_webhooks)} channels...")
        from discord_screener_notifier import send_table_notification
        
        for idx, url in enumerate(target_webhooks, 1):
            success, msg = send_table_notification(
                webhook_url=url,
                image_path=image_path,
                top10_symbols=top10,
                total_stocks=len(analysis),
                source=source
            )
            
            if success:
                logger.info(f"✅ Channel {idx}/{len(target_webhooks)}: {msg}")
            else:
                logger.error(f"❌ Channel {idx}/{len(target_webhooks)} failed: {msg}")
    
    # 7. 采集Top 10指标数据（60分钟级别）
    logger.info("Step 7: Collecting Top 10 indicators (60m)...")
    # 获取Top 10的完整数据（包含exchange信息）
    top10_data = analysis[:10]
    top10_symbols = [s['symbol'] for s in top10_data]
    indicators_data = manager.collect_top10_indicators(top10_data)
    logger.info(f"✅ Collected {len(indicators_data)}/{len(top10_data)} indicator data")
    
    # 8. 发送第二条Discord通知（指标数据）
    if target_webhooks:
        logger.info(f"Step 8: Sending indicator data update to {len(target_webhooks)} channels...")
        from discord_screener_notifier import send_indicator_update
        
        for idx, url in enumerate(target_webhooks, 1):
            success, msg = send_indicator_update(
                webhook_url=url,
                top10_symbols=top10,
                indicators_data=indicators_data,
                source=source
            )
            
            if success:
                logger.info(f"✅ Channel {idx}/{len(target_webhooks)}: {msg}")
            else:
                logger.error(f"❌ Channel {idx}/{len(target_webhooks)} failed: {msg}")
    
    # 9. 筛选新股票（出现次数<3天）- 已禁用采集
    logger.info("Step 9: 跳过出现次数<3的新股票采集（已优化）")
    new_stocks_list = []
    skipped_count = 0
    for stock in analysis:
        if stock['daysAppeared'] < 3:
            skipped_count += 1
    
    logger.info(f"✅ 跳过 {skipped_count} 只新股票（出现次数<3天），仅采集稳定股票")
    
    # 10. 采集新股票的60分钟指标数据 - 已禁用
    # 说明：为了提高采集效率和稳定性，不再采集出现次数<3的新股票
    # 只采集Top 10和出现次数>=3的股票
    new_indicators_data = {}
    logger.info("✅ 新股票采集已禁用（仅采集稳定股票）")
    
    # 11. 发送第三条Discord通知（新股票指标数据）- 已禁用
    # 由于不再采集新股票数据，此通知也被禁用
    logger.info("✅ 新股票通知已跳过（无新数据）")
    
    logger.info("=" * 60)
    logger.info("🎉 Workflow completed successfully!")
    logger.info("=" * 60)


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python screener_manager.py <screener_url> [source] [webhook_url]")
        sys.exit(1)
    
    url = sys.argv[1]
    source = sys.argv[2] if len(sys.argv) > 2 else 'main'
    webhook = sys.argv[3] if len(sys.argv) > 3 else None
    
    asyncio.run(run_full_screener_workflow(url, source, 'long', webhook))
