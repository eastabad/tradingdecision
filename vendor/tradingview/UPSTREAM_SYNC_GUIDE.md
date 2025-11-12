# 📡 上游库更新监控指南

## 如何知道 @mathieuc/tradingview 有更新？

---

## 🔔 **方法1：npm版本检查（最简单）**

### 手动检查
```bash
# 查看npm上的最新版本
npm view @mathieuc/tradingview version

# 当前vendored版本：3.5.2
# 如果返回 > 3.5.2，说明有更新
```

### 查看版本历史
```bash
# 查看所有发布版本
npm view @mathieuc/tradingview versions --json

# 查看最近5个版本
npm view @mathieuc/tradingview versions | tail -5
```

### 示例输出
```bash
$ npm view @mathieuc/tradingview version
3.5.2  ← 当前是最新

$ npm view @mathieuc/tradingview version
3.6.0  ← 有新版本了！
```

---

## 🔔 **方法2：GitHub监控（推荐）**

### 访问上游仓库
**仓库地址**：https://github.com/Mathieu2301/TradingView-API

### GitHub通知设置
1. **访问仓库** → 点击右上角 "Watch"
2. **选择通知类型**：
   - ✅ **Releases only** - 仅新版本发布
   - 或 **All Activity** - 所有活动

3. **邮件通知**：
   - 新版本发布时GitHub会发送邮件

### 查看Release页面
**直接访问**：https://github.com/Mathieu2301/TradingView-API/releases

**最新Release示例**：
```
v3.5.2 - 2024年12月
- Fixed study creation race condition (#272)
- Improved error handling
```

---

## 🔔 **方法3：RSS订阅（自动化）**

### GitHub Release RSS
```
订阅地址：
https://github.com/Mathieu2301/TradingView-API/releases.atom
```

### 使用RSS阅读器
推荐工具：
- Feedly
- Inoreader
- NewsBlur

**优势**：
- ✅ 自动获取更新通知
- ✅ 无需手动检查
- ✅ 支持移动端

---

## 🔔 **方法4：自动化脚本（高级）**

### 创建定期检查脚本

**scripts/check_upstream_updates.sh**:
```bash
#!/bin/bash

CURRENT_VERSION="3.5.2"
LATEST_VERSION=$(npm view @mathieuc/tradingview version)

echo "当前vendored版本: $CURRENT_VERSION"
echo "npm最新版本: $LATEST_VERSION"

if [ "$CURRENT_VERSION" != "$LATEST_VERSION" ]; then
  echo "⚠️ 发现新版本！"
  echo "访问 https://github.com/Mathieu2301/TradingView-API/releases 查看更新日志"
  exit 1
else
  echo "✅ 已是最新版本"
  exit 0
fi
```

### 使用方法
```bash
chmod +x scripts/check_upstream_updates.sh
./scripts/check_upstream_updates.sh
```

### 添加到cron（定期自动检查）
```bash
# 每周一早上9点检查
0 9 * * 1 /path/to/scripts/check_upstream_updates.sh
```

---

## 🔔 **方法5：GitHub Actions（最自动化）**

### 创建自动检查workflow

**.github/workflows/check-upstream.yml**:
```yaml
name: Check Upstream Updates

on:
  schedule:
    - cron: '0 9 * * 1'  # 每周一早上9点
  workflow_dispatch:      # 手动触发

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - name: Check npm version
        run: |
          CURRENT="3.5.2"
          LATEST=$(npm view @mathieuc/tradingview version)
          
          echo "Current: $CURRENT"
          echo "Latest: $LATEST"
          
          if [ "$CURRENT" != "$LATEST" ]; then
            echo "::warning::New version available: $LATEST"
          fi
      
      - name: Check GitHub releases
        uses: actions/github-script@v6
        with:
          script: |
            const { data: releases } = await github.rest.repos.listReleases({
              owner: 'Mathieu2301',
              repo: 'TradingView-API'
            });
            
            const latest = releases[0];
            console.log('Latest release:', latest.tag_name);
            console.log('Published:', latest.published_at);
```

