# A股多智能体框架 - 宏观资金面与流动性节点设计方案 (Spec)

本设计方案记录了在 TradingAgents A股及公募基金多智能体研判框架中，新增“宏观资金面与流动性分析师（Macro Financial Analyst）”节点的系统级设计。

---

## 1. 业务目标与第一性原理

### 1.1 业务诉求
在 A 股市场，除了政策题材与行业基本面，宏观资金面（如加息、降息、降准等财政与货币政策，美元指数，十年期美债收益率，人民币汇率，以及 CPI/PPI 等宏观指标）的变化，是决定全球和国内流动性资金水温的核心原动力。补充该节点，旨在使投研框架具备从“顶层宏观大势”到“微观个股资金流”的完整传导研判能力。

### 1.2 研判模型传导链条 (First Principles)
1. **全球流动性阀门 (Global Spillover)**：
   - 十年期美债收益率 (US10Y) 抬升 $\rightarrow$ 全球折现无风险利率上升 $\rightarrow$ 通过 ERP 估值模型压制科技、医药等高成长股的估值上限。
   - 美元指数 (DXY) 走强 / 人民币贬值 $\rightarrow$ 驱动外资（北向资金）流出 A 股核心资产（大消费、白马股）。
2. **国内货币与信用状态 (Domestic Credit & Money)**：
   - 央行降准 (RRR) / 降息 (LPR 调整) $\rightarrow$ 释放超额银行间流动性，降低社会融资成本。
   - 货币与信用周期判定 $\rightarrow$ “宽货币、紧信用”偏好大金融和高股息红利股；“宽货币、宽信用”偏好顺周期白马股与小盘成长风格。
3. **实体通胀与行业利润分配 (Inflation & Profit Margin)**：
   - CPI - PPI 剪刀差拓宽 $\rightarrow$ 利润从上游原材料向中下游消费端和制造业转移；剪刀差收窄则相反。

---

## 2. 架构设计与数据流动

### 2.1 整体拓扑流程 (Workflow Map)
新节点精确穿插在“政策分析师（Policy）”与“游资追踪（Hot Money）”之间，形成自上而下的逻辑传导链条：
```
START 
  ↓
Market Analyst (技术面)
  ↓
Social Analyst (舆情面)
  ↓
News Analyst (新闻面)
  ↓
Fundamentals Analyst (基本面)
  ↓
Policy Analyst (政策题材面)
  ↓
Macro Financial Analyst [NEW] (宏观资金面)
  ↓
Hot Money Tracker (微观资金面)
  ↓
Lockup Watcher (解禁减持面)
  ↓
Quality Gate (数据质检)
  ↓
Conflict Extractor (冲突提取)
  ↓
Bull/Bear Debate (多空辩论)
  ↓
Portfolio Manager (决策融合与仓位风控)
  ↓
END
```

### 2.2 混合式数据源设计 (Hybrid Data Flows)
由于系统会在限制网络的沙箱或历史回测环境中运行，我们必须提供**“在线拉取 + 离线 JSON 归档 + 日期缓存兜底”**的混合数据方案：
1. **在线拉取 (Online Mode)**：
   - 美元指数与美债：使用 `yfinance` 拉取 `DX-Y.NYB` (DXY) 和 `^TNX` (US10Y)。
   - 汇率：拉取 `USD/CNY`（离岸 `CNH=F`）。
   - CPI / PPI、降准降息大事件：使用 `akshare` 底层宏观接口。
2. **离线与缓存兜底 (Offline & Cache Mode)**：
   - 本地内置一个极高内聚的静态归档文件 `macro_history_archive.json`（放置于 `tradingagents/dataflows/resources/` 下，大小 < 100KB），以“年-月”为索引，存储 2020 年至今真实的历史月度 CPI/PPI 数值、美债/美元/汇率的周频均值区间、以及每一次真实的央行降准降息大事件新闻存根。
   - 联网运行时，自动将拉取结果存入本地缓存目录 `~/.tradingagents/cache/`。离线运行时若缓存存在，优先读取缓存；若不存在，则通过 `curr_date` 定位归档 JSON 的“年-月”直接返回历史真实数据；若超出归档年份，启动金融因果算法进行合理性数据生成。

---

## 3. 核心组件修改清单

