from __future__ import annotations

import re
from datetime import datetime
from typing import Annotated

REPORT_FIELDS = {
    "market": "market_report",
    "social": "sentiment_report",
    "news": "news_report",
    "fundamentals": "fundamentals_report",
    "policy": "policy_report",
    "macro_financial": "macro_financial_report",
    "hot_money": "hot_money_report",
    "lockup": "lockup_report",
}

ANALYST_NAMES = {
    "market": "技术分析师",
    "social": "情绪分析师",
    "news": "新闻分析师",
    "fundamentals": "基本面分析师",
    "policy": "政策分析师",
    "macro_financial": "宏观金融分析师",
    "hot_money": "游资追踪师",
    "lockup": "解禁监控师",
}

FUND_REPORT_FIELDS = {
    "fund_manager": "fund_manager_report",
    "fund_performance": "fund_performance_report",
    "fund_portfolio": "fund_portfolio_report",
}

FUND_ANALYST_NAMES = {
    "fund_manager": "基金经理分析师",
    "fund_performance": "业绩表现分析师",
    "fund_portfolio": "持仓穿透分析师",
}

MIN_REPORT_LENGTH = 200

FAILURE_MARKERS = [
    "无法获取",
    "I cannot retrieve",
    "I don't have access",
    "unable to fetch",
    "工具调用失败",
    "Rate limit",
    "404 Not Found",
    "timeout",
    "Connection error",
    "API key",
    "Context length exceeded",
]


def _check_date_freshness(report: str, trade_date: str) -> str | None:
    """Extract dates from report and compare with trade_date.
    Returns warning message if data is older than 3 days.
    """
    date_pattern = r"\d{4}-\d{2}-\d{2}"
    found_dates = re.findall(date_pattern, report)
    if not found_dates:
        return None

    try:
        target_dt = datetime.strptime(trade_date, "%Y-%m-%d")
        valid_dates = []
        for d in found_dates:
            try:
                valid_dates.append(datetime.strptime(d, "%Y-%m-%d"))
            except ValueError:
                continue

        if not valid_dates:
            return None

        max_report_date = max(valid_dates)
        diff_days = (target_dt - max_report_date).days

        if diff_days > 10: # Fund data usually updates less frequently (quarterly/daily)
            return f"数据可能过期(落后 {diff_days} 天)"
    except Exception:
        pass

    return None


def _hard_check_report(analyst_type: str, report: str, trade_date: str, is_fund: bool = False) -> tuple:
    """Run hard checks on a single report. Returns (grade, detail)."""
    if not report or not report.strip():
        return ("F", "报告为空")

    length = len(report.strip())
    if length < MIN_REPORT_LENGTH:
        return ("D", f"报告过短 ({length} chars < {MIN_REPORT_LENGTH})")

    failure_count = sum(1 for m in FAILURE_MARKERS if m in report)
    stripped = report
    for m in FAILURE_MARKERS:
        stripped = stripped.replace(m, "")
    if failure_count > 0 and len(stripped.strip()) < MIN_REPORT_LENGTH:
        return ("D", f"报告主要由失败信息构成 ({failure_count} 处)")

    has_table = "|" in report and "---" in report
    missing_count = report.count("[数据缺失")
    date_warning = _check_date_freshness(report, trade_date)

    issues = []
    if not has_table:
        issues.append("缺少汇总表格")
    if missing_count > 0:
        issues.append(f"{missing_count} 处数据缺失")
    if date_warning:
        issues.append(date_warning)

    # Fund specific data point validation
    if is_fund:
        if analyst_type == "fund_manager" and "从业时间" not in report:
            issues.append("缺少经理从业时间")
        if analyst_type == "fund_performance" and "4433" not in report:
            issues.append("缺少4433法则评估")
        if analyst_type == "fund_portfolio" and "持仓" not in report:
            issues.append("缺少持仓细节")

    if missing_count >= 3 or (date_warning and "过期" in date_warning):
        return ("C", "；".join(issues))
    if issues:
        return ("B", "；".join(issues))

    return ("A", f"完整 ({length} chars)")


