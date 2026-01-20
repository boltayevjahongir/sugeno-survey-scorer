#!/usr/bin/env python3
"""
Example 4: Comprehensive Sensitivity Analysis
Tests how individual question changes affect the score.
"""

import sys
import os
import numpy as np
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import SugenoSurveyScorer

def analyze_question_sensitivity(scorer, base_payload, question, variations):
    """Analyze sensitivity of a specific question."""
    scores = []
    
    for variation in variations:
        payload = base_payload.copy()
        payload[question] = variation
        score = scorer.score10(payload)
        scores.append(score)
    
    return scores

def main():
    """Perform comprehensive sensitivity analysis."""
    
    print("=" * 60)
    print("EXAMPLE 4: COMPREHENSIVE SENSITIVITY ANALYSIS")
    print("=" * 60)
    
    scorer = SugenoSurveyScorer()
    
    # Base payload
    base_payload = {
        "Q1": [50, 50],
        "Q2": [33, 34, 33],
        "Q3": [33, 34, 33],
        "Q4": [33, 34, 33],
        "Q5": [33, 34, 33],
        "Q6": [33, 34, 33],
    }
    
    base_score = scorer.score10(base_payload)
    print(f"\nBase Score: {base_score:.6f}")
    print("-" * 60)
    
    # Define variations for each question type
    q1_variations = [
        [100, 0],   # All YES
        [75, 25],   # Mostly YES
        [50, 50],   # Equal
        [25, 75],   # Mostly NO
        [0, 100],   # All NO
    ]
    
    q_triple_variations = [
        [100, 0, 0],   # All Best
        [70, 20, 10],  # Mostly Best
        [33, 34, 33],  # Equal
        [10, 20, 70],  # Mostly Worst
        [0, 0, 100],   # All Worst
    ]
    
    # Analyze each question
    questions = ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6"]
    
    sensitivity_results = {}
    
    for q in questions:
        print(f"\n{q} Sensitivity Analysis:")
        print("-" * 40)
        
        if q == "Q1":
            variations = q1_variations
        else:
            variations = q_triple_variations
        
        scores = analyze_question_sensitivity(scorer, base_payload, q, variations)
        
        sensitivity_results[q] = {
            "scores": scores,
            "min": min(scores),
            "max": max(scores),
            "range": max(scores) - min(scores),
            "variations": variations
        }
        
        for i, (variation, score) in enumerate(zip(variations, scores)):
            change = score - base_score
            print(f"  Variation {i+1}: {variation} -> Score: {score:.4f} (Δ={change:+.4f})")
        
        print(f"  Score Range: {min(scores):.4f} - {max(scores):.4f}")
        print(f"  Total Impact: {max(scores)-min(scores):.4f}")
    
    # Summary analysis
    print("\n" + "=" * 60)
    print("SENSITIVITY SUMMARY:")
    print("=" * 60)
    
    # Sort by impact (range)
    sorted_by_impact = sorted(
        sensitivity_results.items(),
        key=lambda x: x[1]['range'],
        reverse=True
    )
    
    print("\nQuestions ranked by impact (highest to lowest):")
    print("-" * 50)
    
    for rank, (q, data) in enumerate(sorted_by_impact, 1):
        print(f"{rank}. {q}: Range = {data['range']:.4f}")
    
    # Most and least sensitive questions
    most_sensitive = sorted_by_impact[0][0]
    least_sensitive = sorted_by_impact[-1][0]
    
    print(f"\nMost sensitive question: {most_sensitive}")
    print(f"Least sensitive question: {least_sensitive}")
    
    # Weight vs Sensitivity correlation
    print("\nCorrelation with weights:")
    print("-" * 50)
    
    for q, data in sensitivity_results.items():
        weight = scorer.weights[q]
        impact = data['range']
        print(f"{q}: weight={weight:.4f}, impact={impact:.4f}, ratio={impact/weight:.4f}")
    
    print("\n" + "=" * 60)
    print("CONCLUSION: Impact depends on both weights and response distribution.")
    print("=" * 60)

if __name__ == "__main__":
    main()
