<div align="center">

# TALYX 官方社区作品库

**[TALYX](https://github.com/TalyxTerminal/TalyxTerminal) 官方开源社区目录 — 收录可审查源码的图表指标、量化策略、因子信号、资产配置与市场筛选器。**

[![Catalog CI](https://github.com/TalyxTerminal/tt-community/actions/workflows/catalog.yml/badge.svg)](https://github.com/TalyxTerminal/tt-community/actions/workflows/catalog.yml)
[![精选作品](https://img.shields.io/badge/精选作品-30-ea580c)](#官方精选作品目录共-30-件)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[English](README.md) · **简体中文**

</div>

---

本仓库全部作品均为纯文本开源源码，经由 GitHub Actions 自动校验并发布到 **TALYX → 社区 → 发现**；导入前按提交哈希锁定并校验全部文件 SHA-256，且导入过程零代码执行。

## 精选预览

<table>
<tr>
<td width="50%" valign="top"><a href="items/squeeze-momentum/README.zh-CN.md"><picture><source media="(prefers-color-scheme: dark)" srcset="items/squeeze-momentum/preview.webp"><source media="(prefers-color-scheme: light)" srcset="items/squeeze-momentum/preview-light.webp"><img alt="布林肯特纳压缩动量" src="items/squeeze-momentum/preview.webp"></picture></a><br><strong><a href="items/squeeze-momentum/README.zh-CN.md">布林肯特纳压缩动量</a></strong> · <code>图表指标</code><br><sub>以布林带收窄进入肯特纳通道识别波动率压缩，并用四色线性回归动量柱衡量突破方向与强弱。</sub></td>
<td width="50%" valign="top"><a href="items/dual-momentum-gem/README.zh-CN.md"><picture><source media="(prefers-color-scheme: dark)" srcset="items/dual-momentum-gem/preview.webp"><source media="(prefers-color-scheme: light)" srcset="items/dual-momentum-gem/preview-light.webp"><img alt="全球股票双动量轮动（GEM）" src="items/dual-momentum-gem/preview.webp"></picture></a><br><strong><a href="items/dual-momentum-gem/README.zh-CN.md">全球股票双动量轮动（GEM）</a></strong> · <code>回测策略</code><br><sub>多文件月度 ETF 轮动策略：比较标普 500（SPY）与国际股票（VEU）12 个月相对动量，并以短债（SHY）作为绝对动量门槛，弱势期切换至综合债券（AGG）。</sub></td>
</tr>
<tr>
<td width="50%" valign="top"><a href="items/pit-quality-value-composite/README.zh-CN.md"><picture><source media="(prefers-color-scheme: dark)" srcset="items/pit-quality-value-composite/preview.webp"><source media="(prefers-color-scheme: light)" srcset="items/pit-quality-value-composite/preview-light.webp"><img alt="PIT 质量价值复合因子" src="items/pit-quality-value-composite/preview.webp"></picture></a><br><strong><a href="items/pit-quality-value-composite/README.zh-CN.md">PIT 质量价值复合因子</a></strong> · <code>因子与信号</code><br><sub>公式模式复合基本面因子：用严格无未来点时财务字段将 TTM ROE（质量）与盈利收益率 1 / PE（价值）横截面等权排名合成，默认 15 只高流动性美股大盘池。</sub></td>
<td width="50%" valign="top"><a href="items/all-weather-portfolio/README.zh-CN.md"><picture><source media="(prefers-color-scheme: dark)" srcset="items/all-weather-portfolio/preview.webp"><source media="(prefers-color-scheme: light)" srcset="items/all-weather-portfolio/preview-light.webp"><img alt="全天候宏观资产配置（All Weather）" src="items/all-weather-portfolio/preview.webp"></picture></a><br><strong><a href="items/all-weather-portfolio/README.zh-CN.md">全天候宏观资产配置（All Weather）</a></strong> · <code>资产配置</code><br><sub>经典全天候季度再平衡 ETF 组合：30% US:SPY、40% US:TLT、15% US:IEF、7.5% US:GLD 与 7.5% US:DBC，支持在参数面板直接微调目标配比。</sub></td>
</tr>
</table>

> 预览图会自动跟随你的 GitHub 深色 / 浅色外观切换；TALYX 客户端内每件可视化作品同样配套 16:9 深浅双色实拍图。

---

## 官方精选作品目录（共 30 件）

### 图表指标（14）

| 作品 | 适用市场 | 简介 | 源码 |
| --- | --- | --- | --- |
| [布林肯特纳压缩动量](items/squeeze-momentum/README.zh-CN.md) ★ | 通用 | 以布林带收窄进入肯特纳通道识别波动率压缩，并用四色线性回归动量柱衡量突破方向与强弱。 | [源码](items/squeeze-momentum/files) |
| [RSI 自动背离检测](items/auto-rsi-divergence/README.zh-CN.md) | 通用 | 在 RSI 副图上自动识别摆动高低点，实时连线并标注常规顶背离、底背离及可选隐藏背离。 | [源码](items/auto-rsi-divergence/files) |
| [吊灯 ATR 动态追踪止损](items/chandelier-atr-exit/README.zh-CN.md) | 通用 | 基于滚动最高/最低价加减 N 倍 ATR 构建的吊灯追踪止损线，自动随趋势棘轮抬升并标出多空翻转点。 | [源码](items/chandelier-atr-exit/files) |
| [动态摆动支撑阻力区带](items/dynamic-pivot-sr-zones/README.zh-CN.md) | 通用 | 自动聚合成交密集的多重摆动高低点，按触碰次数与当前价格位置动态绘制关键支撑与阻力水平区带。 | [源码](items/dynamic-pivot-sr-zones/files) |
| [公允价值缺口与摆动结构](items/fvg-swing-structure/README.zh-CN.md) | 通用, 加密, 外汇 | 自动绘制延伸至回补为止的三柱公允价值缺口（FVG）区域，并结合摆动高低点标注结构突破（BOS）与趋势转变（CHoCH）。 | [源码](items/fvg-swing-structure/files) |
| [赫尔双均线趋势云带](items/hull-trend-ribbon/README.zh-CN.md) | 通用 | 由赫尔均线（HMA）及其滞后均线构成低延迟趋势云带，随趋势多空自动切换红绿填充并标注翻转点。 | [源码](items/hull-trend-ribbon/files) |
| [冲量零轴滤波 MACD](items/impulse-macd/README.zh-CN.md) | 通用 | 利用高低点平滑均线构建零轴静默带，结合零滞后双 EMA 过滤震荡期假交叉，突出有效趋势冲量。 | [源码](items/impulse-macd/files) |
| [流动性扫损反转位](items/liquidity-sweep-levels/README.zh-CN.md) | 通用, 加密, 外汇 | 自动识别摆动高低点与等高/等低点流动性位置，在影线刺穿并收回时标注扫损反转信号。 | [源码](items/liquidity-sweep-levels/files) |
| [多周期 EMA 趋势云带](items/mtf-ema-ribbon/README.zh-CN.md) | 通用 | 通过无未来函数跨周期调用，在当前图表叠加可配置或自动匹配大周期的快中慢三线 EMA 趋势云带。 | [源码](items/mtf-ema-ribbon/files) |
| [开盘区间突破目标线](items/opening-range-breakout/README.zh-CN.md) | 美股, 加密, 外汇 | 自动锁定每个交易会话开盘区间的上下边界与中轴，并延伸 1 倍/2 倍目标位与首次突破信号，兼顾分钟线与日线周期。 | [源码](items/opening-range-breakout/files) |
| [SSL 高低均线趋势通道](items/ssl-trend-channel/README.zh-CN.md) | 通用 | 由最高价均线与最低价均线交叉翻转形成的 SSL 趋势通道，附带多空填色与方向切换圆点。 | [源码](items/ssl-trend-channel/files) |
| [供需订单块区域](items/supply-demand-order-blocks/README.zh-CN.md) | 通用, 加密, 外汇 | 自动捕捉强冲量突破前的最后一根反向 K 线并延伸为需求/供给区块，随行情自动标注回测与失效状态。 | [源码](items/supply-demand-order-blocks/files) |
| [VWAP 标准差通道](items/vwap-zscore-bands/README.zh-CN.md) | 通用, 美股, 加密 | 按日/周/月会话自动锚定的成交量加权均价（VWAP）中轴，叠加 ±1σ / ±2σ / ±3σ 成交量加权标准差通道与浅色分层填充。 | [源码](items/vwap-zscore-bands/files) |
| [波浪趋势振荡器](items/wavetrend-oscillator/README.zh-CN.md) | 通用 | 基于典型价双重平滑计算的 WT1/WT2 通道，附带超买超卖区域、动量差值柱与金叉死叉圆点。 | [源码](items/wavetrend-oscillator/files) |

### 量化策略（6）

| 作品 | 适用市场 | 简介 | 源码 |
| --- | --- | --- | --- |
| [全球股票双动量轮动（GEM）](items/dual-momentum-gem/README.zh-CN.md) ★ | 美股 | 多文件月度 ETF 轮动策略：比较标普 500（SPY）与国际股票（VEU）12 个月相对动量，并以短债（SHY）作为绝对动量门槛，弱势期切换至综合债券（AGG）。 | [源码](items/dual-momentum-gem/files) |
| [A 股无未来 PIT 质量价值月度轮动](items/ashare-pit-quality-value/README.zh-CN.md) | A 股 | 在 15 只沪深 300 高流动性蓝筹代表池中，每月使用严格无未来 PIT ROE 与市盈率倒数综合打分精选前 N 只等权轮动，完整遵守 A 股 T+1、百股整手与无做空规则。 | [源码](items/ashare-pit-quality-value/files) |
| [Connors 2 日 RSI 趋势回调择时](items/connors-rsi2-pullback/README.zh-CN.md) | 美股, A 股 | 单标的纯多头择时策略：仅在价格站上 200 日均线且 2 日 RSI 跌破 10 时低吸，收盘重回 5 日均线上方平仓，并输出指标线供图表研究图层叠加。 | [源码](items/connors-rsi2-pullback/files) |
| [永续合约趋势与资金费率拥挤过滤](items/perp-funding-trend-filter/README.zh-CN.md) | 加密 | 基于 4 小时 BTC USDT 永续合约的均线趋势策略：实时读取真实 8 小时资金费率，在多空极端拥挤时自动降仓并过滤追高/杀跌。 | [源码](items/perp-funding-trend-filter/files) |
| [海龟唐奇安通道 ATR 突破](items/turtle-atr-breakout/README.zh-CN.md) | 加密, 外汇 | 经典 20 日高点突破开多、10 日低点平仓，按 ATR 倒数动态控制单笔风险敞口并挂接原生 ATR 追踪止损，同时在图表输出上下通道线。 | [源码](items/turtle-atr-breakout/files) |
| [目标波动率多资产 CTA 趋势组合](items/vol-targeted-cta-trend/README.zh-CN.md) | 美股, 加密 | 跨股债金多资产 ETF（SPY、QQQ、TLT、GLD）多周期均线趋势共振，结合组合协方差年化目标波动率（12%）动态缩仓控险。 | [源码](items/vol-targeted-cta-trend/files) |

### 信号与因子（4）

| 作品 | 适用市场 | 简介 | 源码 |
| --- | --- | --- | --- |
| [PIT 质量价值复合因子](items/pit-quality-value-composite/README.zh-CN.md) ★ | 美股, A 股 | 公式模式复合基本面因子：用严格无未来点时财务字段将 TTM ROE（质量）与盈利收益率 1 / PE（价值）横截面等权排名合成，默认 15 只高流动性美股大盘池。 | [源码](items/pit-quality-value-composite/files) |
| [Amihud 20 日非流动性因子](items/amihud-illiquidity-factor/README.zh-CN.md) | A 股, 美股 | 公式模式经典微观结构因子：计算 20 日滚动日收益率绝对值除以成交额（$amount）的横截面非流动性排名，默认覆盖 15 只 A 股代表池并兼容美股。 | [源码](items/amihud-illiquidity-factor/files) |
| [永续资金费率与持仓量拥挤反转因子](items/perp-funding-oi-crowding/README.zh-CN.md) | 加密 | 加密永续专属公式因子：结合真实资金费率极值（$funding_rate）与方向性持仓量扩张（$open_interest）识别杠杆拥挤筹码并做横截面反转。 | [源码](items/perp-funding-oi-crowding/files) |
| [剔除短期反转的风险调整动量](items/risk-adjusted-momentum/README.zh-CN.md) | 通用, 美股, A 股, 加密 | 公式模式量价因子：计算剔除近 5 日短期反转干扰的 60 日中期动量，除以过去 60 日收益率波动率并进行横截面排名，跨市场通用。 | [源码](items/risk-adjusted-momentum/files) |

### 资产配置（3）

| 作品 | 适用市场 | 简介 | 源码 |
| --- | --- | --- | --- |
| [全天候宏观资产配置（All Weather）](items/all-weather-portfolio/README.zh-CN.md) ★ | 美股 | 经典全天候季度再平衡 ETF 组合：30% US:SPY、40% US:TLT、15% US:IEF、7.5% US:GLD 与 7.5% US:DBC，支持在参数面板直接微调目标配比。 | [源码](items/all-weather-portfolio/files) |
| [低波正动量混合资产配置](items/low-vol-momentum-blend/README.zh-CN.md) | 通用, 美股 | 多资产 ETF 月度轮动配置：先剔除绝对动量为负的资产，仅保留动量排名前半组的强势资产，再按滚动波动率倒数加权并约束单资产权重上限。 | [源码](items/low-vol-momentum-blend/files) |
| [趋势过滤逆波动率风险平价](items/trend-filtered-risk-parity/README.zh-CN.md) | 美股 | 月度逆波动率配权组合（SPY、QQQ、TLT、GLD）：自动检测每只风险资产相对长周期均线的趋势状态，跌破均线的风险资产权重即时切入短债 US:SHY 避险。 | [源码](items/trend-filtered-risk-parity/files) |

### 市场筛选器（3）

| 作品 | 适用市场 | 简介 | 源码 |
| --- | --- | --- | --- |
| [高 ROE 质量价值选股](items/high-roe-quality-value/README.zh-CN.md) ★ | 美股 | 筛选美股中市盈率（TTM）介于 0 至 18 倍且净资产收益率（TTM）不低于 15% 的标的，按行业分组排序。 | [源码](items/high-roe-quality-value/files) |
| [米勒维尼二阶段趋势模板](items/minervini-trend-template/README.zh-CN.md) ★ | 美股, A 股 | 经典成长股二阶段趋势公式：收盘站上 50/150/200 日多头排列均线、200 日线走高、距 52 周高点回撤不超 25% 且半年相对强度前 30%。 | [源码](items/minervini-trend-template/files) |
| [A 股波动收窄缩量回踩脚本](items/ashare-vcp-pullback-script/README.zh-CN.md) ★ | A 股 | Python 筛选脚本：定位中期均线多头排列、近 10 日波动率较前 30 日明显收窄、且近 3 日缩量回踩 20 日均线的 A 股标的。 | [源码](items/ashare-vcp-pullback-script/files) |

<sub>★ = TALYX 社区「发现」页置顶精选作品。</sub>

---

## 支持的作品品类

| 模块 | 品类 | 作用域 | 预览图 | 说明 |
| --- | --- | --- | --- | --- |
| `chart` | `indicator` | 全局（我的指标） | 16:9 深浅双色 WebP | Pine 风格 Python 自定义图表指标 |
| `quant` | `strategy` | 工作区 | 16:9 深浅双色 WebP | 事件驱动量化回测策略 |
| `quant` | `signal` | 工作区 | 16:9 深浅双色 WebP | 截面与时间序列 Alpha 因子 |
| `quant` | `allocation` | 工作区 | 16:9 深浅双色 WebP | 资产配置与风险平价组合模型 |
| `market` | `screener` | 工作区 | 规则摘要卡片 | 条件、公式或 Python 脚本筛选器 |

如需发布包含独立后端进程、自定义面板或数据源的**完整第三方模块**，请在作者自己的公开仓库发布 GitHub Release，并通过 [第三方模块推荐表单](https://github.com/TalyxTerminal/tt-community/issues/new?template=third-party-module.yml) 提交线索。

---

## 如何投稿

1. Fork 本仓库，参照 [CONTRIBUTING.md](CONTRIBUTING.md) 在 `items/<item-id>/` 下添加作品目录。
2. 生成 `item.json` 并在本地执行全套校验（仅需 Python 3.11+ 标准库）：
   ```bash
   python scripts/build_catalog.py --write-items-only
   python scripts/build_catalog.py --check --require-previews
   ```
3. 在本机 TALYX 中实机预览与测试一键导入：
   ```bash
   python scripts/build_catalog.py --item-commit 0000000000000000000000000000000000000000
   python scripts/serve_local.py
   # 设置环境变量 TALYX_COMMUNITY_FEED=http://127.0.0.1:18987 启动 TALYX
   ```
4. 向 `main` 发起 Pull Request，CI 会自动完成字段结构、Python AST 语法、Safe Markdown、位图格式、零私有引用与 SHA-256 校验。

---

## 安全与开源边界

- **仅限可审查纯文本**：源码文件必须为合法 UTF-8 文本（单作品文本总量 ≤ 512 KB），严禁二进制与混淆代码。
- **导入零执行**：TALYX 导入时仅做静态语法校验，不会在用户主动打开运行前执行任何代码。
- **零私有引用**：禁止包含个人自选、本机磁盘路径、私有券商前缀（`mt5:`、`import:`、`local:`）或私有快照库引用（`$lib.*`、`versionId`、`freezeId`）。
- **安全 Markdown 与纯位图预览**：作品说明禁用原始 HTML、外链图片与非 `https://` 链接；预览图只接受 PNG/JPEG/WebP 位图（拒绝 SVG）。
- **开源协议**：每件作品必须在 `meta.json` 中声明明确开源 SPDX 协议。

---

## 社区与许可

- **主仓库**：[TalyxTerminal/TalyxTerminal](https://github.com/TalyxTerminal/TalyxTerminal)
- **讨论区**：[GitHub Discussions](https://github.com/TalyxTerminal/TalyxTerminal/discussions)
- **Discord**：<https://discord.gg/7GZ87RJ8CU>

本仓库工具脚本、模板与文档采用 [MIT License](LICENSE) 许可；`items/<id>/` 下各社区作品遵循其 `meta.json` 中声明的独立开源协议。
