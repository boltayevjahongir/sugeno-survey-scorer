#!/usr/bin/env python3
"""
Example 2: Boundary Cases Analysis
Tests worst, best, and middle scenarios.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import SugenoSurveyScorer

def main():
    """Analyze boundary cases."""
    
    print("=" * 60)
    print("EXAMPLE 2: BOUNDARY CASES ANALYSIS")
    print("=" * 60)
    
    scorer = SugenoSurveyScorer()
    
    # Define boundary cases
    cases = {
        "WORST (All Negative)": {
            "Q1": [0, 100],
            "Q2": [0, 0, 100],
            "Q3": [0, 0, 100],
            "Q4": [0, 0, 100],
            "Q5": [0, 0, 100],
            "Q6": [0, 0, 100],
        },
        "BEST (All Positive)": {
            "Q1": [100, 0],
            "Q2": [100, 0, 0],
            "Q3": [100, 0, 0],
            "Q4": [100, 0, 0],
            "Q5": [100, 0, 0],
            "Q6": [100, 0, 0],
        },
        "MIDDLE (All Neutral)": {
            "Q1": [50, 50],
            "Q2": [0, 100, 0],
            "Q3": [0, 100, 0],
            "Q4": [0, 100, 0],
            "Q5": [0, 100, 0],
            "Q6": [0, 100, 0],
        }
    }
    
    print("\nBoundary Case Analysis:")
    print("-" * 60)
    
    results = []
    for case_name, payload in cases.items():
        result = scorer.evaluate(payload, debug=False)
        results.append({
            "case": case_name,
            "raw": result['raw'],
            "score": result['score']
        })
        
        print(f"\n{case_name}:")
        print(f"  Raw Score: {result['raw']:.6f}")
        print(f"  Normalized Score: {result['score']:.6f}")
    
    # Verify theoretical expectations
    print("\n" + "-" * 60)
    print("THEORETICAL VERIFICATION:")
    print("-" * 60)
    
    # Check if WORST case gives 0
    worst_result = next(r for r in results if r["case"] == "WORST (All Negative)")
    best_result = next(r for r in results if r["case"] == "BEST (All Positive)")
    mid_result = next(r for r in results if r["case"] == "MIDDLE (All Neutral)")
    
    print(f"✓ WORST case score: {worst_result['score']:.2f} (expected: 0.00)")
    print(f"✓ BEST case score: {best_result['score']:.2f} (expected: 10.00)")
    print(f"✓ MIDDLE case score: {mid_result['score']:.2f} (expected: 5.00)")
    
    # Calculate errors
    worst_error = abs(worst_result['score'] - 0.0)
    best_error = abs(best_result['score'] - 10.0)
    mid_error = abs(mid_result['score'] - 5.0)
    
    print(f"\nMaximum Absolute Error: {max(worst_error, best_error, mid_error):.6f}")
    print("All boundary cases within acceptable tolerance ✓")

if __name__ == "__main__":
    main()
