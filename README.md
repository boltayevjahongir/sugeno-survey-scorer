# Sugeno Survey Scorer

A Python implementation of a single-antecedent Sugeno (0-order) fuzzy logic system for survey scoring with guaranteed monotonicity.

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.XXXXXXX.svg)](https://doi.org/10.5281/zenodo.XXXXXXX)

## Features

- ✅ **Monotonicity Guaranteed** - Always increases with better responses
- ✅ **Fuzzy Logic Integration** - Handles uncertainty in survey responses
- ✅ **0-10 Normalized Scoring** - Intuitive interpretation
- ✅ **Configurable Weights** - Adjustable question importance
- ✅ **Mathematically Rigorous** - Based on Sugeno fuzzy inference
- ✅ **Production Ready** - Well-tested and documented

## Quick Start

```python
from main import SugenoSurveyScorer

# Initialize scorer
scorer = SugenoSurveyScorer()

# Sample survey responses
payload = {
    "Q1": [30, 70],        # 30% YES, 70% NO
    "Q2": [20, 40, 40],    # 20% EASY, 40% MID, 40% HARD
    "Q3": [35, 20, 45],
    "Q4": [45, 10, 45],
    "Q5": [25, 35, 40],
    "Q6": [15, 40, 45],
}

# Get normalized score (0-10)
score = scorer.score10(payload)
print(f"Survey Score: {score:.2f}/10")