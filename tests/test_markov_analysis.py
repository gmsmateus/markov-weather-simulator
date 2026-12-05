
import sys
import unittest
from pathlib import Path

# Adiciona as pastas do projeto ao caminho de importacao
PROJECT_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(PROJECT_DIR))
sys.path.insert(0, str(PROJECT_DIR / "src"))

from src.markov_analysis import (
    STATES,
    count_transitions,
    calculate_transition_matrix,
    calculate_stationary_distribution
)


class TestMarkovAnalysis(unittest.TestCase):

    def setUp(self):
        self.classified_data = [
            {"state": "Sem chuva"},
            {"state": "Sem chuva"},
            {"state": "Chuva moderada"},
            {"state": "Sem chuva"},
            {"state": "Chuva intensa"}
        ]

    def test_count_transitions(self):
        counts = count_transitions(self.classified_data)

        self.assertEqual(
            counts["Sem chuva"]["Sem chuva"],
            1
        )

        self.assertEqual(
            counts["Sem chuva"]["Chuva moderada"],
            1
        )

        self.assertEqual(
            counts["Chuva moderada"]["Sem chuva"],
            1
        )

        self.assertEqual(
            counts["Sem chuva"]["Chuva intensa"],
            1
        )

    def test_transition_matrix(self):
        counts = count_transitions(self.classified_data)

        matrix = calculate_transition_matrix(counts)

        self.assertAlmostEqual(
            matrix["Sem chuva"]["Sem chuva"],
            1 / 3
        )

        self.assertAlmostEqual(
            matrix["Sem chuva"]["Chuva moderada"],
            1 / 3
        )

    def test_transition_probabilities_sum_to_one(self):
        counts = count_transitions(self.classified_data)

        matrix = calculate_transition_matrix(counts)

        for state in STATES:
            total = sum(matrix[state].values())

            if sum(counts[state].values()) > 0:
                self.assertAlmostEqual(total, 1.0)

    def test_stationary_distribution(self):
        matrix = {
            "Sem chuva": {
                "Sem chuva": 0.5,
                "Chuva moderada": 0.3,
                "Chuva intensa": 0.2
            },
            "Chuva moderada": {
                "Sem chuva": 0.2,
                "Chuva moderada": 0.5,
                "Chuva intensa": 0.3
            },
            "Chuva intensa": {
                "Sem chuva": 0.1,
                "Chuva moderada": 0.4,
                "Chuva intensa": 0.5
            }
        }

        distribution = calculate_stationary_distribution(matrix)

        self.assertAlmostEqual(
            sum(distribution.values()),
            1.0
        )

        for state in STATES:
            self.assertGreaterEqual(distribution[state], 0)


if __name__ == "__main__":
    unittest.main()
