<div align="center">

# TalyxTerminal 社区

**开源模块化金融终端 [TalyxTerminal](https://github.com/TalyxTerminal/TalyxTerminal) 的官方开源社区作品库。**

*图表指标 · 量化策略 · 信号与因子 · 资产配置 · 市场筛选器*

[![Catalog CI](https://github.com/TalyxTerminal/tt-community/actions/workflows/catalog.yml/badge.svg)](https://github.com/TalyxTerminal/tt-community/actions/workflows/catalog.yml)
[![社区作品](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FTalyxTerminal%2Ftt-community%2Fcatalog%2Findex.json&query=%24.items.length&label=%E7%A4%BE%E5%8C%BA%E4%BD%9C%E5%93%81&color=ea580c)](https://github.com/TalyxTerminal/tt-community/blob/catalog/CATALOG.zh-CN.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[English](README.md) · **简体中文** · [浏览全部作品目录 →](https://github.com/TalyxTerminal/tt-community/blob/catalog/CATALOG.zh-CN.md) · [TalyxTerminal 主仓库](https://github.com/TalyxTerminal/TalyxTerminal)

</div>

---

<p align="center">
  <a href="https://github.com/TalyxTerminal/tt-community/blob/catalog/CATALOG.zh-CN.md">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/community-discover-dark.webp">
      <source media="(prefers-color-scheme: light)" srcset="assets/community-discover-light.webp">
      <img alt="TalyxTerminal 社区发现页实机界面" src="assets/community-discover-dark.webp">
    </picture>
  </a>
</p>

<p align="center">
  <sub><strong>TalyxTerminal → 社区 → 发现</strong> 实机界面截图（自动跟随你的 GitHub 深色 / 浅色外观切换）。</sub>
</p>

---

## 关于本仓库

**TalyxTerminal 社区**（`tt-community`）是开源本地模块化金融终端 **[TalyxTerminal](https://github.com/TalyxTerminal/TalyxTerminal)** 的官方公共社区内容库，直接驱动客户端内置的 **社区 → 发现** 页面。

仓库内每件作品均为纯文本开源源码，配套中英说明与深浅双色实拍预览图；所有投稿由 GitHub Actions 自动校验并发布，客户端导入前按提交哈希锁定并校验全部文件 SHA-256，且导入过程零代码执行。

- **在客户端内使用**：打开 **TalyxTerminal → 社区 → 发现**，按品类或适用市场浏览、查看源码与方法论，并一键导入到图表或工作区。
- **在 GitHub 网页浏览**：查看由 CI 实时自动生成的完整目录 [**CATALOG.zh-CN.md**](https://github.com/TalyxTerminal/tt-community/blob/catalog/CATALOG.zh-CN.md)（[English Catalog](https://github.com/TalyxTerminal/tt-community/blob/catalog/CATALOG.md)），或直接浏览 [`items/`](items/) 目录源码。

---

## 支持的作品品类

| 模块 | 品类 | 作用域 | 预览形式 | 说明 |
| --- | --- | --- | --- | --- |
| `chart` | `indicator` | 全局（我的指标） | 16:9 深浅双色 WebP | Pine 风格 Python 自定义图表指标 |
| `quant` | `strategy` | 工作区 | 16:9 深浅双色 WebP | 事件驱动量化回测策略 |
| `quant` | `signal` | 工作区 | 16:9 深浅双色 WebP | 截面与时间序列 Alpha 因子 |
| `quant` | `allocation` | 工作区 | 16:9 深浅双色 WebP | 资产配置与风险平价组合模型 |
| `market` | `screener` | 工作区 | 规则摘要卡片 | 条件、公式或 Python 脚本筛选器 |

如需发布包含独立后端进程、自定义面板或数据源的**完整第三方 TalyxTerminal 模块**，请在作者自己的公开仓库发布 GitHub Release，并通过 [第三方模块推荐表单](https://github.com/TalyxTerminal/tt-community/issues/new?template=third-party-module.yml) 提交线索。

---

## 自动化发布与安全机制

每当 Pull Request 合并到 `main` 分支，GitHub Actions 会自动执行全套校验并将生成产物发布到独立的 **`catalog`** 分支，无需人工维护首页目录或索引文件：

- [`catalog/index.json`](https://raw.githubusercontent.com/TalyxTerminal/tt-community/catalog/index.json) —— 供 TalyxTerminal 客户端实时读取的目录索引。
- [`CATALOG.zh-CN.md`](https://github.com/TalyxTerminal/tt-community/blob/catalog/CATALOG.zh-CN.md) 与 [`CATALOG.md`](https://github.com/TalyxTerminal/tt-community/blob/catalog/CATALOG.md) —— 自动生成的双语完整作品目录与精选展示页。
- **完整性与安全保障**：每件作品锁定到最近修改 `items/<id>/` 的精确 `main` 提交哈希（`itemCommit`），并记录 `item.json`、`README.*.md`、预览图及 `files/` 下所有源码文件的 SHA-256 校验和与字节数；TalyxTerminal 在落盘前逐一核对哈希，且在用户显式打开运行前绝不执行导入代码。

---

## 如何投稿

欢迎社区贡献！投稿时只需在 `items/<item-id>/` 下新增作品目录，**不需要修改首页 README 或任何汇总表格**。

1. Fork 本仓库，参照 [CONTRIBUTING.md](CONTRIBUTING.md) 在 `items/<item-id>/` 下添加作品目录。
2. 生成 `item.json` 并在本地执行全套校验（仅需 Python 3.11+ 标准库）：
   ```bash
   python scripts/build_catalog.py --write-items-only
   python scripts/build_catalog.py --check --require-previews
   ```
3. 在本机 TalyxTerminal 中实机预览并测试一键导入：
   ```bash
   python scripts/serve_local.py --port 18987
   # 启动 TalyxTerminal 时设置环境变量：
   #   TALYX_COMMUNITY_FEED=http://127.0.0.1:18987
   ```
4. 向 `main` 提交 Pull Request，CI 将自动完成结构、AST 安全、安全 Markdown、预览图、无私有引用及 SHA-256 校验；合并后自动同步至在线社区。

---

## 开源协议

本仓库构建脚本与文档采用 [MIT 协议](LICENSE)；`items/` 下各社区作品遵循其各自 `meta.json` 声明的开源 SPDX 协议。
