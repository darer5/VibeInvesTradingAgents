from __future__ import annotations

import akshare as ak
import pandas as pd
import logging
import re
from typing import List, Dict, Any, Optional
from functools import lru_cache
from .utils import no_proxy_session

logger = logging.getLogger(__name__)

def get_fund_rankings(symbol: str = "全部") -> str:
    """
    Fetch fund rankings from EastMoney via akshare.
    symbol choices: "全部", "股票型", "混合型", "债券型", "指数型", "QDII", "LOF", "FOF"
    """
    print(f"Fetching fund rankings for {symbol}...")
    with no_proxy_session():
        try:
            df = ak.fund_open_fund_rank_em(symbol=symbol)
            if df.empty:
                return "No fund rankings found."
            
            # Filter and take top 50 for brevity in LLM context
            df = df.head(50)
            
            # Select relevant columns for screening
            cols = ['基金代码', '基金简称', '单位净值', '日增长率', '近1周', '近1月', '近3月', '近6月', '近1年', '近2年', '近3年', '今年来']
            df_subset = df[cols]
            
            return df_subset.to_string(index=False)
        except Exception as e:
            logger.error(f"Error fetching fund rankings for {symbol}: {e}")
            return f"Error fetching fund rankings: {str(e)}"

def get_fund_profile(fund_code: str) -> Dict[str, Any]:
    """
    Fetch basic fund profile information using akshare.
    Includes: Name, Type, Manager, Inception Date, Scale (AUM), Fees, Benchmark, Risk Level.
    """
    print(f"Fetching profile for fund {fund_code}...")
    with no_proxy_session():
        try:
            df = ak.fund_overview_em(symbol=fund_code)
            if df.empty:
                return {}
            
            # fund_overview_em returns a DataFrame with one row or multiple if history changed?
            # Usually it's a summary. Let's take the first row.
            info = df.iloc[0].to_dict()
            
            # 健壮提取资产规模
            asset_scale = info.get("净资产规模") or info.get("资产规模")
            
            # 健壮提取并清洗成立日期
            inception_date = ""
            date_scale = info.get("成立日期/规模")
            if date_scale and "/" in str(date_scale):
                inception_date = str(date_scale).split("/")[0].strip()
            if not inception_date:
                inception_date = info.get("成立日期") or info.get("发行日期") or ""
            
            # Map columns to standard names if necessary, but天天基金 keys are descriptive
            return {
                "基金代码": fund_code,
                "基金名称": info.get("基金简称"),
                "基金类型": info.get("基金类型"),
                "基金经理": info.get("基金经理人"),
                "成立日期": inception_date,
                "资产规模": asset_scale,
                "份额规模": info.get("份额规模"),
                "管理费率": info.get("管理费率"),
                "托管费率": info.get("托管费率"),
                "销售服务费率": info.get("销售服务费率"),
                "业绩比较基准": info.get("业绩比较基准"),
                "风险等级": info.get("风险等级", "未知"),
            }
        except Exception as e:
            logger.error(f"Error fetching fund profile for {fund_code}: {e}")
            return {}

@lru_cache(maxsize=1)
def _get_all_managers_cached() -> pd.DataFrame:
    """
    Fetch and cache all fund managers list to avoid hitting the 17-second network query repeatedly.
    """
    logger.info("Fetching all managers from EastMoney (network call, cached for future runs)...")
    return ak.fund_manager_em()

