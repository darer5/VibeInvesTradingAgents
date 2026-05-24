<h1 align="center">VibeInvesTradingAgents</h1>

<p align="center">
  <b>基于 LangGraph 深度重构的 A 股 & 公募基金多 Agent 双核智能化投研框架</b><br>
  全 Apache 2.0 开源 · 零重度服务依赖 · 深度特化 A 股市场博弈与交易机制 · 极致开箱即用
</p>

<p align="center">
  <a href="https://github.com/darer5/VibeInvesTradingAgents/stargazers"><img alt="Stars" src="https://img.shields.io/github/stars/darer5/VibeInvesTradingAgents?style=for-the-badge&logo=github&color=F57C00"/></a>
  <a href="https://github.com/darer5/VibeInvesTradingAgents/network/members"><img alt="Forks" src="https://img.shields.io/github/forks/darer5/VibeInvesTradingAgents?style=for-the-badge&logo=git&color=388E3C"/></a>
  <a href="./LICENSE"><img alt="License" src="https://img.shields.io/badge/License-Apache_2.0-blue?style=for-the-badge&logo=apache"/></a>
  <a href="./CHANGES_FROM_UPSTREAM.md"><img alt="改动记录" src="https://img.shields.io/badge/改动记录-CHANGES-E65100?style=for-the-badge&logo=gitkraken"/></a>
  <a href="#-streamlit-web-交互与-pdf-导出"><img alt="Web UI" src="https://img.shields.io/badge/Streamlit-Web_UI-FF4B4B?style=for-the-badge&logo=streamlit"/></a>
</p>

<p align="center">
  <b>⚠️ 免责声明：本项目仅供学术研究、学习交流与技术演示，绝对不构成任何投资建议或实盘操作依据。股市有风险，投资需谨慎。</b>
</p>

---

## 📖 目录

