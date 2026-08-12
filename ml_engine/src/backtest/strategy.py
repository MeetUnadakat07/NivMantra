"""
Strategy Rule Parser and Condition Evaluator for NivMantra Auto-Backtester.
"""
import re
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class StrategyRuleParser:
    """
    Parses and evaluates technical and sentiment strategy rules.
    Examples: "RSI_14 < 30", "SMA_20 > SMA_50", "MACD_Hist > 0", "SENTIMENT > 0.1", "Close > SMA_200"
    """

    OPERATORS = {
        ">": lambda a, b: a > b,
        "<": lambda a, b: a < b,
        ">=": lambda a, b: a >= b,
        "<=": lambda a, b: a <= b,
        "==": lambda a, b: a == b,
    }

    def __init__(self, entry_rules: List[str], exit_rules: List[str]):
        self.entry_rules = entry_rules
        self.exit_rules = exit_rules

    def should_enter(self, row: Dict[str, Any], sentiment_score: float = 0.0) -> bool:
        """
        Returns True if ALL entry rules evaluate to True.
        """
        if not self.entry_rules:
            return False
        return all(self._evaluate_rule(rule, row, sentiment_score) for rule in self.entry_rules)

    def should_exit(self, row: Dict[str, Any], sentiment_score: float = 0.0) -> bool:
        """
        Returns True if ANY exit rule evaluates to True.
        """
        if not self.exit_rules:
            return False
        return any(self._evaluate_rule(rule, row, sentiment_score) for rule in self.exit_rules)

    def _evaluate_rule(self, rule: str, row: Dict[str, Any], sentiment_score: float) -> bool:
        """
        Evaluates a single rule string against a candle data dictionary.
        """
        rule_clean = rule.strip()
        if not rule_clean:
            return True

        # Match pattern: LHS OPERATOR RHS (e.g. "RSI_14 < 30" or "SMA_20 > SMA_50")
        pattern = r"^([A-Za-z0-9_]+)\s*(>=|<=|>|<|==)\s*([A-Za-z0-9_\.-]+)$"
        match = re.match(pattern, rule_clean)

        if not match:
            logger.warning(f"Unparseable strategy rule '{rule_clean}'. Defaulting to False.")
            return False

        left_var, op_str, right_var = match.groups()
        op_func = self.OPERATORS[op_str]

        # Resolve Left-Hand Side value
        val_left = self._resolve_value(left_var, row, sentiment_score)
        # Resolve Right-Hand Side value
        val_right = self._resolve_value(right_var, row, sentiment_score)

        if val_left is None or val_right is None:
            return False

        return op_func(val_left, val_right)

    @staticmethod
    def _resolve_value(token: str, row: Dict[str, Any], sentiment_score: float) -> Any:
        token_upper = token.upper()

        if token_upper == "SENTIMENT":
            return sentiment_score

        # Check if token is a direct numeric constant
        try:
            return float(token)
        except ValueError:
            pass

        # Case-insensitive lookup in row dictionary
        for k, v in row.items():
            if str(k).upper() == token_upper:
                return float(v) if v is not None else None

        return None