---

## 📋 **更新决策流程**

### 当发现新版本时

#### 1. 查看更新日志
```
访问：https://github.com/Mathieu2301/TradingView-API/releases
```

#### 2. 评估是否需要更新

| 更新类型 | 是否升级 | 原因 |
|---------|---------|------|
| 🔒 **安全修复** | ✅ 强烈建议 | 安全问题必须修复 |
| 🐛 **关键Bug修复** | ✅ 建议 | 如果影响我们的功能 |
| 🆕 **新功能** | 🤔 可选 | 评估是否需要 |
| 📝 **文档更新** | ❌ 不需要 | 不影响代码 |
| ⚡ **性能优化** | 🤔 可选 | 评估收益 |

#### 3. 更新流程

**如果决定更新**：
```bash
# 1. 备份当前版本
cp -r vendor/tradingview vendor/tradingview.backup-3.5.2

# 2. 安装新版本
npm install @mathieuc/tradingview@3.6.0 --no-save

# 3. 复制新源码
cp -r node_modules/@mathieuc/tradingview/src vendor/tradingview/
cp node_modules/@mathieuc/tradingview/main.js vendor/tradingview/
cp node_modules/@mathieuc/tradingview/README.md vendor/tradingview/
cp -r node_modules/@mathieuc/tradingview/docs vendor/tradingview/
cp -r node_modules/@mathieuc/tradingview/examples vendor/tradingview/

# 4. 更新package.json版本号
# 编辑 vendor/tradingview/package.json
# version: "3.6.0-vendored.1"

# 5. 测试
npm install
npm test  # 如果有测试

# 6. 更新PATCHES.md
# 记录更新日志

# 7. 如果成功，删除备份
rm -rf vendor/tradingview.backup-3.5.2

# 8. 提交到Git
git add vendor/tradingview
git commit -m "chore: update vendored tradingview to 3.6.0"
```

---

## 📊 **推荐监控方案**

### 最小方案（每月手动检查）
```bash
# 每月1号执行
npm view @mathieuc/tradingview version
```

### 推荐方案（GitHub Watch + 季度检查）
1. ✅ GitHub仓库设置Watch（Releases only）
2. ✅ 每季度访问Release页面查看
3. ✅ 有重大更新时再决定是否升级

### 高级方案（自动化 + CI）
1. ✅ GitHub Actions每周自动检查
2. ✅ RSS订阅即时通知
3. ✅ 自动化测试脚本验证兼容性

---

## 🎯 **当前状态记录**

### Vendored版本信息
```
库名称：@mathieuc/tradingview
当前vendored版本：3.5.2-vendored.1
上游版本：3.5.2
vendored日期：2025-11-12
上游仓库：https://github.com/Mathieu2301/TradingView-API
npm包地址：https://www.npmjs.com/package/@mathieuc/tradingview
```

### 下次检查日期
```
建议：2025-12-12（1个月后）
```

---

## 🔖 **快速链接**

- 📦 **npm包页面**：https://www.npmjs.com/package/@mathieuc/tradingview
- 🔖 **GitHub仓库**：https://github.com/Mathieu2301/TradingView-API
- 📄 **Release页面**：https://github.com/Mathieu2301/TradingView-API/releases
- 📡 **RSS订阅**：https://github.com/Mathieu2301/TradingView-API/releases.atom

---

## 💡 **最佳实践**

1. ✅ **保守升级**：不需要追逐最新版本
2. ✅ **关注安全**：安全修复必须升级
3. ✅ **充分测试**：升级后务必测试
4. ✅ **保留备份**：升级前备份旧版本
5. ✅ **记录日志**：在PATCHES.md记录所有更新

---

**总结：推荐使用GitHub Watch + 季度手动检查的方式，既简单又有效！** ✅
