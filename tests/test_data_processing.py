
import sys
import unittest
from pathlib import Path

# Adiciona a pasta src ao caminho de importacao
PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))

from src.data_processing import (
    classify_precipitation,
    classify_weather_data
)


class TestWeatherClassification(unittest.TestCase):

    def test_no_rain(self):
        self.assertEqual(
            classify_precipitation(0),
            "Sem chuva"
        )

    def test_moderate_rain(self):
        self.assertEqual(
            classify_precipitation(5),
            "Chuva moderada"
        )

    def test_moderate_rain_upper_limit(self):
        self.assertEqual(
            classify_precipitation(10),
            "Chuva moderada"
        )

    def test_intense_rain(self):
        self.assertEqual(
            classify_precipitation(15),
            "Chuva intensa"
        )

    def test_classify_weather_data(self):
        weather_data = [
            {
                "date": "2026-01-01",
                "precipitation": 0
            },
            {
                "date": "2026-01-02",
                "precipitation": 5
            },
            {
                "date": "2026-01-03",
                "precipitation": 15
            }
        ]

        result = classify_weather_data(weather_data)

        self.assertEqual(len(result), 3)

        self.assertEqual(
            result[0]["state"],
            "Sem chuva"
        )

        self.assertEqual(
            result[1]["state"],
            "Chuva moderada"
        )

        self.assertEqual(
            result[2]["state"],
            "Chuva intensa"
        )


if __name__ == "__main__":
    unittest.main()
