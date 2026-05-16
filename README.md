<h1 align="center">VibeInvesTradingAgents</h1>

<p align="center">
  基于 <a href="https://github.com/simonlin1212/tradingagents-astock">simonlin1212/tradingagents-astock</a> 深度重构的 A 股多 Agent 投研框架<br>
  全 Apache 2.0 开源 · 零外部服务依赖 · 深度特化 A 股市场
</p>

<p align="center">
  <b>⚠️ 免责声明：本项目仅供学习研究与技术演示，不构成任何投资建议。投资决策请咨询持牌专业机构。</b>
</p>

<p align="center">
  <a href="https://github.com/darer5/VibeInvesTradingAgents/stargazers"><img alt="Stars" src="https://img.shields.io/github/stars/darer5/VibeInvesTradingAgents?style=social"/></a>
  <a href="https://github.com/darer5/VibeInvesTradingAgents/network/members"><img alt="Forks" src="https://img.shields.io/github/forks/darer5/VibeInvesTradingAgents?style=social"/></a>
  <a href="./LICENSE"><img alt="License" src="https://img.shields.io/badge/License-Apache_2.0-blue"/></a>
  <a href="./CHANGES_FROM_UPSTREAM.md"><img alt="改动记录" src="https://img.shields.io/badge/改动记录-CHANGES-orange"/></a>
</p>

---

## 目录