### 3.1 数据层与工具层 (Dataflows & Tools)
- **修改文件**：[a_stock.py](file:///Users/darer/Downloads/TradingAgents-astock/tradingagents/dataflows/a_stock.py)
  - 新增 `get_macro_financial_data(curr_date)` 底层抓取与离线兜底逻辑。
  - 新增 `get_macro_web_news(curr_date, query)` 定向宏观新闻与离线存根逻辑。
- **修改文件**：[interface.py](file:///Users/darer/Downloads/TradingAgents-astock/tradingagents/dataflows/interface.py)
  - 在 `VENDOR_METHODS` 中注册新增的两个方法，并暴露至统一接口 `route_to_vendor`。
- **修改文件**：[signal_data_tools.py](file:///Users/darer/Downloads/TradingAgents-astock/tradingagents/agents/utils/signal_data_tools.py)
  - 封装并导出 LangChain `@tool`：`get_macro_financial_data` 和 `search_macro_web_news`。
- **修改文件**：[agent_utils.py](file:///Users/darer/Downloads/TradingAgents-astock/tradingagents/agents/utils/agent_utils.py)
  - 导入并暴露这两个工具，以便在图初始化时使用。

### 3.2 智能体层 (Agents & Prompts)
- **新增文件**：`tradingagents/agents/analysts/macro_financial_analyst.py`
  - 实例化 `create_macro_financial_analyst`，实现 `macro_financial_analyst_node`。
  - 注入专业度极高的 System Prompt，规定宏观研判三大框架（全球溢出、国内信用、实体通胀），强制执行“定量分析-定性校验-资金验证”的实战工作流。
  - 将分析报告以 `macro_financial_report` 字段写入全局状态。

### 3.3 图与编排层 (Graph Setup)
- **修改文件**：[agent_states.py](file:///Users/darer/Downloads/TradingAgents-astock/tradingagents/agents/utils/agent_states.py)
  - 在 `AgentState` 中新增全局属性：
    `macro_financial_report: Annotated[str, "Report from the Macro Financial Analyst (A-stock specific)"]`
- **修改文件**：[setup.py](file:///Users/darer/Downloads/TradingAgents-astock/tradingagents/graph/setup.py)
  - 更新默认 `selected_analysts` 列表，在 `policy` 和 `hot_money` 之间加入 `"macro_financial"`。
  - 在 `setup_graph` 中追加关于 `macro_financial` 节点的实例化与初始化，注入 `analyst_nodes["macro_financial"]` 及对应的 `delete_nodes` 与 `tool_nodes`。
- **修改文件**：[conditional_logic.py](file:///Users/darer/Downloads/TradingAgents-astock/tradingagents/graph/conditional_logic.py)
  - 新增 `should_continue_macro_financial(self, state: AgentState)` 条件路由器，管理工具调用的跳转流向。
- **修改文件**：[trading_graph.py](file:///Users/darer/Downloads/TradingAgents-astock/tradingagents/graph/trading_graph.py)
  - 在 `_create_tool_nodes` 字典中，新增 `"macro_financial": ToolNode([get_news, get_global_news, get_northbound_flow, get_macro_financial_data, search_macro_web_news])`。

### 3.4 最终决策融合层 (Decision Fusion)
- **修改文件**：[conflict_extractor.py](file:///Users/darer/Downloads/TradingAgents-astock/tradingagents/agents/utils/conflict_extractor.py) （若有，或在对应图节点中）
  - 升级 Prompt，促使 LLM 敏锐捕获并提炼“个股强业绩表现”与“高企美债/贬值人民币汇率等宏观大环境压制”之间的核心估值背离矛盾。
- **修改文件**：[portfolio_manager.py](file:///Users/darer/Downloads/TradingAgents-astock/tradingagents/agents/managers/portfolio_manager.py)
  - 升级投资经理最终决策 Prompt：要求在决定最终个股交易决策和持仓上限（Position Limit）时，强制关联 `macro_financial_report` 中的宏观资金面评分：
    - 若评分极差（$\le$ 3 分，流动性枯竭/防守周期），即使个股面再优秀，最大持仓比例强力压制在 30% 以下，执行防守红利或高股息策略。
    - 若评分充裕（$\ge$ 8 分，放水/宽信用），放宽开仓上限至 80% 以上，拥抱弹性成长与科技科技股。

---

## 4. 验证与测试方案

### 4.1 自动化单元测试与集成测试
在 `tests/` 目录下新增测试文件 `tests/test_macro_financial_analyst.py`：
1. **数据与 Tools 离线兜底测试**：
   - 脱网测试 `get_macro_financial_data` 在传入不同日期时（如 `2024-03-15`）是否能秒级返回内置的 CPI、PPI、十年美债、汇率以及降准大事件 Markdown，验证 100% 离线生存能力。
2. **智能体节点测试**：
   - 验证 `macro_financial_analyst_node` 在给定初始状态后，能通过 MockLLM 或是真实客户端成功生成包含 Markdown 数据看板、流动性分值以及 Ticker 传导逻辑的宏观报告，并准确写入 `macro_financial_report` 状态。
3. **图集成运行测试**：
   - 运行一次简短的 `tradingagents` 工作流，验证 `Macro_financial Analyst` 节点和其工具节点在整个 LangGraph 拓扑图里连接畅通，没有悬挂边（dangling edges）或数据丢失，能顺畅运行至 Quality Gate 与 Portfolio Manager。

---

## 5. 方案设计自我检查表 (Self-Review)
1. **占位符检查**：文档中无任何 “TBD”、“TODO” 或模糊定义，所有数据源、修改文件、Prompt 融合策略皆已清晰指引。
2. **一致性检查**：定量与定性工具双管齐下（方案一）与底层的 discrete 文件归档完全吻合；图的拓扑先后位置（Policy -> Macro -> Hot Money）完美自洽。
3. **隔离性检查**：新功能完全基于现有 selected_analysts 扩展机制，不破坏原本的多智能体图状态驱动逻辑，具有极高的隔离性与复用性。
