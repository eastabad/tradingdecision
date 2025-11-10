# Screener Discord双频道配置

## 📍 必需的环境变量

Screener系统需要配置两个专用的Discord Webhook：

| 环境变量 | 用途 | 位置 |
|---------|------|------|
| `DISCORD_SCREENER_LONG_WEBHOOK` | Screener频道1 | Replit Secrets 🔒 |
| `DISCORD_SCREENER_SHORT_WEBHOOK` | Screener频道2 | Replit Secrets 🔒 |

**重要**: 
- 这两个webhook与交易信号的 `DISCORD_WEBHOOK_URL` 是**分开的**
- **所有的Screener结果都会同时发送到这两个频道**
- 名字虽然有long/short，但实际上所有screener（无论方向）都会发到两个频道

## 🔧 配置步骤

### 步骤1: 创建Discord Webhook（需要创建2个）

**为频道1创建Webhook**:
1. 打开Discord服务器，选择第一个接收频道（例如 `#screener-alerts-1`）
2. 点击频道名称旁的 **设置齿轮** ⚙️
3. 选择 **"整合"（Integrations）** → **"Webhooks"**
4. 点击 **"新建Webhook"**
5. 命名为 "TradingView Screener 1"
6. **复制Webhook URL** → 保存为 `DISCORD_SCREENER_LONG_WEBHOOK`

**为频道2创建Webhook**:
1. 选择第二个接收频道（例如 `#screener-alerts-2`）
2. 重复上述步骤
3. 命名为 "TradingView Screener 2"
4. **复制Webhook URL** → 保存为 `DISCORD_SCREENER_SHORT_WEBHOOK`

**提示**: 可以是两个不同的频道，也可以是同一个频道的两个webhook（这样会在同一个频道收到两条消息）

### 步骤2: 配置到Replit Secrets

1. 打开Replit左侧工具栏的 **锁图标** 🔒（Secrets）
2. 点击 "New Secret"

**添加第一个Secret**:
- Key: `DISCORD_SCREENER_LONG_WEBHOOK`
- Value: 粘贴Discord频道1的Webhook URL
- 点击保存

**添加第二个Secret**:
- Key: `DISCORD_SCREENER_SHORT_WEBHOOK`
- Value: 粘贴Discord频道2的Webhook URL
- 点击保存

### 步骤3: 验证配置

```bash
# 测试screener（会同时发送到两个频道）
python3 screener_batch_runner.py --name main_long
```

**预期结果**:
```
📤 Sent to Screener频道1 for 'main_long'
📤 Sent to Screener频道2 for 'main_long'
✅ Discord notifications sent to 2/2 channels
```

检查两个Discord频道，应该都收到了通知！

## 📊 发送逻辑

```
运行Screener
    ↓
生成分析结果 + 表格图片
    ↓
同时发送到 → DISCORD_SCREENER_LONG_WEBHOOK（频道1）
            → DISCORD_SCREENER_SHORT_WEBHOOK（频道2）
```

**每个频道都会收到**:
- 📊 表格图片
- 📈 Top 10股票列表
- ⏰ 时间戳
- 📊 总股票数
- 📍 数据源（source）

## 🎯 使用场景

### 场景1: 两个不同的Discord服务器

- 频道1：团队内部Discord服务器
- 频道2：客户/订阅者Discord服务器

### 场景2: 同一服务器的不同频道

- 频道1：`#screener-results`（公开）
- 频道2：`#screener-backup`（私有备份）

### 场景3: 测试和生产分离

- 频道1：`#screener-production`
- 频道2：`#screener-test`

### 场景4: 暂时只用一个频道

如果您暂时只想用一个频道，可以：
- 两个webhook都设置为同一个频道的URL（会收到两条相同的消息）
- 或者只配置一个，另一个留空（会显示警告但不影响运行）

## ⚙️ 运行命令

```bash
# 运行单个screener，发送到两个频道
python3 screener_batch_runner.py --name main_long

# 运行所有启用的screeners
python3 screener_batch_runner.py --all

# 测试模式（不发送Discord通知）
python3 screener_batch_runner.py --name main_long --no-discord
```

## 🔍 日志输出示例

**成功发送到两个频道**:
```
INFO:__main__:📤 Sent to Screener频道1 for 'main_long'
INFO:__main__:📤 Sent to Screener频道2 for 'main_long'
INFO:__main__:✅ Discord notifications sent to 2/2 channels
```

**只配置了一个webhook**:
```
INFO:__main__:📤 Sent to Screener频道1 for 'main_long'
WARNING:__main__:⚠️ DISCORD_SCREENER_SHORT_WEBHOOK not configured
INFO:__main__:✅ Discord notifications sent to 1/2 channels
```

**都未配置**:
```
WARNING:__main__:⚠️ DISCORD_SCREENER_LONG_WEBHOOK not configured
WARNING:__main__:⚠️ DISCORD_SCREENER_SHORT_WEBHOOK not configured
WARNING:__main__:⚠️ No screener webhooks configured
```

## 🛠️ 故障排查

### 问题1: 只收到一条通知

**检查**:
```bash
# 验证两个webhook都配置了
env | grep DISCORD_SCREENER
```

**应该看到**:
```
DISCORD_SCREENER_LONG_WEBHOOK=https://discord.com/api/webhooks/...
DISCORD_SCREENER_SHORT_WEBHOOK=https://discord.com/api/webhooks/...
```

### 问题2: 都没收到通知

**检查**:
1. 确认两个webhook URL都配置正确
2. 在Discord中验证webhook是否仍然有效
3. 查看运行日志是否有错误信息

### 问题3: 收到重复消息

**这是正常的！** 如果您把两个webhook都指向同一个频道，会收到两条相同的消息。

**解决方法**:
- 创建两个不同的频道
- 或者只配置一个webhook，另一个留空

## 📚 相关文档

- 多URL配置: `SCREENER_MULTI_URL_GUIDE.md`
- 快速开始: `QUICK_START_MULTI_URL.md`
- 基础使用: `SCREENER_USAGE.md`

## 💡 提示

1. **测试先行**: 新webhook先用 `--no-discord` 测试scraper功能
2. **命名清晰**: Webhook命名要清楚（如 "Screener Alerts 1"）
3. **定期检查**: 定期验证webhook是否仍然有效
4. **备份URL**: 保存webhook URL到安全位置