- [项目背景](#项目背景)
- [架构概览](#架构概览)
- [7 个 Analyst 角色](#7-个-analyst-角色)
- [数据源](#数据源)
- [快速开始](#快速开始)
- [Web UI](#web-ui)
- [配置说明](#配置说明)
- [项目结构](#项目结构)
- [致谢](#致谢)
- [许可证](#许可证)

---

## 项目背景

本项目是基于 [simonlin1212/tradingagents-astock](https://github.com/simonlin1212/tradingagents-astock) 的深度重构版本，旨在提供一个更加稳健、易于扩展的 A 股多 Agent 自动投研系统。

**核心目标**：继承原有的多 Agent 辩论架构，通过深度特化的数据层、Agent 角色和 A 股交易规则，实现真正的 A 股智能化投研。

### 核心改造

| 维度 | 说明 |
|------|------|
| **数据源** | mootdx + 腾讯财经 + akshare（全免费） |
| **Analyst 角色** | **7 个**（含政策分析师/游资追踪/解禁监控等 A 股特化角色） |
| **交易规则** | 严格遵守 A 股约束（T+1、涨跌停、最小手数、ST 监控） |
| **输出语言** | 中文报告（内部辩论保持英文以保证 LLM 推理质量） |
| **Alpha 基准** | 沪深 300（CSI 300） |

---

## 架构概览

```
┌─────────────────────────────────────────────────────────┐
│                    7 Analyst 研报生成                      │
│  Market → Social → News → Fundamentals                   │
│  → Policy → Hot Money → Lockup                           │
│         （每个 Analyst 带工具循环）                          │
├─────────────────────────────────────────────────────────┤
│               Bull vs Bear 投研辩论                       │
│         Bull Researcher ←→ Bear Researcher               │
│               （最多 N 轮辩论）                             │
├─────────────────────────────────────────────────────────┤
│              Research Manager 综合研判                     │
│         （深度思考 LLM，输出投资计划）                       │
├─────────────────────────────────────────────────────────┤
│                  Trader 交易方案                          │
│         （A 股约束：T+1/涨跌停/手数）                       │
├─────────────────────────────────────────────────────────┤
│        Aggressive ←→ Conservative ←→ Neutral             │
│               三方风险辩论                                 │
├─────────────────────────────────────────────────────────┤
│            Portfolio Manager 最终决策                      │
│     （深度思考 LLM，输出 Buy/Hold/Sell + 仓位）             │
└─────────────────────────────────────────────────────────┘
```

---

## 7 个 Analyst 角色

### 基础 4 角色（A 股适配）

| 角色 | 职责 |
|------|------|
| 🏪 市场分析师 | K 线形态、技术指标、量价分析 |
| 💬 舆情分析师 | 社交媒体情绪、散户讨论热度 |
| 📰 新闻分析师 | 行业新闻、公告、宏观事件 |
| 📊 基本面分析师 | 财报三表、盈利能力、估值 |

### A 股特化 3 角色

| 角色 | 职责 | 为什么需要 |
|------|------|-----------|
| 🏛️ 政策分析师 | 监管政策、产业政策、窗口指导 | A 股是典型的政策市，政策变化直接影响板块轮动 |
| 🔥 游资追踪师 | 龙虎榜、主力资金动态 | 游资是 A 股短线定价和情绪波动的核心力量 |
| 🔓 解禁监控师 | 限售股解禁、股东减持 | 解禁是 A 股特有的重大供给冲击因素 |

---

## 数据源

全部免费，无需 API Key，无积分墙：

| 来源 | 提供内容 |
|------|---------|
| **mootdx** | OHLCV K 线、财务快照、F10 文本 |
| **腾讯财经** | PE / PB / 市值 / 换手率（实时） |
| **akshare** | 新闻、财报三表、股票基础信息 |

---

## 快速开始

### 1. 环境准备

```bash
# Python >= 3.10
git clone https://github.com/darer5/VibeInvesTradingAgents.git
cd VibeInvesTradingAgents
pip install -e .
```

### 2. 配置 LLM

在项目根目录创建 `.env` 文件，按你选择的供应商配置 API Key（支持 MiniMax, DeepSeek, 智谱, 通义, OpenAI, Anthropic 等）。

### 3. 运行分析

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph

config = {
    "llm_provider": "minimax", # 或其他支持的 provider
    "deep_think_llm": "MiniMax-M2.7",
    "quick_think_llm": "MiniMax-M2.7-highspeed",
    "output_language": "Chinese",
}

ta = TradingAgentsGraph(debug=True, config=config)
final_state, decision = ta.propagate("688017", "2026-05-12")
print(decision)
```

### 4. CLI 方式

```bash
tradingagents            # 交互式 CLI
tradingagents --help     # 查看所有选项
```

### 5. 运行测试

```bash
# 运行所有测试
pytest
```

---

## Web UI

内置 Streamlit 可视化界面，输入股票代码即可一键分析。

### 启动

```bash
tradingagents-web
```

打开浏览器访问 `http://localhost:8501`。

---

## 项目结构

```
VibeInvesTradingAgents/
├── tradingagents/
│   ├── agents/
│   │   ├── analysts/          # 7 个分析师（含 A 股特化）
│   │   ├── researchers/       # Bull / Bear 研究员
│   │   ├── risk_mgmt/         # 风险辩手
│   │   ├── managers/          # Research & Portfolio Managers
│   │   └── ...
│   ├── dataflows/             # A 股数据驱动（mootdx + 腾讯 + akshare）
│   └── graph/                 # LangGraph 状态机与工作流
├── web/                       # Streamlit Web UI 组件
├── tests/                     # 单元测试与集成测试
└── pyproject.toml             # 项目元数据与依赖管理
```

---

## 致谢

本项目是在以下优秀开源项目的基础上重构而来，感谢原作者的无私奉献：

1.  **[simonlin1212/tradingagents-astock](https://github.com/simonlin1212/tradingagents-astock)**: 本项目直接 fork 并重构自该项目，感谢 Simon 对 A 股适配所做的卓越工作。
2.  **[TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents)**: 原始多 Agent 投研框架论文及实现。

---

## 许可证

[Apache License 2.0](./LICENSE)

---

## 免责声明

> **本项目仅供学习研究与技术演示，不构成任何投资建议。**
> 股市有风险，投资需谨慎。作者不对使用本工具产生的任何投资损失承担责任。
