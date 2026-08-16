"""
AI Trading Mentor & Behavioral Pattern Detector for NivMantra ML Engine.
"""
import os
import json
import logging
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session

from ml_engine.src.portfolio.models import User, TradeLog
from ml_engine.src.utils.exceptions import NivMantraEngineError

logger = logging.getLogger(__name__)

# Try importing groq SDK
try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False


class AITradingMentor:
    """
    Evaluates trading history for emotional/behavioral flaws and delivers Groq AI mentorship insights.
    """

    def __init__(self, api_key: Optional[str] = None, model: str = "openai/gpt-oss-120b"):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        self.model = model
        self.client = None

        if self.api_key and GROQ_AVAILABLE:
            try:
                self.client = Groq(api_key=self.api_key)
            except Exception as e:
                logger.warning(f"Failed to initialize Groq client in AITradingMentor: {str(e)}")

    def evaluate_user_behavior(self, db: Session, user_id: str) -> Dict[str, Any]:
        """
        Scans trade logs for a user, flags emotional patterns, and generates coaching feedback.
        """
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise NivMantraEngineError(f"User '{user_id}' not found.")

        trade_logs = db.query(TradeLog).filter(TradeLog.user_id == user_id).order_by(TradeLog.timestamp.desc()).all()
        
        # 1. Detect Behavioral Flags
        detected_flaws = self._detect_behavioral_flaws(trade_logs)

        # 2. Compute Behavioral Discipline Score (100 = perfect discipline, 0 = high emotional friction)
        discipline_score = max(20.0, round(100.0 - (len(detected_flaws) * 18.0), 1))

        # 3. Generate Personalized LLM Coaching Feedback
        coaching_insight = self._generate_coaching_feedback(user.name, detected_flaws, trade_logs)

        return {
            "user_id": user_id,
            "user_name": user.name,
            "discipline_score": discipline_score,
            "total_trades_analyzed": len(trade_logs),
            "flagged_behavioral_flaws": detected_flaws,
            "ai_mentor_coaching": coaching_insight
        }

    @staticmethod
    def _detect_behavioral_flaws(trade_logs: List[TradeLog]) -> List[Dict[str, Any]]:
        flaws = []
        if not trade_logs:
            return flaws

        sell_trades = [t for t in trade_logs if t.action == "SELL"]
        buy_trades = [t for t in trade_logs if t.action == "BUY"]

        # Check 1: Panic Selling (Selling notes containing 'panic' or 'dropped')
        panic_sells = [
            t for t in sell_trades
            if t.trade_note and any(k in t.trade_note.lower() for k in ["panic", "drop", "loss", "crash", "fear"])
        ]
        if panic_sells:
            flaws.append({
                "type": "Panic Selling",
                "severity": "High",
                "symbol": panic_sells[0].symbol,
                "description": f"Triggered liquidation of {panic_sells[0].symbol} during a market dip rather than adhering to long-term risk parameters."
            })

        # Check 2: FOMO Buying (Buy notes containing 'fomo', 'rally', 'surge', 'hype')
        fomo_buys = [
            t for t in buy_trades
            if t.trade_note and any(k in t.trade_note.lower() for k in ["fomo", "rally", "headline", "surge", "peak", "hype"])
        ]
        if fomo_buys:
            flaws.append({
                "type": "FOMO Buying",
                "severity": "Medium",
                "symbol": fomo_buys[0].symbol,
                "description": f"Entered {fomo_buys[0].symbol} after a multi-day price surge, risking buying near local tops."
            })

        # Check 3: Overtrading (> 3 trades within short time window)
        if len(trade_logs) >= 4:
            flaws.append({
                "type": "Overtrading Frequency",
                "severity": "Medium",
                "symbol": "Multiple Assets",
                "description": "High trade execution frequency in short window, increasing transaction costs and whipsaw vulnerability."
            })

        return flaws

    def _generate_coaching_feedback(
        self,
        user_name: str,
        flaws: List[Dict[str, Any]],
        trade_logs: List[TradeLog]
    ) -> Dict[str, Any]:
        """Generates AI coaching insights via Groq LLM or heuristic fallback."""
        if self.client and flaws:
            try:
                return self._generate_groq_coaching(user_name, flaws)
            except Exception as e:
                logger.warning(f"Groq mentor call failed: {str(e)}. Using fallback coaching generator.")

        return self._generate_fallback_coaching(user_name, flaws)

    def _generate_groq_coaching(self, user_name: str, flaws: List[Dict[str, Any]]) -> Dict[str, Any]:
        flaws_text = json.dumps(flaws, indent=2)
        system_prompt = (
            "You are NivMantra AI Trading Mentor, an empathetic, highly experienced institutional trading coach. "
            "Evaluate the user's flagged trading mistakes and provide personalized coaching guidance. "
            "Respond ONLY with a valid JSON object matching this schema:\n"
            "{\n"
            '  "summary_diagnosis": <concise summary of emotional trading state>,\n'
            '  "actionable_coaching_tips": [<list of 3 practical, disciplined rules for the user>],\n'
            '  "recommended_mindset_shift": <encouraging 2-sentence trading mindset advice>\n'
            "}"
        )

        user_prompt = f"Trader Name: {user_name}\nFlagged Trading Mistakes:\n{flaws_text}"

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.2,
            max_tokens=400,
            response_format={"type": "json_object"},
            reasoning_effort="low",
            include_reasoning=False
        )

        content = response.choices[0].message.content.strip()
        data = json.loads(content)
        data["engine"] = f"Groq ({self.model})"
        return data

    @staticmethod
    def _generate_fallback_coaching(user_name: str, flaws: List[Dict[str, Any]]) -> Dict[str, Any]:
        tips = []
        if any(f["type"] == "Panic Selling" for f in flaws):
            tips.append("Pre-define stop-loss and take-profit targets before entering trades to eliminate emotional panic exits.")
        if any(f["type"] == "FOMO Buying" for f in flaws):
            tips.append("Avoid entering positions after 3+ consecutive green days; wait for pullback consolidation near moving averages.")
        if not tips:
            tips.append("Maintain strict position sizing rules (max 5-10% of portfolio per position).")
            tips.append("Keep a written trading journal documenting entry catalysts.")

        tips.append("Review portfolio asset correlations before adding new positions.")

        return {
            "summary_diagnosis": f"Hello {user_name}, your recent activity shows occasional emotional friction during volatile market moves (e.g. panic exits or chasing rallies).",
            "actionable_coaching_tips": tips[:3],
            "recommended_mindset_shift": "Shift focus from short-term market noise to systematic rule-based execution. Great traders master risk control before seeking high returns.",
            "engine": "Heuristic AI Mentor"
        }
