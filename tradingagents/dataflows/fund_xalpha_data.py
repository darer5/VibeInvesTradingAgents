from __future__ import annotations

import xalpha as xa
import pandas as pd
import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

def get_fund_drawdown_stats(fund_code: str) -> str:
    """
    Calculate drawdown stats using xalpha for high precision.
    Includes Max Drawdown, Annualized Return, and Sharpe Ratio if available.
    """
    print(f"Calculating xalpha stats for fund {fund_code}...")
    try:
        # xalpha fundinfo uses 天天基金 data
        fund = xa.fundinfo(fund_code)
        
        # Max drawdown
        mdd = fund.max_drawdown()
        
        # Annualized return (inception to now)
        # Note: xalpha might return a tuple or float depending on version/method
        ann_return = fund.annualized_returns()
        
        # Current NAV and date
        # fund.price is a list of tuples (date, price)
        latest_date, latest_price = fund.price[-1]
        
        # Period drawdowns
        # xalpha doesn't have direct 1y/3y mdd in fundinfo easily without slicing
        # But we can get the underlying price dataframe
        df = pd.DataFrame(fund.price, columns=['date', 'price'])
        df['date'] = pd.to_datetime(df['date'])
        df.set_index('date', inplace=True)
        
        def calc_mdd(prices):
            if prices.empty: return 0.0
            cummax = prices.cummax()
            dd = (prices - cummax) / cummax
            return dd.min()

        mdd_1y = calc_mdd(df[df.index >= (pd.Timestamp.now() - pd.DateOffset(years=1))]['price'])
        mdd_3y = calc_mdd(df[df.index >= (pd.Timestamp.now() - pd.DateOffset(years=3))]['price'])

        report = [
            f"xalpha Analysis for Fund {fund_code}:",
            f"- Max Drawdown (Total): {mdd[0]:.2%}" if isinstance(mdd, tuple) else f"- Max Drawdown (Total): {mdd:.2%}",
            f"- Max Drawdown (Last 1 Year): {mdd_1y:.2%}",
            f"- Max Drawdown (Last 3 Years): {mdd_3y:.2%}",
            f"- Annualized Return: {ann_return:.2%}" if isinstance(ann_return, float) else f"- Annualized Return: {ann_return}",
            f"- Latest Price: {latest_price:.4f} ({latest_date})"
        ]
        
        return "\n".join(report)
    except Exception as e:
        logger.warning(f"xalpha analysis failed for {fund_code}: {e}. Activating robust EM fallback...")
        try:
            import akshare as ak
            # 1. 抓取天天基金原始历史单位净值
            df_nav = ak.fund_open_fund_info_em(symbol=fund_code, indicator="单位净值走势")
            if df_nav.empty:
                raise ValueError(f"akshare fund_open_fund_info_em returned empty data for {fund_code}")
            
            # 2. 精准归一化“净值日期”与“单位净值”
            date_col = None
            nav_col = None
            for col in df_nav.columns:
                if '日期' in str(col) or 'date' in str(col).lower():
                    date_col = col
                if '单位净值' in str(col) or '净值' in str(col) or 'value' in str(col).lower():
                    nav_col = col
            
            if not date_col or not nav_col:
                raise ValueError(f"Could not identify date or NAV column in df. Columns: {df_nav.columns.tolist()}")
            
            # 清洗并整理数据
            df_nav = df_nav.dropna(subset=[date_col, nav_col])
            df_nav[date_col] = pd.to_datetime(df_nav[date_col])
            df_nav[nav_col] = pd.to_numeric(df_nav[nav_col], errors='coerce')
            df_nav = df_nav.dropna(subset=[nav_col])
            df_nav.set_index(date_col, inplace=True)
            df_nav = df_nav.sort_index()
            
            if df_nav.empty:
                raise ValueError("No valid rows after preprocessing NAV data")
            
            prices = df_nav[nav_col]
            
            # 3. 计算最大回撤的算法
            def calc_mdd_local(p_series):
                if p_series.empty:
                    return 0.0
                cummax = p_series.cummax()
                dd = (p_series - cummax) / cummax
                return dd.min()
            
            mdd_total = calc_mdd_local(prices)
            
            now_dt = pd.Timestamp.now()
            prices_1y = prices[prices.index >= (now_dt - pd.DateOffset(years=1))]
            mdd_1y = calc_mdd_local(prices_1y)
            
            prices_3y = prices[prices.index >= (now_dt - pd.DateOffset(years=3))]
            mdd_3y = calc_mdd_local(prices_3y)
            
            # 4. 计算年化收益率 (以最后一天净值 / 第一天净值)
            if len(prices) >= 2:
                p0 = prices.iloc[0]
                p1 = prices.iloc[-1]
                t0 = prices.index[0]
                t1 = prices.index[-1]
                days = (t1 - t0).days
                if days > 15 and p0 > 0:
                    ann_return = (p1 / p0) ** (365.25 / days) - 1.0
                else:
                    ann_return = 0.0
            else:
                ann_return = 0.0
            
            latest_date = prices.index[-1].strftime('%Y-%m-%d')
            latest_price = prices.iloc[-1]
            
            report = [
                f"xalpha Analysis for Fund {fund_code} (EM Fallback):",
                f"- Max Drawdown (Total): {mdd_total:.2%}",
                f"- Max Drawdown (Last 1 Year): {mdd_1y:.2%}",
                f"- Max Drawdown (Last 3 Years): {mdd_3y:.2%}",
                f"- Annualized Return: {ann_return:.2%}",
                f"- Latest Price: {latest_price:.4f} ({latest_date})"
            ]
            logger.info(f"Successfully calculated drawdown stats via EM Fallback for {fund_code}")
            return "\n".join(report)
            
        except Exception as fallback_err:
            logger.error(f"Fallback drawdown computation also failed for {fund_code}: {fallback_err}")
            return f"xalpha Analysis Error: {str(e)} | Fallback Error: {str(fallback_err)}"

def get_fund_alpha_beta(fund_code: str, benchmark: str = "000300") -> str:
    """
    Calculate Alpha and Beta against a benchmark using xalpha.
    """
    try:
        fund = xa.fundinfo(fund_code)
        bench = xa.indexinfo(benchmark)
        # xalpha correlation analysis
        # (This is more advanced, for now let's stick to basics)
        return "Alpha/Beta analysis currently unavailable."
    except Exception as e:
        return f"Correlation Analysis Error: {str(e)}"
