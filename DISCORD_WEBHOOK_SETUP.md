# Discord Webhook配置指南

## 📍 Webhook配置位置

Discord Webhook URL存储在Replit的环境变量中：

**变量名**: `DISCORD_WEBHOOK_URL`

**位置**: Replit Secrets（左侧工具栏的锁图标 🔒）

✅ 当前状态：已配置

## 🔧 如何获取Discord Webhook URL

### 方法1: Discord频道设置

1. **打开Discord服务器**，选择您要接收通知的频道

2. **点击频道名称旁的设置齿轮** ⚙️

3. **选择 "整合"（Integrations）**

4. **点击 "Webhooks"**

5. **点击 "新建Webhook"（New Webhook）**

6. **配置Webhook**：
   - 名称：例如 "TradingView Screener"
   - 频道：选择接收通知的频道
   - 头像：可选

7. **复制Webhook URL**
   - 点击 "复制Webhook URL" 按钮
   - URL格式：`https://discord.com/api/webhooks/[ID]/[TOKEN]`

8. **保存设置**

### 方法2: 使用现有Webhook

如果您已经有Webhook：

1. 打开频道设置 → 整合 → Webhooks
2. 找到现有的Webhook
3. 点击 "复制Webhook URL"

## 🔐 配置到Replit Secrets

### 步骤1: 打开Secrets管理

1. 在Replit左侧工具栏找到 **锁图标** 🔒
2. 点击打开 "Secrets" 面板

### 步骤2: 更新DISCORD_WEBHOOK_URL

如果已存在：
1. 找到 `DISCORD_WEBHOOK_URL`
2. 点击编辑
3. 粘贴新的Webhook URL
4. 保存

如果不存在：
1. 点击 "New Secret"
2. Key: `DISCORD_WEBHOOK_URL`
3. Value: 粘贴您的Webhook URL
4. 保存

### 步骤3: 验证配置

运行测试命令：

```bash
# 测试screener并发送Discord通知
python3 screener_batch_runner.py --name main_long
```

如果配置正确，您会在Discord频道看到通知消息，包括：
- 📊 Screener分析结果表格图片
- 📈 Top 10股票列表
- ⏰ 时间戳
- 📊 总股票数

## 📤 Discord通知格式

通知消息包含：

```
📊 **Screener 分析结果** - [source名称]

⏰ 时间: 2025-11-09 23:57:19
📈 Top 10 股票: LMT, GPN, MELI, CSGP, HON, TTD, TRMB, ON, NTAP, EOG
📊 总股票数: 24

[表格图片附件]
```

## 🔄 多个接收频道配置

如果您想发送到不同的Discord频道：

### 选项1: 使用不同的Webhook（推荐）

在 `screener_config.json` 中为每个screener指定webhook：

```json
{
  "screeners": [
    {
      "name": "long_signals",
      "url": "...",
      "webhook_url": "https://discord.com/api/webhooks/...",  // 可选：覆盖默认webhook
      "enabled": true
    }
  ]
}
```

注意：这需要修改 `screener_batch_runner.py` 来支持每个screener的自定义webhook。

### 选项2: 使用环境变量切换

设置多个webhook环境变量：

```bash
DISCORD_WEBHOOK_URL         # 默认webhook
DISCORD_WEBHOOK_LONG_URL    # 做多信号webhook
DISCORD_WEBHOOK_SHORT_URL   # 做空信号webhook
```

在代码中根据source选择：

```python
webhook_url = os.getenv('DISCORD_WEBHOOK_URL')
if result['source'] == 'short':
    webhook_url = os.getenv('DISCORD_WEBHOOK_SHORT_URL', webhook_url)
```

## 🧪 测试配置

### 快速测试

```bash
# 禁用Discord通知（测试scraper功能）
python3 screener_batch_runner.py --name main_long --no-discord

# 启用Discord通知（完整测试）
python3 screener_batch_runner.py --name main_long
```

### 验证步骤

1. ✅ Screener成功爬取数据
2. ✅ 数据保存到数据库
3. ✅ 生成表格图片
4. ✅ Discord频道收到通知消息
5. ✅ 通知包含图片和Top 10列表

## 🔍 故障排查

### 问题1: 未收到Discord通知

**检查**:
```bash
# 验证webhook URL是否配置
echo $DISCORD_WEBHOOK_URL

# 查看运行日志
python3 screener_batch_runner.py --name main_long
# 应该看到：📤 Discord notification sent
```

**可能原因**:
- Webhook URL未配置或配置错误
- Discord频道权限问题
- Webhook已被删除或禁用

### 问题2: "DISCORD_WEBHOOK_URL not configured"

**解决方法**:
1. 打开Replit Secrets
2. 添加/更新 `DISCORD_WEBHOOK_URL`
3. 粘贴完整的Discord Webhook URL
4. 重新运行screener

### 问题3: Discord API错误

**检查**:
- Webhook URL格式是否正确
- Webhook是否仍然有效（在Discord中验证）
- 图片文件是否存在且可读

**日志示例**:
```
ERROR:__main__:Failed to send Discord notification: 404 Not Found
```

这表示Webhook URL无效，需要重新获取。

## 📚 相关文档

- Discord Webhooks官方文档: https://discord.com/developers/docs/resources/webhook
- Screener使用指南: `SCREENER_USAGE.md`
- 多URL配置: `SCREENER_MULTI_URL_GUIDE.md`

## 💡 最佳实践

1. **命名规范**: Webhook名称应清晰（如 "TradingView Long Signals"）
2. **专用频道**: 为不同类型的信号创建专用Discord频道
3. **测试先行**: 新webhook先用 `--no-discord` 测试scraper，确认无误后再启用通知
4. **备份URL**: 保存webhook URL到安全位置，以防误删
5. **定期检查**: 定期验证webhook是否仍然有效

