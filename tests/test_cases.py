#!/usr/bin/env python3
"""
Unit tests for SugenoSurveyScorer
"""

import unittest
import numpy as np
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import SugenoSurveyScorer

class TestSugenoSurveyScorer(unittest.TestCase):
    """Test cases for SugenoSurveyScorer."""
    
    def setUp(self):
        """Initialize scorer before each test."""
        self.scorer = SugenoSurveyScorer()
    
    def test_initialization(self):
        """Test correct initialization."""
        self.assertIsNotNone(self.scorer)
        self.assertEqual(len(self.scorer.weights), 6)
        self.assertEqual(sum(self.scorer.weights.values()), 1.0)
    
    def test_worst_case(self):
        """Test all worst responses."""
        worst_payload = {
            "Q1": [0, 100],
            "Q2": [0, 0, 100],
            "Q3": [0, 0, 100],
            "Q4": [0, 0, 100],
            "Q5": [0, 0, 100],
            "Q6": [0, 0, 100],
        }
        
        result = self.scorer.evaluate(worst_payload)
        self.assertAlmostEqual(result['raw'], 4.53, places=5)
        self.assertAlmostEqual(result['score'], 0.0, places=5)
    
    def test_best_case(self):
        """Test all best responses."""
        best_payload = {
            "Q1": [100, 0],
            "Q2": [100, 0, 0],
            "Q3": [100, 0, 0],
            "Q4": [100, 0, 0],
            "Q5": [100, 0, 0],
            "Q6": [100, 0, 0],
        }
        
        result = self.scorer.evaluate(best_payload)
        self.assertAlmostEqual(result['raw'], 5.92, places=5)
        self.assertAlmostEqual(result['score'], 10.0, places=5)
    
    def test_normalize_function(self):
        """Test normalization function."""
        self.assertAlmostEqual(self.scorer.normalize_0_10(4.53), 0.0, places=5)
        self.assertAlmostEqual(self.scorer.normalize_0_10(5.92), 10.0, places=5)
        self.assertAlmostEqual(self.scorer.normalize_0_10(5.225), 5.0, places=5)
        
        # Test clipping
        self.assertAlmostEqual(self.scorer.normalize_0_10(4.0), 0.0, places=5)  # Below WORST
        self.assertAlmostEqual(self.scorer.normalize_0_10(6.5), 10.0, places=5)  # Above BEST
    
    def test_weights_validation(self):
        """Test weight validation."""
        with self.assertRaises(ValueError):
            SugenoSurveyScorer(w1=0.5, w4=0.5, w5=0.5)  # Sum > 1
        
        with self.assertRaises(ValueError):
            SugenoSurveyScorer(w1=1.0, w4=0.0, w5=0.0)  # No room for Q2,Q3,Q6
    
    def test_monotonicity(self):
        """Test monotonicity property."""
        # Create a base payload
        base_payload = {
            "Q1": [50, 50],
            "Q2": [33, 34, 33],
            "Q3": [33, 34, 33],
            "Q4": [33, 34, 33],
            "Q5": [33, 34, 33],
            "Q6": [33, 34, 33],
        }
        
        base_score = self.scorer.score10(base_payload)
        
        # Improve Q1 (more YES)
        improved_payload = base_payload.copy()
        improved_payload["Q1"] = [70, 30]
        improved_score = self.scorer.score10(improved_payload)
        
        # Score should not decrease
        self.assertGreaterEqual(improved_score, base_score)
        
        # Improve Q2 (more EASY)
        improved_payload2 = base_payload.copy()
        improved_payload2["Q2"] = [70, 20, 10]
        improved_score2 = self.scorer.score10(improved_payload2)
        
        self.assertGreaterEqual(improved_score2, base_score)
    
    def test_payload_validation(self):
        """Test payload validation."""
        # Missing key
        invalid_payload = {
            "Q2": [100, 0, 0],
            "Q3": [100, 0, 0],
            "Q4": [100, 0, 0],
            "Q5": [100, 0, 0],
            "Q6": [100, 0, 0],
        }
        
        with self.assertRaises(ValueError):
            self.scorer.evaluate(invalid_payload)
        
        # Wrong number of values
        invalid_payload2 = {
            "Q1": [100],  # Missing one value
            "Q2": [100, 0, 0],
            "Q3": [100, 0, 0],
            "Q4": [100, 0, 0],
            "Q5": [100, 0, 0],
            "Q6": [100, 0, 0],
        }
        
        with self.assertRaises(ValueError):
            self.scorer.evaluate(invalid_payload2)
    
    def test_fuzzify_normalization(self):
        """Test fuzzification normalization."""
        payload = {
            "Q1": [30, 70],
            "Q2": [20, 40, 40],
            "Q3": [35, 20, 45],
            "Q4": [45, 10, 45],
            "Q5": [25, 35, 40],
            "Q6": [15, 40, 45],
        }
        
        mu = self.scorer._fuzzify(payload)
        
        # Check that membership degrees sum to 1 for each question
        for q in self.scorer.LABELS.keys():
            labels = self.scorer.LABELS[q]
            total = sum(mu[(q, lab)] for lab in labels)
            self.assertAlmostEqual(total, 1.0, places=5)
    
    def test_sugeno_single_calculation(self):
        """Test Sugeno single antecedent calculation."""
        # Manual test for Q1
        mu = {("Q1", "YES"): 0.3, ("Q1", "NO"): 0.7}
        rules = self.scorer.rules["Q1"]
        
        result = self.scorer._sugeno_single(mu, rules)
        expected = (0.3 * 5.92 + 0.7 * 4.53) / (0.3 + 0.7)
        self.assertAlmostEqual(result, expected, places=5)
        
        # Test with zero denominator protection
        mu_zero = {("Q1", "YES"): 0.0, ("Q1", "NO"): 0.0}
        result_zero = self.scorer._sugeno_single(mu_zero, rules)
        self.assertEqual(result_zero, 0.0)
    
    def test_score_consistency(self):
        """Test that raw_score and score10 are consistent."""
        payload = {
            "Q1": [30, 70],
            "Q2": [20, 40, 40],
            "Q3": [35, 20, 45],
            "Q4": [45, 10, 45],
            "Q5": [25, 35, 40],
            "Q6": [15, 40, 45],
        }
        
        raw = self.scorer.raw_score(payload)
        score = self.scorer.score10(payload)
        
        # Manual normalization
        expected_score = 10.0 * (raw - 4.53) / (5.92 - 4.53)
        self.assertAlmostEqual(score, expected_score, places=5)
    
    def test_debug_output(self):
        """Test debug mode output."""
        payload = {
            "Q1": [100, 0],
            "Q2": [100, 0, 0],
            "Q3": [100, 0, 0],
            "Q4": [100, 0, 0],
            "Q5": [100, 0, 0],
            "Q6": [100, 0, 0],
        }
        
        result = self.scorer.evaluate(payload, debug=True)
        
        self.assertIn("raw", result)
        self.assertIn("score", result)
        self.assertIn("weights", result)
        self.assertIn("parts_raw", result)
        
        self.assertEqual(len(result["parts_raw"]), 6)
        for q in ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6"]:
            self.assertIn(q, result["parts_raw"])

if __name__ == '__main__':
    unittest.main(verbosity=2)
