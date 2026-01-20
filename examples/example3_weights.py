#!/usr/bin/env python3
"""
Example 3: Weight Sensitivity Analysis
Shows how different weight configurations affect scores.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import SugenoSurveyScorer

def main():
    """Analyze weight sensitivity."""
    
    print("=" * 60)
    print("EXAMPLE 3: WEIGHT SENSITIVITY ANALYSIS")
    print("=" * 60)
    
    # Default payload for comparison
    default_payload = {
        "Q1": [30, 70],
        "Q2": [20, 40, 40],
        "Q3": [35, 20, 45],
        "Q4": [45, 10, 45],
        "Q5": [25, 35, 40],
        "Q6": [15, 40, 45],
    }
    
    # Different weight configurations
    configs = [
        ("Default", (0.2, 0.2, 0.2)),
        ("Emphasis on Q1", (0.4, 0.2, 0.1)),
        ("Emphasis on Q4-Q5", (0.1, 0.3, 0.3)),
        ("Balanced", (0.15, 0.2, 0.15)),
        ("Equal Distribution", (1/6, 1/6, 1/6)),
    ]
    
    print("\nWeight Configurations and Their Effects:")
    print("-" * 60)
    
    baseline_score = None
    results = []
    
    for config_name, (w1, w4, w5) in configs:
        try:
            scorer = SugenoSurveyScorer(w1=w1, w4=w4, w5=w5)
            score = scorer.score10(default_payload)
            
            if config_name == "Default":
                baseline_score = score
            
            results.append({
                "config": config_name,
                "weights": (w1, w4, w5),
                "score": score,
                "difference": score - baseline_score if baseline_score else 0
            })
            
            print(f"\n{config_name}:")
            print(f"  Weights: Q1={w1:.3f}, Q4={w4:.3f}, Q5={w5:.3f}")
            print(f"  Score: {score:.6f}")
            
            if baseline_score and config_name != "Default":
                diff = score - baseline_score
                print(f"  Difference from default: {diff:+.6f}")
                print(f"  Percent change: {(diff/baseline_score*100):+.2f}%")
        
        except ValueError as e:
            print(f"\n{config_name}: Invalid weights - {e}")
    
    # Find most and least sensitive configurations
    if len(results) > 1:
        print("\n" + "-" * 60)
        print("SENSITIVITY ANALYSIS:")
        print("-" * 60)
        
        valid_results = [r for r in results if r.get('difference') is not None]
        if valid_results:
            max_increase = max(valid_results, key=lambda x: x['difference'])
            max_decrease = min(valid_results, key=lambda x: x['difference'])
            
            print(f"Maximum score increase: {max_increase['config']} (+{max_increase['difference']:.4f})")
            print(f"Maximum score decrease: {max_decrease['config']} ({max_decrease['difference']:.4f})")
            
            # Calculate sensitivity range
            scores = [r['score'] for r in valid_results]
            print(f"Score range: {min(scores):.4f} - {max(scores):.4f}")
            print(f"Total variation: {max(scores)-min(scores):.4f}")
    
    print("\n" + "=" * 60)
    print("CONCLUSION: Weights significantly impact final scores.")
    print("Choose weights based on domain importance.")
    print("=" * 60)

if __name__ == "__main__":
    main()
