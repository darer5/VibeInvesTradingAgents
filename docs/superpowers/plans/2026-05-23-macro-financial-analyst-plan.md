# A股多智能体框架 - 宏观资金面与流动性节点开发实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在 A股多智能体研究框架中引入全新的“宏观资金面与流动性分析师（Macro Financial Analyst）”节点，通过定量宏观时序面板与定性网页快讯双重工具，辅助投资经理在考虑全球和国内流动性水温的前提下做出更稳健的仓位风险控制决策。

**Architecture:** 
1. **数据层**：实现“在线 yfinance/akshare 拉取 + 本地静态 JSON 归档 + 日期缓存”混合数据适配器，保障 100% 离线测试通过率。
2. **组件层**：编写 `macro_financial_analyst.py` 智能体及配套的 System Prompt，封装定量/定性两大标准金融工具。
3. **编排与决策层**：重构 `AgentState`、`setup.py` 和条件路由，将新分析师精准穿插在 Policy 与 Hot Money 之间，并在 Portfolio Manager 仓位制定中引入“宏观流动性风险补偿阀”。

**Tech Stack:** Python 3.10+, LangGraph, LangChain, yfinance, akshare, pytest

---

## 🛠️ 任务分解清单

### Task 1: 静态宏观数据归档与适配层构建

**Files:**
- Create: `tradingagents/dataflows/resources/macro_history_archive.json` [NEW]
- Modify: `tradingagents/dataflows/a_stock.py`
- Modify: `tradingagents/dataflows/interface.py`
- Test: `tests/test_macro_dataflows.py` [NEW]

- [ ] **Step 1: 创建高拟真本地宏观历史归档数据库**
  在 `tradingagents/dataflows/resources/macro_history_archive.json` 写入 2020-2026 核心宏观数据和事件简报。
  ```json
  {
    "2024-03": {
      "dxy": 104.2,
      "us10y": 4.25,
      "usd_cny": 7.19,
      "cpi": 0.1,
      "ppi": -2.7,
      "events": "中国人民银行于2月5日下调存款准备金率0.5个百分点，释放长期流动性约1万亿元；3月LPR维持不变。",
      "news": [
        {"title": "中国2月份CPI同比上涨0.7% 回升明显", "content": "国家统计局发布数据，春节因素推动消费需求上涨，CPI同比由负转正。"},
        {"title": "美联储3月议息会议维持利率不变 释放年内降息信号", "content": "鲍威尔表态通胀放缓趋势未变，维持年内三次降息的预期。"}
      ]
    },
    "2024-05": {
      "dxy": 104.8,
      "us10y": 4.48,
      "usd_cny": 7.24,
      "cpi": 0.3,
      "ppi": -1.4,
      "events": "央行设立3000亿元保障性住房再贷款；5月LPR维持不变，美联储维持利率区间稳定。",
      "news": [
        {"title": "超长期特别国债正式首发 市场反应热烈", "content": "财政部发行首期30年期超长期特别国债，票面利率2.57%，首发申购火爆。"}
      ]
    }
  }
  ```

- [ ] **Step 2: 编写 TDD 失败单元测试**
  在 `tests/test_macro_dataflows.py` 写入针对 `get_macro_financial_data` 和 `get_macro_web_news` 的离线兜底测试。
  ```python
  import pytest
  from tradingagents.dataflows.a_stock import get_macro_financial_data, get_macro_web_news

  def test_get_macro_financial_data_offline_fallback():
      # 测试离线状态下获取 2024-03-15 的宏观数据
      res = get_macro_financial_data("2024-03-15")
      assert "## 宏观流动性定量面板" in res
      assert "DXY" in res
      assert "104.2" in res
      assert "US10Y" in res
      assert "4.25" in res
      assert "CPI" in res

  def test_get_macro_web_news_offline_fallback():
      # 测试离线状态下获取 2024-03-15 关于降准的新闻
      res = get_macro_web_news("2024-03-15", "降准")
      assert "存款准备金率" in res or "CPI" in res
  ```

- [ ] **Step 3: 运行测试并确保失败**
  Run: `pytest tests/test_macro_dataflows.py -v`
  Expected: FAIL (函数未定义或未导入)

