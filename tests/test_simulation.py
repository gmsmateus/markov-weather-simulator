
import sys
import unittest
from pathlib import Path

# Adiciona as pastas do projeto ao caminho de importacao
PROJECT_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(PROJECT_DIR))
sys.path.insert(0, str(PROJECT_DIR / "src"))

from src.simulation import (
    STATES,
    simulate_weather,
    run_multiple_simulations,
    calculate_state_statistics,
    calculate_average_statistics
)


class TestWeatherSimulation(unittest.TestCase):

    def setUp(self):
        # Matriz deterministica para facilitar os testes
        self.transition_matrix = {
            "Sem chuva": {
                "Sem chuva": 0.0,
                "Chuva moderada": 1.0,
                "Chuva intensa": 0.0
            },
            "Chuva moderada": {
                "Sem chuva": 0.0,
                "Chuva moderada": 0.0,
                "Chuva intensa": 1.0
            },
            "Chuva intensa": {
                "Sem chuva": 1.0,
                "Chuva moderada": 0.0,
                "Chuva intensa": 0.0
            }
        }

    def test_simulation_returns_requested_number_of_days(self):
        simulation = simulate_weather(
            "Sem chuva",
            7,
            self.transition_matrix
        )
        self.assertEqual(len(simulation), 7)

    def test_simulation_generates_valid_states(self):
        simulation = simulate_weather(
            "Sem chuva",
            10,
            self.transition_matrix
        )
        for record in simulation:
            self.assertIn(record["state"], STATES)

    def test_simulation_follows_transition_matrix(self):
        simulation = simulate_weather(
            "Sem chuva",
            4,
            self.transition_matrix
        )
        expected_states = [
            "Chuva moderada",
            "Chuva intensa",
            "Sem chuva",
            "Chuva moderada"
        ]
        generated_states = [
            record["state"]
            for record in simulation
        ]
        self.assertEqual(generated_states, expected_states)

    def test_simulation_rejects_invalid_initial_state(self):
        with self.assertRaises(ValueError):
            simulate_weather(
                "Estado invalido",
                7,
                self.transition_matrix
            )

    def test_simulation_rejects_non_positive_days(self):
        with self.assertRaises(ValueError):
            simulate_weather(
                "Sem chuva",
                0,
                self.transition_matrix
            )

    def test_multiple_simulations(self):
        simulations = run_multiple_simulations(
            "Sem chuva",
            7,
            5,
            self.transition_matrix
        )
        self.assertEqual(len(simulations), 5)
        for simulation in simulations:
            self.assertEqual(len(simulation), 7)

    def test_multiple_simulations_rejects_zero_simulations(self):
        with self.assertRaises(ValueError):
            run_multiple_simulations(
                "Sem chuva",
                7,
                0,
                self.transition_matrix
            )

    def test_multiple_simulations_rejects_negative_simulations(self):
        with self.assertRaises(ValueError):
            run_multiple_simulations(
                "Sem chuva",
                7,
                -3,
                self.transition_matrix
            )

    def test_calculate_state_statistics(self):
        records = [
            {"state": "Sem chuva"},
            {"state": "Chuva moderada"},
            {"state": "Chuva moderada"},
            {"state": "Chuva intensa"}
        ]
        statistics = calculate_state_statistics(records)

        self.assertEqual(statistics["Sem chuva"]["occurrences"], 1)
        self.assertEqual(statistics["Chuva moderada"]["occurrences"], 2)
        self.assertEqual(statistics["Chuva intensa"]["occurrences"], 1)

        self.assertAlmostEqual(statistics["Sem chuva"]["percentage"], 25.0)
        self.assertAlmostEqual(statistics["Chuva moderada"]["percentage"], 50.0)
        self.assertAlmostEqual(statistics["Chuva intensa"]["percentage"], 25.0)

    def test_calculate_average_statistics(self):
        simulations = [
            [
                {"state": "Sem chuva"},
                {"state": "Chuva moderada"}
            ],
            [
                {"state": "Chuva moderada"},
                {"state": "Chuva intensa"}
            ]
        ]
        statistics = calculate_average_statistics(simulations)

        self.assertAlmostEqual(statistics["Sem chuva"]["occurrences"], 0.5)
        self.assertAlmostEqual(statistics["Chuva moderada"]["occurrences"], 1.0)
        self.assertAlmostEqual(statistics["Chuva intensa"]["occurrences"], 0.5)

        self.assertAlmostEqual(statistics["Sem chuva"]["percentage"], 25.0)
        self.assertAlmostEqual(statistics["Chuva moderada"]["percentage"], 50.0)
        self.assertAlmostEqual(statistics["Chuva intensa"]["percentage"], 25.0)

    def test_calculate_state_statistics_rejects_empty_records(self):
        with self.assertRaises(ValueError):
            calculate_state_statistics([])

    def test_calculate_average_statistics_rejects_empty_simulations(self):
        with self.assertRaises(ValueError):
            calculate_average_statistics([])

    def test_calculate_average_statistics_rejects_empty_days(self):
        with self.assertRaises(ValueError):
            calculate_average_statistics([[], []])


if __name__ == "__main__":
    unittest.main()
