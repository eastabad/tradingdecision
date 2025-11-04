# Webhook信号过滤系统 - 模板文件

## HTML模板文件

### `templates/base.html`
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Webhook Signal Filter{% endblock %}</title>
    <link rel="stylesheet" href="/static/css/style.css">
</head>
<body>
    <nav class="navbar">
        <div class="container">
            <h1>🎯 Webhook Signal Filter</h1>
            <ul class="nav-menu">
                <li><a href="/signals" {% if request.url.path == '/signals' %}class="active"{% endif %}>信号列表</a></li>
                <li><a href="/rules" {% if request.url.path == '/rules' %}class="active"{% endif %}>过滤规则</a></li>
            </ul>
        </div>
    </nav>

    <main class="container">
        {% block content %}{% endblock %}
    </main>

    <footer>
        <div class="container">
            <p>&copy; 2025 Webhook Signal Filter System | <a href="/health" target="_blank">健康检查</a></p>
        </div>
    </footer>

    {% block scripts %}{% endblock %}
</body>
</html>
```

---

### `templates/rules.html`
```html
{% extends "base.html" %}

{% block title %}过滤规则管理 - Webhook Signal Filter{% endblock %}

{% block content %}
<div class="page-header">
    <h2>📋 过滤规则管理</h2>
    <button class="btn btn-primary" onclick="showAddRuleModal()">➕ 添加规则</button>
</div>

<div class="rules-list">
    {% if rules %}
    <table class="data-table">
        <thead>
            <tr>
                <th>ID</th>
                <th>规则名称</th>
                <th>方向</th>
                <th>优先级</th>
                <th>结果</th>
                <th>状态</th>
                <th>创建时间</th>
                <th>操作</th>
            </tr>
        </thead>
        <tbody>
            {% for rule in rules %}
            <tr class="{% if not rule.is_active %}inactive{% endif %}">
                <td>{{ rule.id }}</td>
                <td>
                    <strong>{{ rule.name }}</strong>
                    {% if rule.description %}
                    <br><small class="text-muted">{{ rule.description }}</small>
                    {% endif %}
                </td>
                <td><span class="badge badge-{{ rule.direction }}">{{ rule.direction }}</span></td>
                <td>{{ rule.priority }}</td>
                <td><span class="badge badge-result-{{ rule.result }}">{{ rule.result }}</span></td>
                <td>
                    <label class="switch">
                        <input type="checkbox" {% if rule.is_active %}checked{% endif %} 
                               onchange="toggleRule({{ rule.id }})">
                        <span class="slider"></span>
                    </label>
                </td>
                <td><small>{{ rule.created_at.strftime('%Y-%m-%d %H:%M') }}</small></td>
                <td>
                    <button class="btn btn-sm btn-info" onclick="viewRule({{ rule.id }})">查看</button>
                    <button class="btn btn-sm btn-danger" onclick="deleteRule({{ rule.id }})">删除</button>
                </td>
            </tr>
            {% endfor %}
        </tbody>
    </table>
    {% else %}
    <div class="empty-state">
        <p>📭 还没有过滤规则</p>
        <button class="btn btn-primary" onclick="showAddRuleModal()">创建第一个规则</button>
    </div>
    {% endif %}
</div>

<!-- 添加规则模态框 -->
<div id="addRuleModal" class="modal">
    <div class="modal-content">
        <span class="close" onclick="closeAddRuleModal()">&times;</span>
        <h3>➕ 添加新规则</h3>
        <form id="addRuleForm" onsubmit="addRule(event)">
            <div class="form-group">
                <label for="name">规则名称 *</label>
                <input type="text" id="name" name="name" required placeholder="例如: strongshort-trend">
            </div>
            
            <div class="form-group">
                <label for="description">描述</label>
                <textarea id="description" name="description" rows="2" placeholder="规则说明..."></textarea>
            </div>
            
            <div class="form-row">
                <div class="form-group">
                    <label for="direction">方向 *</label>
                    <select id="direction" name="direction" required>
                        <option value="long">Long (做多)</option>
                        <option value="short">Short (做空)</option>
                    </select>
                </div>
                
                <div class="form-group">
                    <label for="priority">优先级</label>
                    <input type="number" id="priority" name="priority" value="100" min="1">
                </div>
            </div>
            
            <div class="form-group">
                <label for="result">结果 *</label>
                <select id="result" name="result" required>
                    <option value="pass">Pass (通过)</option>
                    <option value="strongpass">Strong Pass (强通过)</option>
                    <option value="reject">Reject (拒绝)</option>
                </select>
            </div>
            
            <div class="form-group">
                <label for="conditions">条件 (JSON格式) *</label>
                <textarea id="conditions" name="conditions" rows="6" required 
                          placeholder='[{"field": "Final_maintrendScore", "operator": "<=", "value": -4}]'></textarea>
                <small class="text-muted">
                    示例: [{"field": "TSI", "operator": "&lt;", "value": -30}]
                </small>
            </div>
            
            <div class="form-group">
                <label>
                    <input type="checkbox" name="is_active" checked> 启用此规则
                </label>
            </div>
            
            <div class="form-actions">
                <button type="button" class="btn btn-secondary" onclick="closeAddRuleModal()">取消</button>
                <button type="submit" class="btn btn-primary">创建规则</button>
            </div>
        </form>
    </div>
