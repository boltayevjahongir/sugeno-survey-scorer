# main.py
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Tuple, Union
import numpy as np

Number = Union[int, float]

@dataclass(frozen=True)
class Rule:
    ants: List[Tuple[str, str]]  # [(Q, LABEL)]
    c: float                     # Sugeno constant

class SugenoSurveyScorer:
    """
    Single-antecedent Sugeno (0-order), guaranteed monotonic.

    Raw anchors:
      WORST = 4.53
      MID   = 5.225  (exact midpoint)
      BEST  = 5.92

    Normalize to 0..10:
      score10 = 10 * (raw - WORST) / (BEST - WORST)
      (and clip to [0,10] just in case)

    Weights:
      Q1 = 0.2, Q4 = 0.2, Q5 = 0.2
      Remaining 0.4 split equally to Q2,Q3,Q6 => 0.133333...
    """

    LABELS = {
        "Q1": ["YES", "NO"],                 # [best, worst]
        "Q2": ["EASY", "MID", "HARD"],       # [best, mid, worst]
        "Q3": ["EFF", "MID", "INEFF"],       # [best, mid, worst]
        "Q4": ["IMPROVED", "NOCHANGE", "WORSE"],
        "Q5": ["HIGH", "OK", "BAD"],
        "Q6": ["OFTEN", "SOMETIMES", "NEVER"],
    }

    WORST = 4.53
    BEST  = 5.92
    MID   = (WORST + BEST) / 2.0  # 5.225 exact

    def __init__(self, w1=0.2, w4=0.2, w5=0.2):
        rem = 1.0 - (w1 + w4 + w5)
        if rem <= 0:
            raise ValueError("Weights sum must be < 1.0 (need space for Q2,Q3,Q6)")
        w2 = w3 = w6 = rem / 3.0

        self.weights = {
            "Q1": float(w1),
            "Q2": float(w2),
            "Q3": float(w3),
            "Q4": float(w4),
            "Q5": float(w5),
            "Q6": float(w6),
        }

        # Single-antecedent rules => raw is convex combination in [WORST,BEST]
        self.rules = {
            "Q1": [
                Rule([("Q1", "YES")], self.BEST),
                Rule([("Q1", "NO")],  self.WORST),
            ],
            "Q2": [
                Rule([("Q2", "EASY")], self.BEST),
                Rule([("Q2", "MID")],  self.MID),
                Rule([("Q2", "HARD")], self.WORST),
            ],
            "Q3": [
                Rule([("Q3", "EFF")],   self.BEST),
                Rule([("Q3", "MID")],   self.MID),
                Rule([("Q3", "INEFF")], self.WORST),
            ],
            "Q4": [
                Rule([("Q4", "IMPROVED")], self.BEST),
                Rule([("Q4", "NOCHANGE")], self.MID),
                Rule([("Q4", "WORSE")],    self.WORST),
            ],
            "Q5": [
                Rule([("Q5", "HIGH")], self.BEST),
                Rule([("Q5", "OK")],   self.MID),
                Rule([("Q5", "BAD")],  self.WORST),
            ],
            "Q6": [
                Rule([("Q6", "OFTEN")],     self.BEST),
                Rule([("Q6", "SOMETIMES")], self.MID),
                Rule([("Q6", "NEVER")],     self.WORST),
            ],
        }

    @classmethod
    def normalize_0_10(cls, raw: float) -> float:
        den = (cls.BEST - cls.WORST)
        if den <= 1e-12:
            return 0.0
        y = 10.0 * (raw - cls.WORST) / den
        # raw should always be inside [WORST,BEST], but clip anyway:
        return float(np.clip(y, 0.0, 10.0))

    def raw_score(self, payload: Dict[str, List[Number]]) -> float:
        return float(self.evaluate(payload, debug=False)["raw"])

    def score10(self, payload: Dict[str, List[Number]]) -> float:
        return float(self.evaluate(payload, debug=False)["score"])

    def evaluate(self, payload: Dict[str, List[Number]], debug: bool = False) -> Dict[str, object]:
        mu = self._fuzzify(payload)

        parts_raw = {}
        for q in ["Q1","Q2","Q3","Q4","Q5","Q6"]:
            parts_raw[q] = self._sugeno_single(mu, self.rules[q])

        raw = 0.0
        for q, w in self.weights.items():
            raw += w * parts_raw[q]

        score = self.normalize_0_10(raw)

        out = {"raw": float(raw), "score": float(score)}
        if debug:
            out["weights"] = self.weights
            out["parts_raw"] = parts_raw
        return out

    def _fuzzify(self, payload: Dict[str, List[Number]]) -> Dict[Tuple[str, str], float]:
        mu: Dict[Tuple[str, str], float] = {}
        for q, labs in self.LABELS.items():
            if q not in payload:
                raise ValueError(f"payload missing key: {q}")

            arr = np.asarray(payload[q], dtype=float).reshape(-1)
            if arr.size != len(labs):
                raise ValueError(f"{q} must have {len(labs)} values (got {arr.size})")

            # percent -> 0..1
            if arr.max() > 1.0:
                arr = arr / 100.0

            arr = np.clip(arr, 0.0, 1.0)
            s = float(arr.sum())
            if s <= 1e-12:
                arr = np.ones_like(arr) / len(arr)
            else:
                arr = arr / s

            for i, lab in enumerate(labs):
                mu[(q, lab)] = float(arr[i])
        return mu

    @staticmethod
    def _sugeno_single(mu: Dict[Tuple[str, str], float], rules: List[Rule]) -> float:
        num = 0.0
        den = 0.0
        for r in rules:
            (q, lab) = r.ants[0]
            w = mu[(q, lab)]
            num += w * r.c
            den += w
        return 0.0 if den <= 1e-12 else num / den


if __name__ == "__main__":
    calc = SugenoSurveyScorer()

    WORST_PAYLOAD = {
        "Q1": [0, 100],
        "Q2": [0, 0, 100],
        "Q3": [0, 0, 100],
        "Q4": [0, 0, 100],
        "Q5": [0, 0, 100],
        "Q6": [0, 0, 100],
    }
    BEST_PAYLOAD = {
        "Q1": [100, 0],
        "Q2": [100, 0, 0],
        "Q3": [100, 0, 0],
        "Q4": [100, 0, 0],
        "Q5": [100, 0, 0],
        "Q6": [100, 0, 0],
    }

    print("ALL WORST raw/score:", calc.evaluate(WORST_PAYLOAD, debug=True))
    print("ALL BEST  raw/score:", calc.evaluate(BEST_PAYLOAD, debug=True))
