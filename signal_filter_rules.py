"""
信号过滤规则管理模块 - 动态条件配置
类似"数据筛选"页面的灵活规则配置
"""

import os
import logging
import psycopg2
import json
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


def get_db_connection():
    """获取数据库连接"""
    return psycopg2.connect(os.getenv('DATABASE_URL'))


# 操作符列表
OPERATORS = ['>', '<', '=', '>=', '<=', '!=']


def get_available_fields():
    """
    从数据库动态获取所有可用的plot_data字段
    与"数据筛选"页面使用相同的字段列表
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT DISTINCT jsonb_object_keys(plot_data) as field_name
            FROM indicator_readings
            WHERE plot_data IS NOT NULL
            ORDER BY field_name
        """)
        
        fields = [row[0] for row in cursor.fetchall()]
        
        # 如果数据库为空，返回一些默认字段
        if not fields:
            fields = ['finaltotalScore', 'Final_HTFScore', 'Final_WAVEScore', 'Final_maintrendScore']
        
        return fields
        
    except Exception as e:
        logger.error(f"❌ 获取可用字段失败: {e}")
        # 返回默认字段
        return ['finaltotalScore', 'Final_HTFScore', 'Final_WAVEScore', 'Final_maintrendScore']
    finally:
        cursor.close()
        conn.close()


def create_filter_rule(rule_name: str, conditions: List[Dict], description: str = None, 
                       direction: str = 'long', pass_level: str = 'pass') -> bool:
    """
    创建过滤规则
    
    Args:
        rule_name: 规则名称
        conditions: 条件列表 [{"field": "WaveMatrix", "operator": ">", "value": "0"}]
        description: 规则描述
        direction: 信号方向 ('long' 或 'short')
        pass_level: 放行级别 ('pass' 或 'strong_pass')
        
    Returns:
        是否成功
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO filter_rules 
            (rule_name, description, conditions, direction, pass_level, is_active)
            VALUES (%s, %s, %s, %s, %s, true)
        """, (rule_name, description, json.dumps(conditions), direction, pass_level))
        
        conn.commit()
        logger.info(f"✅ 创建过滤规则: {rule_name} ({direction}/{pass_level}), 条件数: {len(conditions)}")
        return True
        
    except Exception as e:
        conn.rollback()
        logger.error(f"❌ 创建过滤规则失败: {e}")
        return False
    finally:
        cursor.close()
        conn.close()


def get_all_filter_rules(active_only: bool = False) -> List[Dict]:
    """
    获取所有过滤规则
    
    Args:
        active_only: 是否只获取激活的规则
        
    Returns:
        规则列表
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        query = """
            SELECT id, name, description, conditions, is_active,
                   created_at, updated_at, direction, result
            FROM filter_rules
        """
        
        if active_only:
            query += " WHERE is_active = true"
        
        query += " ORDER BY created_at DESC"
        
        cursor.execute(query)
        
        rules = []
        for row in cursor.fetchall():
            rules.append({
                'id': row[0],
                'rule_name': row[1],
                'description': row[2],
                'conditions': row[3] if isinstance(row[3], list) else json.loads(row[3] or '[]'),
                'is_active': row[4],
                'created_at': row[5],
                'updated_at': row[6],
                'direction': row[7] if len(row) > 7 else 'long',
                'pass_level': row[8] if len(row) > 8 else 'pass'  # result列映射为pass_level
            })
        
        return rules
        
    finally:
        cursor.close()
        conn.close()


def update_filter_rule(rule_id: int, rule_name: str = None, conditions: List[Dict] = None, 
                       description: str = None, is_active: bool = None,
                       direction: str = None, pass_level: str = None) -> bool:
    """
    更新过滤规则
    
    Args:
        rule_id: 规则ID
        rule_name: 规则名称
        conditions: 条件列表
        description: 规则描述
        is_active: 是否激活
        direction: 信号方向 ('long' 或 'short')
        pass_level: 放行级别 ('pass' 或 'strong_pass')
        
    Returns:
        是否成功
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        updates = []
        values = []
        
        if rule_name is not None:
            updates.append("rule_name = %s")
            values.append(rule_name)
        
        if conditions is not None:
            updates.append("conditions = %s")
            values.append(json.dumps(conditions))
        
        if description is not None:
            updates.append("description = %s")
            values.append(description)
        
        if is_active is not None:
            updates.append("is_active = %s")
            values.append(is_active)
        
        if direction is not None:
            updates.append("direction = %s")
            values.append(direction)
        
        if pass_level is not None:
            updates.append("pass_level = %s")
            values.append(pass_level)
        
        if not updates:
            return False
        
        updates.append("updated_at = CURRENT_TIMESTAMP")
        values.append(rule_id)
        
        query = f"UPDATE filter_rules SET {', '.join(updates)} WHERE id = %s"
        cursor.execute(query, values)
        
        conn.commit()
        logger.info(f"✅ 更新过滤规则 ID: {rule_id}")
        return True
        
    except Exception as e:
        conn.rollback()
        logger.error(f"❌ 更新过滤规则失败: {e}")
        return False
    finally:
        cursor.close()
        conn.close()