</div>

{% endblock %}

{% block scripts %}
<script>
function showAddRuleModal() {
    document.getElementById('addRuleModal').style.display = 'block';
}

function closeAddRuleModal() {
    document.getElementById('addRuleModal').style.display = 'none';
    document.getElementById('addRuleForm').reset();
}

async function addRule(event) {
    event.preventDefault();
    const form = event.target;
    const formData = new FormData(form);
    
    try {
        const response = await fetch('/rules/add', {
            method: 'POST',
            body: formData
        });
        
        if (response.ok) {
            alert('✅ 规则创建成功！');
            window.location.reload();
        } else {
            const error = await response.text();
            alert('❌ 创建失败: ' + error);
        }
    } catch (error) {
        alert('❌ 请求失败: ' + error.message);
    }
}

async function toggleRule(ruleId) {
    try {
        const response = await fetch(`/rules/${ruleId}/toggle`, {
            method: 'POST'
        });
        
        if (response.ok) {
            const data = await response.json();
            console.log(`规则 ${ruleId} 状态已更新: ${data.is_active}`);
        } else {
            alert('❌ 切换失败');
            window.location.reload();
        }
    } catch (error) {
        alert('❌ 请求失败: ' + error.message);
    }
}

async function deleteRule(ruleId) {
    if (!confirm('确定要删除这个规则吗？此操作不可撤销。')) {
        return;
    }
    
    try {
        const response = await fetch(`/rules/${ruleId}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            alert('✅ 规则已删除');
            window.location.reload();
        } else {
            alert('❌ 删除失败');
        }
    } catch (error) {
        alert('❌ 请求失败: ' + error.message);
    }
}

function viewRule(ruleId) {
    // 简单实现：跳转到信号列表页
    window.location.href = '/signals';
}

// 点击模态框外部关闭
window.onclick = function(event) {
    const modal = document.getElementById('addRuleModal');
    if (event.target == modal) {
        closeAddRuleModal();
    }
}
</script>
{% endblock %}
```

---

### `templates/signals.html`
```html
{% extends "base.html" %}

{% block title %}信号处理列表 - Webhook Signal Filter{% endblock %}

{% block content %}
<div class="page-header">
    <h2>📊 信号处理列表</h2>
    <div class="filters">
        <select id="statusFilter" onchange="filterByStatus(this.value)">
            <option value="">所有状态</option>
            <option value="pending" {% if status_filter == 'pending' %}selected{% endif %}>待处理</option>
            <option value="processing" {% if status_filter == 'processing' %}selected{% endif %}>处理中</option>
            <option value="completed" {% if status_filter == 'completed' %}selected{% endif %}>已完成</option>
            <option value="failed" {% if status_filter == 'failed' %}selected{% endif %}>失败</option>
        </select>
    </div>
</div>

<div class="stats-cards">
    <div class="stat-card">
        <h4>总信号数</h4>
        <p class="stat-number">{{ total }}</p>
    </div>
    <div class="stat-card stat-pending">
        <h4>待处理</h4>
        <p class="stat-number">-</p>
    </div>
    <div class="stat-card stat-success">
        <h4>已完成</h4>
        <p class="stat-number">-</p>
    </div>
    <div class="stat-card stat-error">
        <h4>失败</h4>
        <p class="stat-number">-</p>
    </div>
</div>

<div class="signals-list">
    {% if signals %}
    <table class="data-table">
        <thead>
            <tr>
                <th>ID</th>
                <th>股票代码</th>
                <th>动作</th>
                <th>时间框架</th>
                <th>价格</th>
                <th>状态</th>
                <th>决策</th>
                <th>创建时间</th>
                <th>操作</th>
            </tr>
        </thead>
        <tbody>
            {% for signal in signals %}
            <tr class="status-{{ signal.status }}">
                <td>{{ signal.id }}</td>
                <td><strong>{{ signal.ticker }}</strong></td>
                <td>
                    <span class="badge badge-action-{{ signal.action }}">
                        {% if signal.action == 'buy' or signal.action == 'long' %}📈 做多
                        {% elif signal.action == 'sell' or signal.action == 'short' %}📉 做空
                        {% else %}{{ signal.action }}{% endif %}
                    </span>
                </td>
                <td>{{ signal.timeframe }}</td>
                <td>${{ signal.price }}</td>
                <td>
                    <span class="badge badge-status-{{ signal.status }}">
                        {% if signal.status == 'pending' %}⏳ 待处理
                        {% elif signal.status == 'processing' %}🔄 处理中
                        {% elif signal.status == 'completed' %}✅ 已完成
                        {% elif signal.status == 'failed' %}❌ 失败
                        {% else %}{{ signal.status }}{% endif %}
                    </span>
                </td>
                <td>
                    {% if signal.final_decision %}
                    <span class="badge badge-decision-{{ signal.final_decision }}">
                        {{ signal.final_decision }}
                    </span>
                    {% else %}-{% endif %}
                </td>
                <td><small>{{ signal.created_at.strftime('%m-%d %H:%M:%S') }}</small></td>
                <td>
                    <button class="btn btn-sm btn-info" onclick="viewDetail({{ signal.id }})">详情</button>
                </td>
            </tr>
            {% endfor %}
        </tbody>
    </table>
    
    <!-- 分页 -->
    {% if total_pages > 1 %}
    <div class="pagination">
        {% if page > 1 %}
        <a href="?page={{ page - 1 }}{% if status_filter %}&status={{ status_filter }}{% endif %}" class="btn btn-sm">← 上一页</a>
        {% endif %}
        
        <span>第 {{ page }} / {{ total_pages }} 页</span>
        
        {% if page < total_pages %}
        <a href="?page={{ page + 1 }}{% if status_filter %}&status={{ status_filter }}{% endif %}" class="btn btn-sm">下一页 →</a>
        {% endif %}
    </div>
    {% endif %}
    
    {% else %}
    <div class="empty-state">
        <p>📭 暂无信号数据</p>
        <small>等待TradingView发送webhook信号...</small>
    </div>
    {% endif %}
</div>

<!-- 信号详情模态框 -->
<div id="signalDetailModal" class="modal">
    <div class="modal-content">
        <span class="close" onclick="closeDetailModal()">&times;</span>
        <h3>📊 信号详情</h3>
        <div id="signalDetailContent">
            加载中...
        </div>
    </div>
</div>

{% endblock %}

{% block scripts %}
<script>
function filterByStatus(status) {
    const url = new URL(window.location);
    if (status) {
        url.searchParams.set('status', status);
    } else {
        url.searchParams.delete('status');
    }
    url.searchParams.set('page', '1'); // 重置到第一页
    window.location.href = url.toString();
}

async function viewDetail(signalId) {
    const modal = document.getElementById('signalDetailModal');
    const content = document.getElementById('signalDetailContent');
    
    modal.style.display = 'block';
    content.innerHTML = '加载中...';
    
    try {
        const response = await fetch(`/api/signals/${signalId}`);
        if (!response.ok) throw new Error('加载失败');
        
        const signal = await response.json();
        
        content.innerHTML = `
            <div class="detail-grid">
                <div class="detail-row"><strong>ID:</strong> ${signal.id}</div>
                <div class="detail-row"><strong>股票代码:</strong> ${signal.ticker}</div>
                <div class="detail-row"><strong>动作:</strong> ${signal.action}</div>
                <div class="detail-row"><strong>时间框架:</strong> ${signal.timeframe}</div>
                <div class="detail-row"><strong>HTF时间框架:</strong> ${signal.htf_timeframe || '-'}</div>
                <div class="detail-row"><strong>价格:</strong> $${signal.price}</div>
                <div class="detail-row"><strong>状态:</strong> ${signal.status}</div>
                <div class="detail-row"><strong>最终决策:</strong> ${signal.final_decision || '-'}</div>
                <div class="detail-row"><strong>决策原因:</strong> ${signal.decision_reason || '-'}</div>
                <div class="detail-row"><strong>创建时间:</strong> ${signal.created_at}</div>
                <div class="detail-row"><strong>更新时间:</strong> ${signal.updated_at || '-'}</div>
            </div>
            
            ${signal.filter_analysis ? `
                <h4>🔍 过滤分析</h4>
                <pre>${JSON.stringify(signal.filter_analysis, null, 2)}</pre>
            ` : ''}
            
            <h4>📦 原始数据</h4>
            <pre>${JSON.stringify(signal.raw_data, null, 2)}</pre>
        `;
    } catch (error) {
        content.innerHTML = `<p class="error">❌ 加载失败: ${error.message}</p>`;
    }
}

function closeDetailModal() {
    document.getElementById('signalDetailModal').style.display = 'none';
}

window.onclick = function(event) {
    const modal = document.getElementById('signalDetailModal');
    if (event.target == modal) {
        closeDetailModal();
    }
}

// 自动刷新（每30秒）
setInterval(() => {
    location.reload();
}, 30000);
</script>
{% endblock %}
```

---

## CSS样式文件

### `static/css/style.css`
```css
/* 全局样式 */
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    background-color: #f5f7fa;
    color: #333;
    line-height: 1.6;
}

.container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 20px;
}

/* 导航栏 */
.navbar {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 1rem 0;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.navbar .container {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.navbar h1 {
    font-size: 1.5rem;
    font-weight: 600;
}

.nav-menu {
    list-style: none;
    display: flex;
    gap: 2rem;
}

.nav-menu a {
    color: white;
    text-decoration: none;
    padding: 0.5rem 1rem;
    border-radius: 4px;
    transition: background 0.3s;
}

.nav-menu a:hover,
.nav-menu a.active {
    background: rgba(255,255,255,0.2);
}

/* 主内容区 */
main {
    padding: 2rem 0;
    min-height: calc(100vh - 200px);
}

/* 页面头部 */
.page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 2rem;
}

.page-header h2 {
    font-size: 2rem;
    color: #2c3e50;
}

/* 按钮 */
.btn {
    padding: 0.6rem 1.2rem;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    font-size: 0.95rem;
    font-weight: 500;
    transition: all 0.3s;
    text-decoration: none;
    display: inline-block;
}

.btn-primary {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
}

.btn-primary:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 8px rgba(102, 126, 234, 0.4);
}

.btn-secondary {
    background: #6c757d;
    color: white;
}

.btn-danger {
    background: #dc3545;
    color: white;
}

.btn-info {
    background: #17a2b8;
    color: white;
}

.btn-sm {
    padding: 0.4rem 0.8rem;
    font-size: 0.85rem;
}

/* 表格 */
.data-table {
    width: 100%;
    background: white;
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.data-table thead {
    background: #f8f9fa;
}

.data-table th {
    padding: 1rem;
    text-align: left;
    font-weight: 600;
    color: #495057;
    border-bottom: 2px solid #dee2e6;
}

.data-table td {
    padding: 1rem;
    border-bottom: 1px solid #f1f3f5;
}

.data-table tr:hover {
    background-color: #f8f9fa;
}

.data-table tr.inactive {
    opacity: 0.6;
}

/* 徽章 */
.badge {
    display: inline-block;
    padding: 0.3rem 0.6rem;
    border-radius: 4px;
    font-size: 0.85rem;
    font-weight: 500;
}

.badge-long, .badge-action-buy, .badge-action-long {
    background: #d4edda;
    color: #155724;
}

.badge-short, .badge-action-sell, .badge-action-short {
    background: #f8d7da;
    color: #721c24;
}

.badge-result-pass {
    background: #d1ecf1;
    color: #0c5460;
}

.badge-result-strongpass {
    background: #d4edda;
    color: #155724;
}

.badge-result-reject {
    background: #f8d7da;
    color: #721c24;
}

.badge-status-pending {
    background: #fff3cd;
    color: #856404;
}

.badge-status-processing {
    background: #d1ecf1;
    color: #0c5460;
}

.badge-status-completed {
    background: #d4edda;
    color: #155724;
}

.badge-status-failed {
    background: #f8d7da;
    color: #721c24;
}

.badge-decision-pass {
    background: #cce5ff;
    color: #004085;
}

.badge-decision-strongpass {
    background: #d4edda;
    color: #155724;
}

.badge-decision-reject {
    background: #f8d7da;
    color: #721c24;
}

/* 开关按钮 */
.switch {
    position: relative;
    display: inline-block;
    width: 50px;
    height: 24px;
}

.switch input {
    opacity: 0;
    width: 0;
    height: 0;
}

.slider {
    position: absolute;
    cursor: pointer;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background-color: #ccc;
    transition: 0.4s;
    border-radius: 24px;
}

.slider:before {
    position: absolute;
    content: "";
    height: 18px;
    width: 18px;
    left: 3px;
    bottom: 3px;
    background-color: white;
    transition: 0.4s;
    border-radius: 50%;
}

input:checked + .slider {
    background-color: #28a745;
}

input:checked + .slider:before {
    transform: translateX(26px);
}

/* 模态框 */
.modal {
    display: none;
    position: fixed;
    z-index: 1000;
    left: 0;
    top: 0;
    width: 100%;
    height: 100%;
    background-color: rgba(0,0,0,0.5);
    animation: fadeIn 0.3s;
}

@keyframes fadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
}

.modal-content {
    background-color: white;
    margin: 5% auto;
    padding: 2rem;
    border-radius: 8px;
    width: 90%;
    max-width: 600px;
    max-height: 80vh;
    overflow-y: auto;
    animation: slideDown 0.3s;
}

@keyframes slideDown {
    from {
        transform: translateY(-50px);
        opacity: 0;
    }
    to {
        transform: translateY(0);
        opacity: 1;
    }
}

.close {
    color: #aaa;
    float: right;
    font-size: 28px;
    font-weight: bold;
    cursor: pointer;
}

.close:hover {
    color: #000;
}

/* 表单 */
.form-group {
    margin-bottom: 1.5rem;
}

.form-group label {
    display: block;
    margin-bottom: 0.5rem;
    font-weight: 500;
    color: #495057;
}

.form-group input[type="text"],
.form-group input[type="number"],
.form-group select,
.form-group textarea {
    width: 100%;
    padding: 0.6rem;
    border: 1px solid #ced4da;
    border-radius: 4px;
    font-size: 0.95rem;
}

.form-group textarea {
    font-family: monospace;
    resize: vertical;
}

.form-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 1rem;
}

.form-actions {
    display: flex;
    justify-content: flex-end;
    gap: 1rem;
    margin-top: 2rem;
}

.text-muted {
    color: #6c757d;
    font-size: 0.85rem;
}

/* 空状态 */
.empty-state {
    text-align: center;
    padding: 4rem 2rem;
    background: white;
    border-radius: 8px;
}

.empty-state p {
    font-size: 1.2rem;
    color: #6c757d;
    margin-bottom: 1rem;
}

/* 统计卡片 */
.stats-cards {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 1rem;
    margin-bottom: 2rem;
}

.stat-card {
    background: white;
    padding: 1.5rem;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.stat-card h4 {
    font-size: 0.9rem;
    color: #6c757d;
    margin-bottom: 0.5rem;
}

.stat-number {
    font-size: 2rem;
    font-weight: 700;
    color: #333;
}

.stat-pending .stat-number { color: #ffc107; }
.stat-success .stat-number { color: #28a745; }
.stat-error .stat-number { color: #dc3545; }

/* 分页 */
.pagination {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 1rem;
    margin-top: 2rem;
    padding: 1rem;
}

/* 详情网格 */
.detail-grid {
    display: grid;
    grid-template-columns: 1fr 2fr;
    gap: 0.5rem;
    margin-bottom: 1.5rem;
}

.detail-row {
    padding: 0.5rem;
    border-bottom: 1px solid #f1f3f5;
}

pre {
    background: #f8f9fa;
    padding: 1rem;
    border-radius: 4px;
    overflow-x: auto;
    font-size: 0.85rem;
}

/* 页脚 */
footer {
    background: #2c3e50;
    color: white;
    padding: 2rem 0;
    text-align: center;
    margin-top: 4rem;
}

footer a {
    color: #3498db;
    text-decoration: none;
}

footer a:hover {
    text-decoration: underline;
}

/* 响应式 */
@media (max-width: 768px) {
    .page-header {
        flex-direction: column;
        gap: 1rem;
    }
    
    .form-row {
        grid-template-columns: 1fr;
    }
    
    .stats-cards {
        grid-template-columns: 1fr;
    }
    
    .data-table {
        font-size: 0.85rem;
    }
    
    .data-table th,
    .data-table td {
        padding: 0.5rem;
    }
}
```

**文档已创建！接下来我将创建数据库脚本...**