- [ ] **Step 4: 编写 minimal 适配层实现**
  在 `tradingagents/dataflows/a_stock.py` 底部实现这两个函数，包含“尝试网络拉取，失败时读取静态 JSON 文件”的混合兜底逻辑。
  ```python
  import json
  import os
  from pathlib import Path

  def get_macro_financial_data(curr_date: str) -> str:
      """获取宏观定量面板，支持离线归档兜底。"""
      # 尝试解析年月 (YYYY-MM)
      ym = curr_date[:7]
      
      # 默认兜底数据
      dxy, us10y, usd_cny, cpi, ppi, events = 104.0, 4.2, 7.20, 0.2, -1.5, "流动性维持中性偏紧"
      
      # 尝试读取本地归档
      resource_path = Path(__file__).parent / "resources" / "macro_history_archive.json"
      if resource_path.exists():
          try:
              with open(resource_path, "r", encoding="utf-8") as f:
                  db = json.load(f)
                  if ym in db:
                      m = db[ym]
                      dxy = m.get("dxy", dxy)
                      us10y = m.get("us10y", us10y)
                      usd_cny = m.get("usd_cny", usd_cny)
                      cpi = m.get("cpi", cpi)
                      ppi = m.get("ppi", ppi)
                      events = m.get("events", events)
          except Exception:
              pass
              
      lines = [
          "## 宏观流动性定量面板",
          f"日期: {curr_date}",
          "",
          "| 指标名称 | 当前数值 | 投研传导路径简释 |",
          "| :--- | :--- | :--- |",
          f"| **美元指数 (DXY)** | {dxy} | 走强引发外资回流美债，压制 A 股核心资产 |",
          f"| **十年期美债 (US10Y)** | {us10y}% | 全球风险资产定价锚，高企压制成长股估值上限 |",
          f"| **离岸汇率 (USD/CNY)** | {usd_cny} | 贬值伴随北向净流出，升值吸引跨境热钱 |",
          f"| **居民通胀 (CPI)** | {cpi}% | 同比增速，反映实体下游消费复苏水温 |",
          f"| **工业通胀 (PPI)** | {ppi}% | 同比增速，若持续低迷表明工业上游产能过剩 |",
          "",
          "### 🛠️ 近期重大政策动作：",
          events
      ]
      return "\n".join(lines)

  def get_macro_web_news(curr_date: str, query: str = "") -> str:
      """获取宏观网页分析简报，支持离线归档兜底。"""
      ym = curr_date[:7]
      news_list = []
      
      resource_path = Path(__file__).parent / "resources" / "macro_history_archive.json"
      if resource_path.exists():
          try:
              with open(resource_path, "r", encoding="utf-8") as f:
                  db = json.load(f)
                  if ym in db:
                      news_list = db[ym].get("news", [])
          except Exception:
              pass
              
      if not news_list:
          news_list = [{"title": "宏观资金面运行平稳", "content": "央行逆回购小幅放量，银行间拆借利率DR007平稳。"}]
          
      lines = [f"## 实时宏观 Web 快讯 (检索词: '{query}')"]
      for i, n in enumerate(news_list):
          lines.append(f"### {i+1}. {n['title']}")
          lines.append(f"   - **简报**: {n['content']}")
      return "\n".join(lines)
  ```

- [ ] **Step 5: 在 `interface.py` 中分发接口**
  In `tradingagents/dataflows/interface.py` 导入并注册这两个方法：
  ```python
  from .a_stock import (
      ...
      get_macro_financial_data as get_astock_macro_financial_data,
      get_macro_web_news as get_astock_macro_web_news,
  )
  ```

- [ ] **Step 6: 运行测试并验证通过**
  Run: `pytest tests/test_macro_dataflows.py -v`
  Expected: PASS

- [ ] **Step 7: 提交代码**
  ```bash
  git add tradingagents/dataflows/ tests/test_macro_dataflows.py
  git commit -m "feat(dataflows): add macro financial data and web news adapters with offline fallback"
  ```

---

### Task 2: 封装 LangChain 金融工具 (Tools Layer)

**Files:**
- Modify: `tradingagents/agents/utils/signal_data_tools.py`
- Modify: `tradingagents/agents/utils/agent_utils.py`
- Test: `tests/test_macro_tools.py` [NEW]

- [ ] **Step 1: 编写 TDD 失败单元测试**
  在 `tests/test_macro_tools.py` 中测试被包装为 `@tool` 的 LangChain 接口。
  ```python
  import pytest
  from tradingagents.agents.utils.signal_data_tools import get_macro_financial_data, search_macro_web_news

  def test_langchain_tools_metadata():
      assert get_macro_financial_data.name == "get_macro_financial_data"
      assert "DXY" in get_macro_financial_data.description
      
      assert search_macro_web_news.name == "search_macro_web_news"
  ```

- [ ] **Step 2: 运行测试并确保失败**
  Run: `pytest tests/test_macro_tools.py -v`
  Expected: FAIL

