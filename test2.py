# test.py
# Only prints the final normalized score (0..10) for a given payload.
# Usage:
#   python test.py
# or:
#   PAYLOAD_JSON='{"Q1":[30,70],"Q2":[20,40,40],"Q3":[35,20,45],"Q4":[45,10,45],"Q5":[25,35,40],"Q6":[15,40,45]}' python test.py

import os, json
from main import SugenoSurveyScorer

DEFAULT_PAYLOAD = {
    "Q1": [30, 70],
    "Q2": [20, 40, 40],
    "Q3": [35, 20, 45],
    "Q4": [45, 10, 45],
    "Q5": [25, 35, 40],
    "Q6": [15, 40, 45],
}

def main():
    payload_json = os.getenv("PAYLOAD_JSON", "").strip()
    payload = json.loads(payload_json) if payload_json else DEFAULT_PAYLOAD

    calc = SugenoSurveyScorer()
    print(f"{calc.score10(payload):.6f}")

if __name__ == "__main__":
    main()




