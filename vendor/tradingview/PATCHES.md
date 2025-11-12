# TradingView-API Vendored Patches

## 基础信息
- **原始库**: @mathieuc/tradingview@3.5.2
- **上游仓库**: https://github.com/Mathieu2301/TradingView-API
- **Vendored版本**: 3.5.2-vendored.1
- **创建日期**: 2025-11-12
- **备份完整性**: ✅ 100%完整备份（36个原库文件 + 1个PATCHES.md）

## 备份内容清单
- ✅ **src/** - 完整源码（17个文件）
  - client.js, protocol.js, utils.js
  - chart/session.js, chart/study.js, chart/graphicParser.js
  - quote/session.js, quote/market.js
  - classes/PineIndicator.js, BuiltInIndicator.js, PinePermManager.js
  - types.js, miscRequests.js
  
- ✅ **examples/** - 15个示例代码
  - SimpleChart.js, BuiltInIndicator.js
  - MultipleSyncFetch.js（并发示例）
  - UserLogin.js, ReplayMode.js
  - 等等...
  
- ✅ **docs/** - 完整文档
  - DOCS.md（API文档）
  
- ✅ **配置文件**
  - main.js（入口）
  - package.json（依赖配置）
  - README.md（使用说明）
  - .env.sample（环境变量示例）
  - .eslintrc.js（代码规范）
  - vite.config.js（构建配置）
  - .gitattributes（Git配置）

## 为什么Vendor这个库？

### 依赖风险
1. **库删除风险**: npm包可能被作者删除
2. **恶意修改风险**: 库可能被恶意修改
3. **不完善实现**: 库内部存在cleanup机制不完善的问题

### 我们的需求
- 完全控制源码，确保项目长期稳定
- 可以修复库内部不完善的实现
- 不受上游npm包变化影响

## 应用的补丁

### 补丁 #1: Package.json重命名
**文件**: `package.json`
**变更**: 
- 名称从 `@mathieuc/tradingview` 改为 `@vendored/tradingview`
- 版本从 `3.5.2` 改为 `3.5.2-vendored.1`
- 移除devDependencies（项目不需要）

**原因**: 
- 明确标识为vendored版本
- 避免与npm包冲突

---

## 已知的库实现问题（暂未修复）

### 问题 #1: client.end() 缺少cleanup逻辑
**文件**: `src/client.js` (line 292-297)
**问题描述**:
```javascript
// 当前实现
end() {
  return new Promise((cb) => {
    if (this.#ws.readyState) this.#ws.close();  // 仅关闭WebSocket
    cb();  // 立即resolve，不等待
  });
}
```

**存在的问题**:
1. ❌ 没有发送cleanup指令（chart_delete_session, remove_study）
2. ❌ 没有清理this.#sessions对象
3. ❌ 不等待WebSocket真正关闭
4. ❌ 依赖服务器自动清理（可能有延迟）

**我们的解决方案**:
- **不修改库代码**，在应用层使用CleanupConfirmationManager处理
- 原因：当前应用层方案已经非常完善，修改库反而增加维护成本

### 问题 #2: Study删除确认包丢失率高
**问题**: Study.remove()发送删除指令后，60%的确认包会丢失
**我们的解决方案**: CleanupConfirmationManager提供500ms fallback机制

---

## 上游同步策略

### 如何检查上游更新
```bash
# 查看上游最新版本
npm view @mathieuc/tradingview version

# 访问GitHub查看更新日志
# https://github.com/Mathieu2301/TradingView-API/releases
```

### 如何更新vendored版本
1. **评估更新**: 查看上游changelog，判断是否需要更新
2. **备份当前**: `cp -r vendor/tradingview vendor/tradingview.backup`
3. **更新源码**: 
   ```bash
   npm install @mathieuc/tradingview@latest
   cp -r node_modules/@mathieuc/tradingview/src vendor/tradingview/
   cp node_modules/@mathieuc/tradingview/main.js vendor/tradingview/
   ```
4. **重新应用补丁**: 按照本文档重新修改package.json
5. **测试**: 运行完整测试确保兼容性
6. **更新版本号**: 修改vendor/tradingview/package.json版本号

---

## 项目集成

### 根package.json配置
```json
{
  "dependencies": {
    "@vendored/tradingview": "file:./vendor/tradingview",
    "axios": "^1.5.0",
    "jszip": "^3.7.1",
    "ws": "^7.4.3"
  }
}
```

### 代码中的引用
```javascript
// tradingview_service.js
const TradingView = require('@vendored/tradingview');
```

---

## 维护日志

### 2025-11-12: 初始vendoring
- 基于@mathieuc/tradingview@3.5.2创建vendored副本
- 修改package.json标识
- 未修改任何功能代码（应用层方案已足够完善）
