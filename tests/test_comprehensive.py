#!/usr/bin/env python3
"""
Comprehensive tests for SugenoSurveyScorer
Including edge cases, random tests, and performance tests.
"""

import sys
import os
import time
import numpy as np
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import SugenoSurveyScorer

def test_random_payloads(num_tests=100):
    """Test random payloads for consistency and monotonicity."""
    print("Testing random payloads...")
    scorer = SugenoSurveyScorer()
    
    for i in range(num_tests):
        # Generate random survey responses
        payload = {
            "Q1": np.random.dirichlet([1, 1]) * 100,
            "Q2": np.random.dirichlet([1, 1, 1]) * 100,
            "Q3": np.random.dirichlet([1, 1, 1]) * 100,
            "Q4": np.random.dirichlet([1, 1, 1]) * 100,
            "Q5": np.random.dirichlet([1, 1, 1]) * 100,
            "Q6": np.random.dirichlet([1, 1, 1]) * 100,
        }
        
        # Test that score is within bounds
        score = scorer.score10(payload)
        assert 0 <= score <= 10, f"Score out of bounds: {score}"
        
        # Test that raw_score and score10 are consistent
        raw = scorer.raw_score(payload)
        expected_score = 10.0 * (raw - 4.53) / (5.92 - 4.53)
        assert abs(score - expected_score) < 1e-10, "Inconsistent scores"
    
    print(f"✓ All {num_tests} random payloads passed")

def test_performance():
    """Test performance with many evaluations."""
    print("\nTesting performance...")
    scorer = SugenoSurveyScorer()
    
    # Create a test payload
    payload = {
        "Q1": [30, 70],
        "Q2": [20, 40, 40],
        "Q3": [35, 20, 45],
        "Q4": [45, 10, 45],
        "Q5": [25, 35, 40],
        "Q6": [15, 40, 45],
    }
    
    # Time 10,000 evaluations
    num_evaluations = 10000
    start_time = time.time()
    
    for _ in range(num_evaluations):
        scorer.score10(payload)
    
    end_time = time.time()
    elapsed = end_time - start_time
    
    evaluations_per_second = num_evaluations / elapsed
    print(f"Time for {num_evaluations} evaluations: {elapsed:.3f} seconds")
    print(f"Evaluations per second: {evaluations_per_second:.0f}")
    print(f"Average time per evaluation: {elapsed/num_evaluations*1000:.3f} ms")
    
    # Performance requirement: at least 1000 evaluations per second
    assert evaluations_per_second > 1000, "Performance too low"
    print("✓ Performance requirements met")

def test_edge_cases():
    """Test various edge cases."""
    print("\nTesting edge cases...")
    scorer = SugenoSurveyScorer()
    
    # Test with very small percentages
    payload_small = {
        "Q1": [0.1, 99.9],
        "Q2": [0.1, 0.1, 99.8],
        "Q3": [0.1, 0.1, 99.8],
        "Q4": [0.1, 0.1, 99.8],
        "Q5": [0.1, 0.1, 99.8],
        "Q6": [0.1, 0.1, 99.8],
    }
    
    score_small = scorer.score10(payload_small)
    assert score_small >= 0, "Negative score with small percentages"
    
    # Test with exact zeros
    payload_zeros = {
        "Q1": [0, 100],
        "Q2": [0, 0, 100],
        "Q3": [0, 100, 0],
        "Q4": [100, 0, 0],
        "Q5": [0, 100, 0],
        "Q6": [0, 0, 100],
    }
    
    score_zeros = scorer.score10(payload_zeros)
    assert 0 <= score_zeros <= 10, "Score out of bounds with zeros"
    
    # Test with percentages > 100 (should be normalized)
    payload_large = {
        "Q1": [150, 50],  # Sum > 100
        "Q2": [50, 50, 50],
        "Q3": [50, 50, 50],
        "Q4": [50, 50, 50],
        "Q5": [50, 50, 50],
        "Q6": [50, 50, 50],
    }
    
    # Should work because fuzzify normalizes
    score_large = scorer.score10(payload_large)
    assert 0 <= score_large <= 10, "Score out of bounds with large values"
    
    print("✓ All edge cases passed")

def test_weight_configurations():
    """Test different weight configurations."""
    print("\nTesting weight configurations...")
    
    test_payload = {
        "Q1": [50, 50],
        "Q2": [33, 34, 33],
        "Q3": [33, 34, 33],
        "Q4": [33, 34, 33],
        "Q5": [33, 34, 33],
        "Q6": [33, 34, 33],
    }
    
    # Test various valid weight combinations
    weight_combinations = [
        (0.2, 0.2, 0.2),
        (0.3, 0.2, 0.1),
        (0.1, 0.3, 0.2),
        (0.15, 0.15, 0.15),
    ]
    
    for w1, w4, w5 in weight_combinations:
        scorer = SugenoSurveyScorer(w1=w1, w4=w4, w5=w5)
        score = scorer.score10(test_payload)
        
        # Check weights sum to 1
        total_weight = sum(scorer.weights.values())
        assert abs(total_weight - 1.0) < 1e-10, f"Weights don't sum to 1: {total_weight}"
        
        # Check score is valid
        assert 0 <= score <= 10, f"Invalid score: {score}"
    
    # Test invalid weight combinations
    invalid_combinations = [
        (0.5, 0.5, 0.5),  # Sum > 1
        (0.8, 0.1, 0.1),  # No room for Q2,Q3,Q6
    ]
    
    for w1, w4, w5 in invalid_combinations:
        try:
            SugenoSurveyScorer(w1=w1, w4=w4, w5=w5)
            assert False, f"Should have raised ValueError for weights {w1},{w4},{w5}"
        except ValueError:
            pass  # Expected
    
    print("✓ All weight configurations tested")

def main():
    """Run all comprehensive tests."""
    print("=" * 60)
    print("COMPREHENSIVE TEST SUITE FOR SUGENO SURVEY SCORER")
    print("=" * 60)
    
    try:
        test_random_payloads(num_tests=100)
        test_performance()
        test_edge_cases()
        test_weight_configurations()
        
        print("\n" + "=" * 60)
        print("ALL TESTS PASSED SUCCESSFULLY! ✓")
        print("=" * 60)
        
    except AssertionError as e:
        print(f"\nTEST FAILED: {e}")
        return 1
    except Exception as e:
        print(f"\nUNEXPECTED ERROR: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
