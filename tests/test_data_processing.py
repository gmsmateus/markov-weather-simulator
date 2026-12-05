
import sys
import unittest
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))

from src.data_processing import (
    classify_precipitation,
    classify_weather_data,
    display_weather_distribution,
    validate_date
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

    def test_negative_precipitation(self):
        with self.assertRaises(ValueError):
            classify_precipitation(-1)

    def test_invalid_precipitation(self):
        with self.assertRaises(ValueError):
            classify_precipitation("abc")

    def test_non_finite_precipitation(self):
        for value in [float("nan"), float("inf"), float("-inf")]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    classify_precipitation(value)

    def test_boolean_precipitation(self):
        with self.assertRaises(ValueError):
            classify_precipitation(True)

    def test_classify_weather_data(self):
        weather_data = [
            {"date": "2026-01-01", "precipitation": 0},
            {"date": "2026-01-02", "precipitation": 5},
            {"date": "2026-01-03", "precipitation": 15}
        ]

        result = classify_weather_data(weather_data)

        self.assertEqual(len(result), 3)
        self.assertEqual(result[0]["state"], "Sem chuva")
        self.assertEqual(result[1]["state"], "Chuva moderada")
        self.assertEqual(result[2]["state"], "Chuva intensa")

    def test_incomplete_record(self):
        with self.assertRaises(ValueError):
            classify_weather_data([{"date": "2026-01-01"}])

    def test_invalid_record(self):
        with self.assertRaises(ValueError):
            classify_weather_data(["registro inválido"])

    def test_invalid_date(self):
        with self.assertRaises(ValueError):
            classify_weather_data([
                {"date": "", "precipitation": 5}
            ])

    def test_date_formats(self):
        self.assertIsNotNone(validate_date("01/01/2026"))
        self.assertIsNotNone(validate_date("2026-01-01"))

    def test_invalid_date_format(self):
        with self.assertRaises(ValueError):
            validate_date("2026/31/12")

    def test_empty_weather_distribution(self):
        display_weather_distribution([])


if __name__ == "__main__":
    unittest.main()