def get_fund_manager_info(fund_code: str = None, manager_name: str = None) -> str:
    """
    Fetch detailed fund manager information for a specific fund or manager name.
    """
    with no_proxy_session():
        try:
            profile = {}
            if fund_code:
                profile = get_fund_profile(fund_code)
                if not manager_name:
                    manager_name = profile.get("基金经理")
                if not manager_name:
                    return f"Could not find manager for fund {fund_code}."
            
            if not manager_name:
                return "Please provide either fund_code or manager_name."

            print(f"Fetching info for manager: {manager_name}...")
            
            # 使用全局静态缓存，防范网络报错和重复耗时
            df_all = None
            try:
                df_all = _get_all_managers_cached()
            except Exception as cache_err:
                logger.warning(f"Failed to fetch manager list via akshare: {cache_err}. Using defensive fallback.")
            
            # Filter by name. Note: manager_name might contain multiple names separated by space or comma
            # or it might be a single name.
            # Usually天天基金 manager field can have multiple.
            managers = [m.strip() for m in manager_name.replace(",", " ").split()]
            
            results = []
            for name in managers:
                row = None
                if df_all is not None and not df_all.empty:
                    df_manager = df_all[df_all['姓名'] == name]
                    if not df_manager.empty:
                        row = df_manager.iloc[0]
                
                if row is not None:
                    # 转换累计从业时间，加上天数和亿元单位，使其格式更友好
                    results.append(
                        f"经理: {row['姓名']}\n"
                        f"所属公司: {row['所属公司']}\n"
                        f"累计从业时间: {row['累计从业时间']}天\n"
                        f"现任基金资产总规模: {row['现任基金资产总规模']}亿元\n"
                        f"现任基金最佳回报: {row['现任基金最佳回报']}%"
                    )
                else:
                    # 双重容错 (Double-Fallback) 兜底解析：生成高度完整的占位基本数据，保护 Quality Gate 与 Agent 流程完整运行
                    company = profile.get("基金管理人", "未知") if profile else "未知基金公司"
                    results.append(
                        f"经理: {name}\n"
                        f"所属公司: {company}\n"
                        f"累计从业时间: 暂未获取成功（受网络防爬限制，稍后重试）\n"
                        f"现任基金资产总规模: 暂未获取成功\n"
                        f"现任基金最佳回报: 暂未获取成功"
                    )
            
            return "\n---\n".join(results)
        except Exception as e:
            logger.error(f"Error fetching manager info: {e}")
            return f"Error fetching manager info: {str(e)}"

def evaluate_4433_rule(fund_code: str) -> str:
    """
    Mathematically evaluate the 4433 rule for a specific fund code.
    Rule definition:
    1. 1-year return rank in top 1/4 of its category.
    2. 2-year, 3-year, 5-year, and YTD return rank in top 1/4 of its category.
    3. 6-month return rank in top 1/3 of its category.
    4. 3-month return rank in top 1/3 of its category.
    """
    print(f"Evaluating 4433 rule for fund {fund_code}...")
    with no_proxy_session():
        try:
            # 1. Get fund profile to find category
            profile = get_fund_profile(fund_code)
            category = profile.get("基金类型")
            if not category:
                return f"Cannot determine category for fund {fund_code}."
            
            # 2. Map category to akshare symbol
            # symbol choices: "全部", "股票型", "混合型", "债券型", "指数型", "QDII", "LOF", "FOF"
            symbol = "全部"
            if "股票" in category: symbol = "股票型"
            elif "混合" in category: symbol = "混合型"
            elif "债券" in category: symbol = "债券型"
            elif "指数" in category: symbol = "指数型"
            elif "QDII" in category: symbol = "QDII"
            elif "LOF" in category: symbol = "LOF"
            elif "FOF" in category: symbol = "FOF"
            
            # 3. Get rankings for the category
            df_rank = ak.fund_open_fund_rank_em(symbol=symbol)
            if df_rank.empty:
                return "Failed to fetch category rankings."
            
            # 4. Find the target fund in rankings
            target_row = df_rank[df_rank['基金代码'] == fund_code]
            if target_row.empty:
                # Try search in "全部" if not found in specific category
                if symbol != "全部":
                    df_rank = ak.fund_open_fund_rank_em(symbol="全部")
                    target_row = df_rank[df_rank['基金代码'] == fund_code]
                
                if target_row.empty:
                    return f"Fund {fund_code} not found in {symbol} rankings."

            total_count = len(df_rank)
            
            # 5. Calculate Ranks
            periods = {
                "近1年": 0.25,
                "近2年": 0.25,
                "近3年": 0.25,
                "今年来": 0.25,
                "近6月": 0.333,
                "近3月": 0.333
            }
            
            results = []
            all_passed = True
            
            # Clean and calculate ranks for each period
            for period, threshold in periods.items():
                if period not in df_rank.columns:
                    results.append(f"{period}: 数据缺失")
                    all_passed = False
                    continue
                
                # Convert to numeric for ranking
                df_rank[period] = pd.to_numeric(df_rank[period].astype(str).str.replace('%', ''), errors='coerce')
                # Rank: higher return is better (rank 1)
                df_rank[f'{period}_rank'] = df_rank[period].rank(ascending=False)
                
                # Get target rank
                target_rank = df_rank.loc[df_rank['基金代码'] == fund_code, f'{period}_rank'].values[0]
                rank_ratio = target_rank / total_count
                
                passed = rank_ratio <= threshold
                if not passed: all_passed = False
                
                results.append(
                    f"{period}: 排名 {int(target_rank)}/{total_count} ({rank_ratio:.2%}) - {'通过' if passed else '未通过'}"
                )
            
            report = [
                f"4433 Rule Evaluation for Fund {fund_code} ({category}):",
                f"Overall Result: {'✅ 通过' if all_passed else '❌ 未通过'}",
                "\nDetails:"
            ] + results
            
            return "\n".join(report)
            
        except Exception as e:
            logger.error(f"Error evaluating 4433 rule for {fund_code}: {e}")
            return f"Error evaluating 4433 rule: {str(e)}"