def delete_filter_rule(rule_id: int) -> bool:
    """
    删除过滤规则
    
    Args:
        rule_id: 规则ID
        
    Returns:
        是否成功
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("DELETE FROM filter_rules WHERE id = %s", (rule_id,))
        conn.commit()
        logger.info(f"✅ 删除过滤规则 ID: {rule_id}")
        return True
        
    except Exception as e:
        conn.rollback()
        logger.error(f"❌ 删除过滤规则失败: {e}")
        return False
    finally:
        cursor.close()
        conn.close()


def toggle_filter_rule(rule_id: int, is_active: bool) -> bool:
    """
    切换过滤规则激活状态
    
    Args:
        rule_id: 规则ID
        is_active: 是否激活
        
    Returns:
        是否成功
    """
    return update_filter_rule(rule_id, is_active=is_active)


def evaluate_condition(condition: Dict, indicator_data: Dict) -> bool:
    """
    评估单个条件
    
    Args:
        condition: 条件字典 {"field": "WaveMatrix", "operator": ">", "value": "0"}
        indicator_data: HTF指标数据
        
    Returns:
        是否满足条件
    """
    field = condition.get('field')
    operator = condition.get('operator')
    value = condition.get('value', '')
    threshold_str = str(value).strip() if value is not None else ''
    
    if not field or not operator or not threshold_str:
        return False
    
    # 获取指标值（大小写不敏感）
    actual_value = None
    for key in indicator_data:
        if key.lower() == field.lower():
            actual_value = indicator_data[key]
            break
    
    if actual_value is None:
        return False
    
    # 处理字符串值（如MainTrend）
    if isinstance(actual_value, str):
        actual_str = actual_value.lower()
        threshold_str_lower = threshold_str.lower()
        
        if operator == '=':
            return threshold_str_lower in actual_str or actual_str in threshold_str_lower
        elif operator == '!=':
            return threshold_str_lower not in actual_str and actual_str not in threshold_str_lower
        else:
            # 字符串不支持 >, <, >=, <=
            return False
    
    # 处理数值比较
    try:
        actual_num = float(actual_value)
        threshold_num = float(threshold_str)
        
        if operator == '>':
            return actual_num > threshold_num
        elif operator == '<':
            return actual_num < threshold_num
        elif operator == '=':
            return abs(actual_num - threshold_num) < 0.001  # 浮点数相等判断
        elif operator == '>=':
            return actual_num >= threshold_num
        elif operator == '<=':
            return actual_num <= threshold_num
        elif operator == '!=':
            return abs(actual_num - threshold_num) >= 0.001
        
    except (ValueError, TypeError):
        return False
    
    return False


def check_rule_conditions(conditions: List[Dict], indicator_data: Dict) -> bool:
    """
    检查规则的所有条件是否满足（AND逻辑）
    
    Args:
        conditions: 条件列表
        indicator_data: HTF指标数据
        
    Returns:
        是否所有条件都满足
    """
    if not conditions:
        # 空条件规则自动匹配
        return True
    
    # 检查所有条件（AND逻辑）
    for condition in conditions:
        if not evaluate_condition(condition, indicator_data):
            return False
    
    return True


def apply_filter_rules(indicator_data: Dict, direction: str) -> Dict:
    """
    应用所有激活的过滤规则
    
    Args:
        indicator_data: HTF指标数据
        direction: 信号方向
        
    Returns:
        过滤结果字典 {
            'passed': bool,
            'matched_rules': List[str],  # 匹配规则名称列表
            'matched_rules_info': List[Dict],  # 匹配规则详细信息 [{'name': str, 'pass_level': str}]
            'failed_rules': List[str],
            'reason': str
        }
    """
    rules = get_all_filter_rules(active_only=True)
    
    if not rules:
        # 没有规则，默认通过
        return {
            'passed': True,
            'matched_rules': [],
            'failed_rules': [],
            'decision': 'pass',
            'reason': '没有配置过滤规则，默认通过'
        }
    
    if not indicator_data:
        return {
            'passed': False,
            'matched_rules': [],
            'failed_rules': ['缺少HTF指标数据'],
            'decision': 'reject',
            'reason': '无法获取HTF指标数据'
        }
    
    matched_rules = []
    matched_rules_info = []  # 包含规则名称和pass_level的详细信息
    failed_rules = []
    
    # 逐个检查规则
    for rule in rules:
        rule_name = rule['rule_name']
        rule_direction = rule.get('direction', '').lower()
        rule_pass_level = rule.get('pass_level', 'pass')
        conditions = rule['conditions']
        
        # 只检查匹配当前direction的规则
        if rule_direction and rule_direction != direction.lower():
            continue
        
        if not conditions:
            # 空条件规则自动匹配
            matched_rules.append(rule_name)
            matched_rules_info.append({
                'name': rule_name,
                'pass_level': rule_pass_level
            })
            continue
        
        # 检查该规则的所有条件（AND关系）
        all_conditions_met = True
        failed_conditions = []
        
        for condition in conditions:
            if not evaluate_condition(condition, indicator_data):
                all_conditions_met = False
                field = condition.get('field', '')
                operator = condition.get('operator', '')
                value = condition.get('value', '')
                failed_conditions.append(f"{field} {operator} {value}")
        
        if all_conditions_met:
            matched_rules.append(rule_name)
            matched_rules_info.append({
                'name': rule_name,
                'pass_level': rule_pass_level
            })
        else:
            failed_rules.append(f"{rule_name}: {', '.join(failed_conditions)}")
    
    # 决定最终结果
    if matched_rules:
        return {
            'passed': True,
            'matched_rules': matched_rules,
            'matched_rules_info': matched_rules_info,
            'failed_rules': failed_rules,
            'reason': f"匹配规则: {', '.join(matched_rules)}"
        }
    else:
        return {
            'passed': False,
            'matched_rules': [],
            'matched_rules_info': [],
            'failed_rules': failed_rules,
            'reason': "未匹配任何规则"
        }


if __name__ == '__main__':
    # 测试
    logging.basicConfig(level=logging.INFO)
    
    print("=== 信号过滤规则管理测试（动态条件） ===\n")
    
    # 测试创建规则
    print("1. 创建测试规则")
    test_conditions = [
        {"field": "WaveMatrix", "operator": ">", "value": "0"},
        {"field": "MainTrend", "operator": "=", "value": "uptrend"}
    ]
    create_filter_rule(
        rule_name="强势上涨",
        description="WaveMatrix > 0 且 MainTrend为uptrend",
        conditions=test_conditions
    )
    
    # 获取所有规则
    print("\n2. 获取所有规则")
    rules = get_all_filter_rules()
    for rule in rules:
        print(f"  - {rule['rule_name']}: {len(rule['conditions'])}个条件")
        for cond in rule['conditions']:
            print(f"    • {cond['field']} {cond['operator']} {cond['value']}")
    
    # 测试应用规则
    print("\n3. 测试应用规则")
    test_data = {
        'WaveMatrix': 0.5,
        'MainTrend': 'uptrend'
    }
    result = apply_filter_rules(test_data, 'long')
    print(f"  结果: {result}")