def _build_review_prompt(
    reports: dict, trade_date: str, ticker: str, analyst_names: dict, analysis_type: str
) -> str:
    """Build the LLM review prompt."""
    report_sections = []
    for analyst_type, content in reports.items():
        name = analyst_names[analyst_type]
        if not content:
            content = "（报告为空）"
        if len(content) > 3000:
            content = content[:3000] + "\n... (truncated for review)"
        report_sections.append(f"### {name} ({analyst_type})\n{content}")

    all_reports = "\n\n".join(report_sections)

    instrument_type = "股票" if analysis_type == "stock" else "基金"
    analyst_rows = "\n".join([f"| {name} | A/B/C/D/F | 是否匹配交易日 | 列出缺失的必采项 | 简要说明 |" for name in analyst_names.values()])

    return f"""你是数据 quality 审核员。以下是分析师对 {instrument_type} {ticker} 在 {trade_date} 的研究报告。请逐一审核。

{all_reports}

---

请按以下格式输出审核结果（不要输出其他内容）：

## 数据质量审核报告

**标的**: {ticker} ({instrument_type}) | **日期**: {trade_date}

| 分析师 | 评级 | 数据时效 | 缺失项 | 备注 |
|--------|------|----------|--------|------|
{analyst_rows}

**整体评级**: A/B/C/D/F
**数据可信度**: 高/中/低
**建议**: （如有数据缺失，提醒辩论阶段谨慎使用该报告）

评级标准：
- A: 必采清单全部覆盖，数据时效匹配，有汇总表格
- B: 缺少 1-2 项非关键数据，整体可用
- C: 缺少 3+ 项或有数据时效问题，需谨慎使用
- D: 大量缺失或主要为失败信息，可信度低
- F: 报告为空或完全无效
"""


def create_quality_gate(llm):
    """Factory for the data quality gate node."""

    def quality_gate_node(state) -> dict:
        trade_date = state["trade_date"]
        ticker = state["company_of_interest"]
        analysis_type = state.get("analysis_type", "stock")
        is_fund = analysis_type == "fund"

        if is_fund:
            report_fields = FUND_REPORT_FIELDS
            analyst_names = FUND_ANALYST_NAMES
        else:
            report_fields = REPORT_FIELDS
            analyst_names = ANALYST_NAMES

        reports = {}
        for analyst_type, field in report_fields.items():
            reports[analyst_type] = state.get(field, "")

        hard_results = {}
        for analyst_type, report in reports.items():
            grade, detail = _hard_check_report(analyst_type, report, trade_date, is_fund)
            hard_results[analyst_type] = (grade, detail)

        hard_summary_lines = []
        for analyst_type, (grade, detail) in hard_results.items():
            name = analyst_names[analyst_type]
            hard_summary_lines.append(f"- {name}: [{grade}] {detail}")
        hard_summary = "\n".join(hard_summary_lines)

        fail_count = sum(
            1 for _, (g, _) in hard_results.items() if g in ("F", "D")
        )

        llm_review = ""
        if fail_count < len(report_fields) / 2 + 1:
            try:
                review_prompt = _build_review_prompt(reports, trade_date, ticker, analyst_names, analysis_type)
                response = llm.invoke(review_prompt)
                llm_review = response.content
            except Exception as e:
                llm_review = f"（LLM 复审失败: {type(e).__name__}: {e}）"

        summary = (
            f"## 数据质量门控结果\n\n"
            f"**标的**: {ticker} | **分析模式**: {'个股' if analysis_type == 'stock' else '基金'} | **交易日**: {trade_date}\n\n"
            f"### 硬检查结果\n{hard_summary}\n\n"
            f"### LLM 复审\n"
            f"{llm_review if llm_review else '（跳过 — 多数报告未通过硬检查）'}\n"
        )

        return {"data_quality_summary": summary}

    return quality_gate_node