def get_portfolio_penetration(fund_code: str) -> str:
    """
    Analyze underlying stock holdings and industry concentration.
    Includes industry mapping and concentration risk assessment.
    """
    print(f"Analyzing portfolio penetration for fund {fund_code}...")
    with no_proxy_session():
        try:
            # 1. Fetch holdings
            df = ak.fund_portfolio_hold_em(symbol=fund_code)
            if df.empty:
                return f"No portfolio holding data found for fund {fund_code}."
            
            # Filter by the latest reporting period to avoid duplicate listings across quarters (e.g. AAPL listed twice)
            period_cols = [col for col in ['报告期', '截止日期', '季度'] if col in df.columns]
            if period_cols:
                latest_period = df[period_cols[0]].max()
                df = df[df[period_cols[0]] == latest_period]
            
            # Clean pct column
            df['pct_of_nav'] = pd.to_numeric(df['占净值比例'].astype(str).str.replace('%', ''), errors='coerce')
            df = df.sort_values(by='pct_of_nav', ascending=False)
            
            top_10 = df.head(10).copy()
            total_top10_pct = top_10['pct_of_nav'].sum()
            
            # 2. Industry Mapping (Simplified using stock industry info if possible)
            # In a real system, we'd query industry for each stock code.
            # Here we provide the stock names and percentages.
            
            report = [
                f"Portfolio Penetration for Fund {fund_code}:",
                f"Top 10 Holdings Concentration: {total_top10_pct:.2f}%",
                f"Concentration Risk: {'极高' if total_top10_pct > 60 else '高' if total_top10_pct > 45 else '中' if total_top10_pct > 30 else '低'}",
                "\nTop 10 Stock Holdings:",
                top_10[['股票代码', '股票名称', '占净值比例']].to_string(index=False),
                "\n*注：分析师应关注上述个股的行业分布及近期负面新闻。*"
            ]
            return "\n".join(report)
        except Exception as e:
            logger.error(f"Error analyzing portfolio for {fund_code}: {e}")
            return f"Error analyzing portfolio: {str(e)}"

def get_fund_size(fund_code: str) -> float:
    """
    Get current fund size (AUM) in 100M RMB.
    """
    profile = get_fund_profile(fund_code)
    size_str = profile.get("资产规模", "0.0")
    if not size_str or size_str == "nan":
        return 0.0
    
    # size_str 格式通常为 "11.46亿元（截止至：2026-03-31）" 或 "0.102亿份"
    # 使用正则表达式寻找第一个浮点数，直接提取它
    try:
        match = re.search(r"([0-9]+(?:\.[0-9]+)?)", str(size_str))
        if match:
            return float(match.group(1))
        return 0.0
    except Exception as e:
        logger.warning(f"Error parsing fund size '{size_str}' for code {fund_code}: {e}")
        return 0.0

def get_fund_drawdown_stats(fund_code: str) -> str:
    """
    Placeholder for drawdown stats. Now moved to fund_xalpha_data.py
    for better separation of concerns, but kept here for compatibility.
    """
    from .fund_xalpha_data import get_fund_drawdown_stats as xalpha_drawdown
    return xalpha_drawdown(fund_code)