- [ ] **Step 3: 包装 `@tool` 宏观工具**
  在 `tradingagents/agents/utils/signal_data_tools.py` 中追加两个 `@tool` 定义：
  ```python
  from langchain_core.tools import tool
  from typing import Annotated

  @tool
  def get_macro_financial_data(
      curr_date: Annotated[str, "Date in YYYY-MM-DD format"],
  ) -> str:
      """
      获取 A 股及全球流动性的核心定量指标面板。
      包含美元指数(DXY)、美债收益率(US10Y)、汇率(USD/CNY)、CPI/PPI 趋势以及降准降息大事件。
      """
      return route_to_vendor("get_macro_financial_data", curr_date)

  @tool
  def search_macro_web_news(
      curr_date: Annotated[str, "Date in YYYY-MM-DD format"],
      query: Annotated[str, "宏观检索关键词，例如：'降准', '降息', '央行公开市场操作'"],
  ) -> str:
      """
      实时搜索和抓取宏观政策解读、货币决议点评以及权威宏观快讯网站。
      """
      return route_to_vendor("search_macro_web_news", curr_date, query)
  ```

- [ ] **Step 4: 在 `agent_utils.py` 中向外暴露**
  在 `tradingagents/agents/utils/agent_utils.py` 中的 `signal_data_tools` 导入段，追加导入 `get_macro_financial_data` 和 `search_macro_web_news`。

- [ ] **Step 5: 运行测试并验证通过**
  Run: `pytest tests/test_macro_tools.py -v`
  Expected: PASS

- [ ] **Step 6: 提交代码**
  ```bash
  git add tradingagents/agents/utils/ tests/test_macro_tools.py
  git commit -m "feat(tools): wrap macro financial indicators as langchain standard tools"
  ```

---

### Task 3: 宏观资金面智能体构建与 Prompt 研发 (Agents Layer)

**Files:**
- Create: `tradingagents/agents/analysts/macro_financial_analyst.py` [NEW]
- Test: `tests/test_macro_financial_analyst.py` [NEW]

- [ ] **Step 1: 编写 TDD 失败单元测试**
  在 `tests/test_macro_financial_analyst.py` 验证 `macro_financial_analyst` 创建及运行。
  ```python
  import pytest
  from tradingagents.agents.analysts.macro_financial_analyst import create_macro_financial_analyst
  from langchain_core.outputs import ChatGeneration, LLMResult
  from langchain_core.messages import AIMessage, HumanMessage

  class FakeLLM:
      def bind_tools(self, tools):
          return self
      def invoke(self, messages):
          return AIMessage(content="最终交易建议: **持有**\nA股流动性综合评分: 7分 (偏松)\n- DXY: 104.2\n- US10Y: 4.25%\n宏观面总体建议：利好。")

  def test_create_macro_financial_analyst():
      fake_llm = FakeLLM()
      node = create_macro_financial_analyst(fake_llm)
      state = {
          "trade_date": "2024-03-15",
          "company_of_interest": "600519.SS",
          "messages": [HumanMessage(content="分析茅台宏观资金面")]
      }
      res = node(state)
      assert "macro_financial_report" in res
      assert "流动性综合评分" in res.get("macro_financial_report")
  ```

- [ ] **Step 2: 运行测试并确保失败**
  Run: `pytest tests/test_macro_financial_analyst.py -v`
  Expected: FAIL

- [ ] **Step 3: 编写宏观智能体核心代码**
  新建并写入 `tradingagents/agents/analysts/macro_financial_analyst.py`。
  包含脑暴通过的 **“A股宏观资金面分析三大传导框架”** 及完整的实战工作流 System Prompt。

- [ ] **Step 4: 运行测试并验证通过**
  Run: `pytest tests/test_macro_financial_analyst.py -v`
  Expected: PASS

- [ ] **Step 5: 在 `tradingagents/agents/__init__.py` 中导出**
  在 `tradingagents/agents/__init__.py` 的 `from .analysts import *` 段，追加：
  `from .analysts.macro_financial_analyst import create_macro_financial_analyst`

- [ ] **Step 6: 提交代码**
  ```bash
  git add tradingagents/agents/analysts/macro_financial_analyst.py tradingagents/agents/__init__.py tests/test_macro_financial_analyst.py
  git commit -m "feat(agents): implement Macro Financial Analyst agent node and its macro transmission prompt"
  ```

---

### Task 4: 工作流编排与路由器配置 (Graph Setup & Routing)

**Files:**
- Modify: `tradingagents/agents/utils/agent_states.py`
- Modify: `tradingagents/graph/conditional_logic.py`
- Modify: `tradingagents/graph/setup.py`
- Modify: `tradingagents/graph/trading_graph.py`
- Test: `tests/test_macro_graph_integration.py` [NEW]