- [📌 为什么选择本框架（差异化定位）](#-为什么选择本框架差异化定位)
- [🧬 双核多 Agent 架构图](#-双核多-agent-架构图)
- [🎯 核心引擎与双管线细分](#-核心引擎与双管线细分)
  - [个股投研引擎 (7 核心分析师)](#个股投研引擎-7-核心分析师)
  - [基金投研引擎 (3 核心分析师)](#基金投研引擎-3-核心分析师)
- [🛡️ 独特设计：双层数据质量门控](#️-独特设计双层数据质量门控)
- [📊 高阶信号数据层 & 本地自缓存](#-高阶信号数据层--本地自缓存)
- [🚀 快速开始](#-快速开始)
- [🤖 多 LLM 供应商精细化配置 (.env)](#-多-llm-供应商精细化配置-env)
- [🖥️ Streamlit Web 交互与 PDF 导出](#️-streamlit-web-交互与-pdf-导出)
- [🤝 致谢与声明](#-致谢与声明)

---

## 📌 为什么选择本框架（差异化定位）

本项目是对 [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents) 原始框架以及 [simonlin1212/tradingagents-astock](https://github.com/simonlin1212/tradingagents-astock) A 股适配版的**全栈深度重构版本**。 

在多 Agent 量化投研赛道中，本项目通过以下核心决策建立起极高的**工程护城河**：

### 📊 4 维度主流框架横向选型对比

| 对比维度 | 🚀 **本项目 (VibeInvesTradingAgents)** | 🏛️ **Tauric 原版 / 其他美股版** | 💎 **商业特化/其他 CN 分支** | 🧮 **传统多因子量化 (如 Qlib)** |
|:---|:---|:---|:---|:---|
| **开源协议** | **Apache 2.0** (完全开源，可商用，无闭源代码) | Apache 2.0 / MIT | 部分商业闭源 (混合收费) | MIT / Apache |
| **基础依赖** | **零重依赖**，开箱即用 (无需 MongoDB/Redis) | 依赖本地环境配置 | **必须**部署 MongoDB & Redis | 需安装复杂 C++ 编译环境与 Cuda |
| **A 股深度适配**| **极致适配** (7分析师/T+1约束/北向自缓存/ST/涨跌停) | 零适配 (仅支持美股美东时间) | 基础适配 (多为翻译，少 A 股特定角色) | 零语义理解，仅限纯量价因子工程 |
| **数据源成本** | **完全免费且无 IP 墙** (mootdx+腾讯+akshare) | 依赖 Yahoo Finance | 依赖 Tushare (需 2000+ 高昂积分墙) | 需自行采购/预下载点对点数据集 |
| **双核多引擎** | **支持**：个股投研 + **公募基金投研双引擎** 🚀 | 仅支持个股分析 | 仅支持个股分析 | 仅支持个股/板块因子 |
| **研报 PDF 导出**| **支持**：自动扫描系统字体，一键下载 CJK 中文研报 | 不支持 | 仅支持 Web 网页浏览 | 不支持 |

---

## 🧬 双核多 Agent 架构图

项目底层基于 **LangGraph** 状态机构建，采用“**横向分析师提议 (Parallel Analysts) ──▶ 双层数据门控 (Quality Gate) ──▶ 双向多轮论证辩论 (Debate) ──▶ 交易风控检验 (Trader) ──▶ 多维度合规决策 (Risk & PM)**”的科学思辨流程。

```
💡 输入 (个股代码 Stock Ticker / 基金代码 Fund Ticker)
 │
 ├──▶ [个股分析引擎 (Stock Engine)] ──（7 个 Analyst 并行循环，带专属 Tool 调用）
 │     ├── 🏪 市场分析 (量价 K 线)  ──▶ get_indicators / get_stock_data
 │     ├── 💬 舆情分析 (情绪股吧)  ──▶ get_fund_flow / get_concept_blocks
 │     ├── 📰 新闻分析 (公告宏观)  ──▶ get_news / get_global_news
 │     ├── 📊 基本面分析 (财报一致) ──▶ get_profit_forecast / get_balance_sheet
 │     ├── 🏛️ 政策分析 (监管产业)  ──▶ get_global_news
 │     ├── 🔥 游资追踪 (龙虎主力)  ──▶ get_dragon_tiger_board / get_hot_stocks
 │     └── 🔓 解禁监控 (减持质押)  ──▶ get_lockup_expiry / get_insider_transactions
 │
 └──▶ [基金分析引擎 (Fund Engine)] ──（3 个 Analyst 并行循环，带专属 Tool 调用）
       ├── 👨‍💼 基金经理 (从业回报)  ──▶ get_fund_manager_info
       ├── 📈 业绩表现 (净值归因)  ──▶ get_fund_rankings / get_fund_drawdown_stats
       └── 🔍 持仓穿透 (重仓异动)  ──▶ get_portfolio_penetration
 │
 └──▶ 🛡️ 两层数据质量门控 (Quality Gate) ───────────┐
       ├── [Layer 1: 必采清单硬性检查]               │  (硬检查失败则阻断)
       └── [Layer 2: LLM 语义完整度复审] ────▶ ❌ 阻断/⚠️ 降级/🟢 通过
                                                     │
 ┌───────────────────────────────────────────────────┘
 └──▶ ⚔️ 牛熊投研辩论 (Bull vs Bear Debate) ──（多轮英文思辨，融入 A 股论据框架）
       ├── 🐂 Bull Researcher (政策顺风/北向买入/游资确认/估值消化)
       └── 🐻 Bear Researcher (解禁减持压力/T+1锁仓/估值泡沫/北向撤退)
             │
             └──▶ 💹 交易决策与风控 (Trader) ──（A 股特化约束：T+1、板块涨跌停、最小手数）
                   │
                   └──▶ 🛡️ 三方风险辩论 (Risk Panel) ──（不同风险厌恶度对立碰撞）
                         ├── 💥 Aggressive ── ⚖️ Conservative ── ⚖️ Neutral
                               │
                               └──▶ 👔 资产配置最终决策 (Portfolio Manager)
                                     ├── 🎯 信号输出: Buy / Hold / Sell / Underweight
                                     └── 📊 配置输出: 建议买入百分比仓位与交易指导价位
```

---

## 🎯 核心引擎与双管线细分

### 个股投研引擎 (7 核心分析师)

通过对 A 股市场高度分化的博弈生态进行深度解构，我们摒弃了美股通用的分析逻辑，重构并定制了 **7 个特化分析师角色**：

#### 🏛️ 1. 政策分析师 (Policy Analyst) — A 股特化
*   **职责**：深度解读监管政策、产业规划、窗口指导及地方性政策。
*   **第一性原理**：A 股是典型的“政策驱动市”。政策不仅决定了板块的中期轮动方向，也决定了上市公司的估值天花板。

#### 🔥 2. 游资追踪师 (Hot Money Tracker) — A 股特化
*   **职责**：追踪龙虎榜异动席位、主力超大单流向、概念题材共鸣度、题材合理归因。
*   **第一性原理**：游资和散户博弈是 A 股短线定价与情绪波动的核心驱动力，主力资金流向往往先于基本面反映。

#### 🔓 3. 解禁监控师 (Lock-up Watcher) — A 股特化
*   **职责**：监控限售股解禁日历、大股东减持进度、股权质押警戒线及减持新规硬性约束。
*   **第一性原理**：限售解禁是 A 股特有的筹码面重大供给冲击，减持预披露往往构成股价的阶段性强阻力。

#### 🏪 4. 市场分析师 (Market Analyst) — 适配版
*   **职责**：技术指标（KDJ, MACD, RSI）、K 线多空筹码格局、量价配合、以及换手率监控。

#### 📊 5. 基本面分析师 (Fundamentals Analyst) — 适配版
*   **职责**：中国会计准则（CAS）三表穿透、扣非净利润、机构一致预期（PEG、PE 消化时间评估）。

#### 📰 6. 新闻分析师 (News Analyst) & 💬 舆情情绪师 (Social Media Analyst) — 适配版
*   **职责**：东财新闻公告解读、股吧/雪球散户多空情绪分值计算。

---

### 基金投研引擎 (3 核心分析师)

为了实现投研链条的完整穿透，本项目首创**公募基金（Mutual Fund）量化分析管线**，通过穿透到底层数据评估基金的真实投资价值：

*   **👨‍💼 基金经理分析师 (Fund Manager Analyst)**：提取基金经理任职年限、最大回撤控制、历史任职年化回报率，判断其投资风格与“知行合一”程度。
*   **📈 业绩表现分析师 (Fund Performance Analyst)**：穿透分析基金的历史净值走势、同类排名分位数、夏普比率、最大回撤等风控硬指标。
*   **🔍 持仓穿透分析师 (Fund Portfolio Analyst)**：穿透基金前十大重仓股的变动情况，识别是否发生“风格漂移”、重仓行业过度集中风险及个股财务地雷雷同性。

---

## 🛡️ 独特设计：双层数据质量门控

在长链条的多 Agent 系统中，**“垃圾进，垃圾出 (Garbage in, Garbage out)”**是最大的痛点。如果数据接口因偶发故障返回空值、零值或过时垃圾文本，将严重影响下游辩论和决策。

为此，我们在 Analyst 报告产出后，强制接入了**双层数据质量门控 (Quality Gate)**：

```
[Analyst 原始报告] ────▶ [Layer 1: 必采清单硬 Assertion 校验]
                              │
                    ┌─────────┴─────────┐
             (校验通过) 🟢             (校验失败) 🔴
                    │                   └──▶ [Layer 2: LLM 语义完整度复审]
                    │                             │
                    │                    ┌────────┴────────┐
                    │               (可智能修复) 🟡     (损坏严重) ❌
                    ▼                    ▼                 ▼
             [直接流向 Bull/Bear]   [修正数据后流通]    [拦截报错，降级报警]
```

*   **📋 必采指标清单 (Hard Assertions)**：每个 Analyst 节点均在 Prompt 中嵌入了严密的规范表。例如：基本面分析师必须采到 **PE / PB / 市值 / 净利润增速** 4 个以上的有效财务格子；游资追踪师必须包含**主力大单比率与活跃题材**。
*   **Layer 1（硬编码验证）**：自动校验报告中是否出现接口断开关键字（如 `None`，`Failed`），并计算字数、表结构完整性。
*   **Layer 2（LLM 语义复审）**：对被标记为“数据瑕疵”的报告进行语义重塑，防止空报影响逻辑推理。若 7 个 Analyst 中有 **4 个以上**硬性指标缺失，则直接触发全系统断路降级，防止 Agent 编造数据（幻觉）。

---

## 📊 高阶信号数据层 & 本地自缓存

为了支持高阶 A 股特化分析师，我们基于公开协议自主实现了一整套**信号层 (Signal Layer) 数据 API**。

> [!IMPORTANT]
> **💡 北向资金 (沪深股通) 历史断供的本地 CSV 自缓存解决方案**
> 2024 年 8 月 16 日后，东财等主流数据商的北向资金日级历史净买额接口全面断供（全部返回 NaN / 0）。
> **我们的首创解决方案**：采用“实时数据抓取 + 本地 CSV (`northbound_daily.csv`) 累积自缓存”机制。系统在每日盘后会自动捕获当日快照，并在本地自动追加历史流。无需任何外部付费 API 鉴权，实现完全自给自足。

### 信号层 8 大高阶 API 工具箱

*   `get_dragon_tiger_board()`：捕获当日龙虎榜上榜理由、买卖前五大席位属性（游资/机构/外资）。
*   `get_lockup_expiry()`：查询目标个股未来 90 天内所有的限售股解禁批次、比例及解禁类型。
*   `get_profit_forecast()`：抓取同花顺一致预期，获取未来 1-3 年券商覆盖数、平均预期 EPS 与前向 PEG。
*   `get_hot_stocks()`：提取同花顺当日热点强势股与最真实的**题材运营标签归因**，判断题材持续度。
*   `get_northbound_flow()`：获取沪深股通分钟级实时流向，并利用本地 CSV 缓存计算趋势偏离度。
*   `get_concept_blocks()`：抓取个股所属申万行业与同花顺概念板块，并拉取各板块当日涨跌幅贡献。
*   `get_fund_flow()`：拉取个股主力/超大单/大单/散户资金的分钟级成交占比，并获取 20 日历史趋势。
*   `get_industry_comparison()`：在全行业中横向对比个股的估值百分位、行业资金流入排名等。

---

## 🚀 快速开始

### 1. 克隆与安装

本项目不需要配置复杂的数据库，直接采用标准 Python 包管理模式：

```bash
# 克隆仓库 (Python >= 3.10)
git clone https://github.com/darer5/VibeInvesTradingAgents.git
cd VibeInvesTradingAgents

# 建议在虚拟环境中安装
python -m venv .venv
source .venv/bin/activate  # macOS/Linux

# 以可编辑模式安装 (将自动下载 streamlit, fpdf2, mootdx 等全部依赖)
pip install -e .
```

### 2. 交互式命令行 (CLI) 体验

安装完成后，可直接在终端中运行封装好的 CLI 工具：

```bash
# 启动漂亮的交互式 CLI 面板
tradingagents

# 查看所有支持的命令行参数
tradingagents --help
```

### 3. Python API 代码级调用

#### 个股分析引擎运行示例

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph

# 双大模型联合优化配置
config = {
    "llm_provider": "minimax",                # LLM 供应商
    "deep_think_llm": "MiniMax-M2.7",         # 旗舰推理模型 (用于辩论/PM)
    "quick_think_llm": "MiniMax-M2.7-highspeed", # 高速处理模型 (用于快速 Analyst 产出)
    "output_language": "Chinese",
}

# 初始化图结构并执行分析
ta = TradingAgentsGraph(debug=True, config=config)
final_state, decision = ta.propagate("600519", "2026-05-20") # 分析贵州茅台

print("\n=== 最终投资建议 ===")
print(decision)
```

#### 基金分析引擎运行示例

```python
from tradingagents.graph.fund_graph import FundAgentsGraph

config = {
    "llm_provider": "minimax",
    "deep_think_llm": "MiniMax-M2.7",
    "quick_think_llm": "MiniMax-M2.7-highspeed",
    "output_language": "Chinese",
}

# 基金分析使用专门的 FundAgentsGraph
fa = FundAgentsGraph(debug=True, config=config)
final_state = fa.run("000001", "2026-05-20") # 分析华夏成长混合基金

print("\n=== 基金穿透分析报告 ===")
print(final_state.get("final_trade_decision"))
```

---

## 🤖 多 LLM 供应商精细化配置 (.env)

在项目根目录下新建一个名为 `.env` 的文件。根据您选择的 AI 服务商，复制并填入对应的 API Key（支持主流的**旗舰 + 高速**双模型方案，强烈推荐直连性价比极佳的 MiniMax）：

```env
# ==============================================================================
# 🌟 方案一：MiniMax 配置 (推荐，国内直连、兼容 OpenAI 协议且推理速度极快)
# ==============================================================================
LLM_PROVIDER=minimax
DEEP_THINK_LLM=MiniMax-M2.7
QUICK_THINK_LLM=MiniMax-M2.7-highspeed
MINIMAX_API_KEY="您的 MiniMax API 秘钥"

# ==============================================================================
# 方案二：DeepSeek 配置 (高性价比，但高峰期可能存在拥堵 API 限流)
# ==============================================================================
# LLM_PROVIDER=openai
# DEEP_THINK_LLM=deepseek-reasoner          # 启用 R1 深度思考模型
# QUICK_THINK_LLM=deepseek-chat            # 启用 V3 极速聊天模型
# OPENAI_API_KEY="您的 DeepSeek API 秘钥"
# OPENAI_BASE_URL=https://api.deepseek.com/v1

# ==============================================================================
# 方案三：月之暗面 Kimi 配置 (上下文处理长文本能力极强)
# ==============================================================================
# LLM_PROVIDER=anthropic
# DEEP_THINK_LLM=moonshot-v1-32k
# QUICK_THINK_LLM=moonshot-v1-8k
# ANTHROPIC_AUTH_TOKEN="您的 Kimi API 秘钥 (注意是 Bearer 格式)"
# ANTHROPIC_BASE_URL=https://api.moonshot.cn/v1

# ==============================================================================
# 方案四：通义千问 DashScope 配置
# ==============================================================================
# LLM_PROVIDER=openai
# DEEP_THINK_LLM=qwen-max
# QUICK_THINK_LLM=qwen-plus
# OPENAI_API_KEY="您的 DashScope API 秘钥"
# OPENAI_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1

# ==============================================================================
# 方案五：智谱 GLM 配置
# ==============================================================================
# LLM_PROVIDER=openai
# DEEP_THINK_LLM=glm-4-plus
# QUICK_THINK_LLM=glm-4-flash
# OPENAI_API_KEY="您的智谱 API 秘钥"
# OPENAI_BASE_URL=https://open.bigmodel.cn/api/paas/v4

# ==============================================================================
# 方案六：原版 OpenAI (需要全局科学上网)
# ==============================================================================
# LLM_PROVIDER=openai
# DEEP_THINK_LLM=o1-preview                # 或 gpt-4o
# QUICK_THINK_LLM=gpt-4o-mini
# OPENAI_API_KEY="您的 OpenAI API 秘钥"

# ==============================================================================
# 方案七：原版 Anthropic (需要全局科学上网)
# ==============================================================================
# LLM_PROVIDER=anthropic
# DEEP_THINK_LLM=claude-3-5-sonnet-latest
# QUICK_THINK_LLM=claude-3-5-haiku-latest
# ANTHROPIC_API_KEY="您的 Anthropic API 秘钥"
```

---

## 🖥️ 双核 Web 终端：Vite React SPA 客户端 (强烈推荐 ⭐) 与 Streamlit 经典端

本项目专为不习惯使用命令行的用户，开发了**两套**风格不同、各具特色的 Web 交互界面。特别是近期重磅推出的 **Vite React SPA 极致客户端**，在美学与功能性上实现了史诗级的质变。

---

### 🏆 核心推荐：Vite + React 极致暖石暗色极客客户端 (`web-spa`)

我们遵循 Steve Jobs 式体验直觉与 Dieter Rams 的功能纯粹主义，完全抛弃了市面上千篇一律的 "AI slop" 廉价模板风格，为其量身打造了 **石墨暖石极客终端系统 (Stone-Warm & Tactical Terminal)**。

#### ✨ 金奖级设计细节与第一性原理践行：
1. **50/50 非对称工业分屏 (Asymmetric Split)**：Dashboard 摒弃了传统的均分卡片既视感，左侧以大面积空气感负空间渲染巨幅衬线大标题与高密系统战术日志，右侧则是紧凑硬朗的无卡片裸露检索操控台，视觉张力极强。
2. **温润石墨炭墨色系 (Charcoal Stone-Warm)**：全站色调进行彻底重塑，将原本冰冷的冷蓝 IDE 黑底全面暖化为带有微妙极低饱和红黄褐调的炭黑色 (`#0d0c0b`) 与暖麦温润白 (`#eae6dc`)，极其耐看且奢华静谧。
3. **生理无障碍阅读提亮 (WCAG 2.1 Compliance)**：全局次级文字与三级修饰文字（如 Pipeline 导航节点、指标元数据）在深炭底色下的色彩对比度强力跃升至 **4.8:1** 以上，牢牢守护 W3C WCAG 2.1 4.5:1 的无障碍红线，彻底扫清“暗色下小字看不清”的痛点。
4. **逆向字重补偿 (Ink Traps & Halation Defense)**：亮字在暗底上会产生光晕向内侵蚀现象，导致笔画变虚。本系统强制将正文与气泡文字字重补偿到 **`500` (Medium)**，使笔画在各种大屏显示器下依然浑厚饱满、行云流水。
5. **68ch 视线黄金流保护**：Markdown 研报正文拥有 `max-width: 68ch` 物理行宽保护，配合 1.75 倍优雅行高，提供顶级纸质印刷周刊般的卓越扫视流畅度，远离长行带来的换行阅读疲劳。
6. **无感路由与 localStorage 任务持久化**：使用 `localStorage` 自动维护运行中的 `activeTaskId`。即使您刷新页面、或切去策略中心、档案馆查看后折回，演算状态也绝对不会丢失，系统会自动智能恢复轮询并带您重回演算台。同时，底部 DOCK 栏更装配了绿点呼吸灯，随时引导您切回。
7. **配置管理完美闭环**：提供了精致毛玻璃质感的 LLM 提供商可视化编辑与新增表单 Modal，实现配置的全生命周期自主闭环。

#### 🚀 极速运行 Vite SPA 前端：

```bash
# 1. 确保在主项目根目录下，启动 API 后端网关 (Port 8000)
.venv/bin/tradingagents-api

# 2. 打开一个新的终端，进入前端 SPA 目录并安装依赖（如已安装可跳过）
cd web-spa
npm install

# 3. 启动开发交互服务器
npm run dev
```

启动成功后，在浏览器中一键打开 👉 **[http://localhost:5173/](http://localhost:5173/)** 即可尽享殿堂级极客视觉体验！

---

### 🎨 经典伴侣：Streamlit 可视化操作面板 (`web`)

为经典的多线程流式操作和中文字体自检测 CJK PDF 导出特化而保留的可视化面板。

#### 🚀 启动经典端：

在激活虚拟环境后，在终端中直接运行：

```bash
tradingagents-web
```

系统将自动启动后台线程，并在您的默认浏览器中弹出 `http://localhost:8501`。

<p align="center">
  <img src="./assets/web-ui-welcome.png" alt="VibeInvesTradingAgents Web UI" width="90%"/>
</p>

### 2. Web 端核心设计

*   **🎮 12 阶段流式进度面板 (Live Stream Progress)**：采用多线程隔离技术，在右侧实时流式打印 12 阶段状态机（技术分析 ──▶ 质量门控 ──▶ 多空辩论 ──▶ 最终决策）的执行进度，并附带动态色彩勋章。
*   **📂 历史日志深度追溯**：后台自动将历史生成的分析报告以 JSON 日志形式存储于 `~/.tradingagents/logs/` 下。用户可在左侧侧边栏中一键检索并查看过往的所有分析记录。
*   **📄 CJK 中文字体免配置 PDF 导出**：
    *   内置 `fpdf2` 强力 PDF 引擎。
    *   **核心痛点解决**：PDF 导出库默认不支持中文字符，直接生成会产生大面积乱码（方框）。我们的 PDF Exporter 具备**系统 CJK 字体自检测**机制，会自动扫描宿主机（macOS, Linux, Windows）中可用的中文字体并进行自注册，实现一键生成排版极佳的**中文投资研究报告 PDF 文件**。

---

## 🤝 致谢与声明

本项目是在以下优秀开源项目的启发与深度重构之上完成的，感谢原作者们对开源社区的巨大贡献：

1.  **[simonlin1212/tradingagents-astock](https://github.com/simonlin1212/tradingagents-astock)**: 本项目的前身 Fork 点，提供了极好的 A 股数据层初步设计。
2.  **[TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents)**: 提出了经典的多 Agent 投研辩论架构与相关论文。

---

## ⚖️ 许可证与免责声明

*   本项目采用 [Apache License 2.0](./LICENSE) 协议发布，完全免费、开源，并允许商用。请在引用或衍生项目时，注明本项目出处并保留原作者署名。
*   **量化有风险，本系统生成的所有结论（包括但不限于买入、持有、减持建议）仅作学术与 Agent 架构实战参考，请勿直接用于实盘操作。作者不对因使用本框架引发的任何资产损失承担任何责任。**
