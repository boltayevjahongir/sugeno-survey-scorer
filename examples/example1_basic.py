#!/usr/bin/env python3
"""
Example 1: Basic Usage of SugenoSurveyScorer
Demonstrates basic functionality with default settings.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import SugenoSurveyScorer

def main():
    """Main function demonstrating basic usage."""
    
    print("=" * 60)
    print("EXAMPLE 1: BASIC USAGE OF SUGENO SURVEY SCORER")
    print("=" * 60)
    
    # Initialize the scorer
    scorer = SugenoSurveyScorer()
    
    # Example survey responses (percentages)
    payload = {
        "Q1": [30, 70],        # 30% YES, 70% NO
        "Q2": [20, 40, 40],    # 20% EASY, 40% MID, 40% HARD
        "Q3": [35, 20, 45],    # 35% EFF, 20% MID, 45% INEFF
        "Q4": [45, 10, 45],    # 45% IMPROVED, 10% NOCHANGE, 45% WORSE
        "Q5": [25, 35, 40],    # 25% HIGH, 35% OK, 40% BAD
        "Q6": [15, 40, 45],    # 15% OFTEN, 40% SOMETIMES, 45% NEVER
    }
    
    print("\n1. Survey Response Data:")
    print("-" * 40)
    for q, values in payload.items():
        print(f"{q}: {values}")
    
    # Get detailed evaluation
    print("\n2. Detailed Evaluation:")
    print("-" * 40)
    result = scorer.evaluate(payload, debug=True)
    
    print(f"Raw Score: {result['raw']:.6f}")
    print(f"Normalized Score (0-10): {result['score']:.6f}")
    
    print("\n3. Per-Question Breakdown:")
    print("-" * 40)
    for q, score in result['parts_raw'].items():
        weight = scorer.weights[q]
        contribution = weight * score
        print(f"{q}: raw={score:.4f}, weight={weight:.4f}, contribution={contribution:.4f}")
    
    print("\n4. Weights Summary:")
    print("-" * 40)
    total_weight = sum(scorer.weights.values())
    for q, w in scorer.weights.items():
        print(f"{q}: {w:.4f} ({w/total_weight*100:.1f}%)")
    
    print("\n" + "=" * 60)
    print(f"FINAL SCORE: {result['score']:.2f}/10")
    print("=" * 60)

if __name__ == "__main__":
    main()
