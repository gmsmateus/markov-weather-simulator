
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
            {"date": "2026-01-01", "state": "Sem chuva"},
            {"date": "2026-01-02", "state": "Sem chuva"},
            {"date": "2026-01-03", "state": "Chuva moderada"},
            {"date": "2026-01-04", "state": "Sem chuva"},
            {"date": "2026-01-05", "state": "Chuva intensa"},
            {"date": "2026-01-06", "state": "Sem chuva"}
        ]

        self.valid_matrix = {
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

        self.assertEqual(
            counts["Chuva intensa"]["Sem chuva"],
            1
        )

    def test_count_transitions_ignores_date_gaps(self):
        data_with_gap = [
            {"date": "2026-01-01", "state": "Sem chuva"},
            {"date": "2026-01-02", "state": "Chuva moderada"},
            {"date": "2026-01-05", "state": "Chuva intensa"}
        ]

        counts = count_transitions(data_with_gap)

        self.assertEqual(
            counts["Sem chuva"]["Chuva moderada"],
            1
        )

        self.assertEqual(
            counts["Chuva moderada"]["Chuva intensa"],
            0
        )

    def test_count_transitions_accepts_brazilian_date_format(self):
        data = [
            {"date": "01/01/2026", "state": "Sem chuva"},
            {"date": "02/01/2026", "state": "Chuva moderada"}
        ]

        counts = count_transitions(data)

        self.assertEqual(
            counts["Sem chuva"]["Chuva moderada"],
            1
        )

    def test_count_transitions_rejects_invalid_date(self):
        data = [
            {"date": "data invalida", "state": "Sem chuva"},
            {"date": "02/01/2026", "state": "Chuva moderada"}
        ]

        with self.assertRaises(ValueError):
            count_transitions(data)

    def test_count_transitions_rejects_invalid_state(self):
        data = [
            {"date": "2026-01-01", "state": "Ensolarado"},
            {"date": "2026-01-02", "state": "Chuva moderada"}
        ]

        with self.assertRaises(ValueError):
            count_transitions(data)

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
            self.assertAlmostEqual(total, 1.0)

    def test_transition_matrix_rejects_state_without_transitions(self):
        counts = {
            state: {
                next_state: 0
                for next_state in STATES
            }
            for state in STATES
        }

        counts["Sem chuva"]["Sem chuva"] = 2

        with self.assertRaises(ValueError):
            calculate_transition_matrix(counts)

    def test_transition_matrix_rejects_negative_count(self):
        counts = {
            state: {
                next_state: 1
                for next_state in STATES
            }
            for state in STATES
        }

        counts["Sem chuva"]["Sem chuva"] = -1

        with self.assertRaises(ValueError):
            calculate_transition_matrix(counts)

    def test_transition_matrix_rejects_incomplete_counts(self):
        with self.assertRaises(ValueError):
            calculate_transition_matrix({})

    def test_stationary_distribution(self):
        distribution = calculate_stationary_distribution(
            self.valid_matrix
        )

        self.assertAlmostEqual(
            sum(distribution.values()),
            1.0
        )

        for state in STATES:
            self.assertGreaterEqual(distribution[state], 0)

    def test_stationary_distribution_rejects_invalid_row_sum(self):
        invalid_matrix = {
            state: row.copy()
            for state, row in self.valid_matrix.items()
        }

        invalid_matrix["Sem chuva"]["Sem chuva"] = 0.9

        with self.assertRaises(ValueError):
            calculate_stationary_distribution(invalid_matrix)

    def test_stationary_distribution_rejects_negative_probability(self):
        invalid_matrix = {
            state: row.copy()
            for state, row in self.valid_matrix.items()
        }

        invalid_matrix["Sem chuva"]["Sem chuva"] = -0.1

        with self.assertRaises(ValueError):
            calculate_stationary_distribution(invalid_matrix)

    def test_stationary_distribution_rejects_incomplete_matrix(self):
        with self.assertRaises(ValueError):
            calculate_stationary_distribution({})

    def test_stationary_distribution_rejects_zero_tolerance(self):
        with self.assertRaises(ValueError):
            calculate_stationary_distribution(
                self.valid_matrix,
                tolerance=0
            )

    def test_stationary_distribution_rejects_zero_iterations(self):
        with self.assertRaises(ValueError):
            calculate_stationary_distribution(
                self.valid_matrix,
                max_iterations=0
            )


if __name__ == "__main__":
    unittest.main()