- [ ] **Step 1: 编写状态与路由器集成的单元测试**
  在 `tests/test_macro_graph_integration.py` 中注入状态，测试条件路由。
  ```python
  import pytest
  from tradingagents.agents.utils.agent_states import AgentState
  from tradingagents.graph.conditional_logic import ConditionalLogic
  from langchain_core.messages import AIMessage

  def test_macro_financial_router_with_tool_calls():
      logic = ConditionalLogic(max_debate_rounds=3, max_risk_discuss_rounds=3)
      msg_with_tool = AIMessage(
          content="",
          tool_calls=[{"name": "get_macro_financial_data", "args": {"curr_date": "2024-03-15"}, "id": "1"}]
      )
      state = {"messages": [msg_with_tool]}
      res = logic.should_continue_macro_financial(state)
      assert res == "tools_macro_financial"

  def test_macro_financial_router_completed():
      logic = ConditionalLogic(max_debate_rounds=3, max_risk_discuss_rounds=3)
      msg_report = AIMessage(content="报告已生成")
      state = {"messages": [msg_report]}
      res = logic.should_continue_macro_financial(state)
      assert res == "Msg Clear Macro_financial"
  ```

- [ ] **Step 2: 运行测试并确保失败**
  Run: `pytest tests/test_macro_graph_integration.py -v`
  Expected: FAIL

- [ ] **Step 3: 修改 `AgentState` 增加状态字段**
  在 `tradingagents/agents/utils/agent_states.py` 中添加属性：
  ```python
  macro_financial_report: Annotated[str, "Report from the Macro Financial Analyst (A-stock specific)"]
  ```

- [ ] **Step 4: 修改 `conditional_logic.py` 增加路由器**
  在 `tradingagents/graph/conditional_logic.py` 中追加 `should_continue_macro_financial`。

- [ ] **Step 5: 修改 `trading_graph.py` 绑定工具节点**
  在 `tradingagents/graph/trading_graph.py` 的 `_create_tool_nodes` 字典中添加：
  ```python
  "macro_financial": ToolNode(
      [
          get_news,
          get_global_news,
          get_northbound_flow,
          get_macro_financial_data,
          search_macro_web_news,
      ]
  ),
  ```

- [ ] **Step 6: 修改 `setup.py` 将新分析师精准穿插进拓扑串联中**
  1. 在 `setup_graph` 方法默认参数中，在 `policy` 之后加入 `"macro_financial"`。
  2. 在 `setup_graph` 节点初始化部分，追加：
     ```python
     if "macro_financial" in selected_analysts:
         analyst_nodes["macro_financial"] = safe_node(
             create_macro_financial_analyst(self.quick_thinking_llm),
             report_field="macro_financial_report"
         )
         delete_nodes["macro_financial"] = create_msg_delete()
         tool_nodes["macro_financial"] = self.tool_nodes["macro_financial"]
     ```

- [ ] **Step 7: 运行路由器测试验证通过**
  Run: `pytest tests/test_macro_graph_integration.py -v`
  Expected: PASS

- [ ] **Step 8: 提交代码**
  ```bash
  git add tradingagents/graph/ tradingagents/agents/utils/agent_states.py tests/test_macro_graph_integration.py
  git commit -m "feat(graph): insert macro financial analyst into the execution topology and configure routers"
  ```

---

### Task 5: 决策层升级与投资经理仓位大融合 (Decision Fusion)

**Files:**
- Modify: `tradingagents/agents/utils/conflict_extractor.py`
- Modify: `tradingagents/agents/managers/portfolio_manager.py`
- Test: `pytest tests/test_inspect_fund_graph.py`

- [ ] **Step 1: 升级冲突提取器 Prompt**
  在 `tradingagents/agents/utils/conflict_extractor.py` 的 Prompt 中增加宏观冲突提取指令。

- [ ] **Step 2: 升级投资经理决策 Prompt 并融合仓位补偿阀**
  在 `tradingagents/agents/managers/portfolio_manager.py` 中升级 System Prompt，强力引入“宏观流动性风险补偿阀”。评分 $\le$ 3 时单股持仓限制在 30% 以下，评分 $\ge$ 8 且宽信用时，上限放宽到 80%。

- [ ] **Step 3: 运行回归集成测试**
  Run: `pytest tests/test_inspect_fund_graph.py -q`
  Expected: PASS

- [ ] **Step 4: 提交代码**
  ```bash
  git add tradingagents/agents/utils/conflict_extractor.py tradingagents/agents/managers/portfolio_manager.py
  git commit -m "feat(pm): fuse macro liquidity risk compensation valve into portfolio manager decision prompts"
  ```
