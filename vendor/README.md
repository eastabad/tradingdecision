# Vendor Directory

本目录包含项目vendored（本地化）的第三方库，确保项目不受外部依赖变化影响。

## 包含的库

### @vendored/tradingview
- **原始库**: @mathieuc/tradingview@3.5.2
- **上游仓库**: https://github.com/Mathieu2301/TradingView-API
- **Vendored原因**: 
  1. 防止库被删除
  2. 防止恶意修改
  3. 可以修复库内部不完善的实现
- **文档**: 查看 `tradingview/PATCHES.md` 了解详细补丁和维护信息

## 维护指南

### 添加新的vendored库
1. 创建子目录：`vendor/library-name/`
2. 复制源码到子目录
3. 修改package.json标识为vendored版本
4. 创建PATCHES.md文档记录变更
5. 更新根package.json依赖为 `file:./vendor/library-name`

### 更新vendored库
参考各库的PATCHES.md文档中的"上游同步策略"章节。

### 最佳实践
- ✅ 仅vendor关键核心依赖
- ✅ 保持与上游的版本追踪
- ✅ 详细记录所有修改
- ✅ 定期检查上游更新
- ❌ 不要随意修改vendored代码
- ❌ 不要vendor标准库（express, axios等）
