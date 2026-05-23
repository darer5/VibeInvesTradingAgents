from __future__ import annotations

# TradingAgents/graph/reflection.py

from typing import Any


class Reflector:
    """Handles reflection on trading decisions."""

    def __init__(self, quick_thinking_llm: Any):
        """Initialize the reflector with an LLM."""
        self.quick_thinking_llm = quick_thinking_llm
        self.log_reflection_prompt = self._get_log_reflection_prompt()

    def _get_log_reflection_prompt(self) -> str:
        """Concise prompt for reflect_on_final_decision (Phase B log entries).

        Produces 2-4 sentences of plain prose — compact enough to be re-injected
        into future agent prompts without bloating the context window.
        """
        return (
            "你是一名交易分析师，正在复盘已知结果的过去决策。\n"
            "写下正好 2-4 句纯文本（不要列表、标题或 Markdown）。\n\n"
            "按顺序包含：\n"
            "1. 方向性判断是否正确？（引用超额收益 Alpha 数值）\n"
            "2. 投资逻辑中的哪一部分成立或失效了？\n"
            "3. 一个可以应用到下次类似分析的具体教训。\n\n"
            "请务必具体且简洁。你的输出将原样存储在决策日志中并由未来的分析师阅读，因此每个字都必须有其实际价值。"
            "请务必全程使用简体中文回答。"
        )

    def reflect_on_final_decision(
        self,
        final_decision: str,
        raw_return: float,
        alpha_return: float,
    ) -> str:
        """Single reflection call on the final trade decision with outcome context.

        Used by Phase B deferred reflection. The final_trade_decision already
        synthesises all analyst insights, so no separate market context is needed.
        """
        messages = [
            ("system", self.log_reflection_prompt),
            (
                "human",
                (
                    f"原始收益率: {raw_return:+.1%}\n"
                    f"相对于沪深 300 的超额收益 (Alpha): {alpha_return:+.1%}\n\n"
                    f"最终决策:\n{final_decision}"
                ),
            ),
        ]
        return self.quick_thinking_llm.invoke(messages).content
