
import csv
from pathlib import Path


# Caminho do arquivo CSV
DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "dados_A518_D_2025-12-01_2026-12-01.csv"
)


def load_weather_data():
    weather_data = []

    with open(DATA_FILE, "r", encoding="utf-8-sig") as file:
        reader = csv.reader(file, delimiter=";")

        # Ignora as 10 linhas de metadados
        for _ in range(10):
            next(reader)

        # Ignora o cabeçalho
        next(reader)

        # Lê os registros meteorológicos
        for row in reader:
            if len(row) < 2 or not row[0].strip():
                continue

            date = row[0].strip()
            precipitation = row[1].strip()

            if precipitation:
                weather_data.append({
                    "date": date,
                    "precipitation": float(precipitation)
                })

    return weather_data



def classify_precipitation(precipitation):
    if precipitation == 0:
        return "Sem chuva"

    elif precipitation <= 10:
        return "Chuva moderada"

    else:
        return "Chuva intensa"


def classify_weather_data(weather_data):
    classified_data = []

    for record in weather_data:
        state = classify_precipitation(record["precipitation"])

        classified_data.append({
            "date": record["date"],
            "precipitation": record["precipitation"],
            "state": state
        })

    return classified_data


def display_weather_distribution(classified_data):
    states = [
        "Sem chuva",
        "Chuva moderada",
        "Chuva intensa"
    ]

    total_days = len(classified_data)

    print("\nDISTRIBUICAO DOS ESTADOS CLIMATICOS")
    print("-" * 45)

    for state in states:
        occurrences = sum(
            1 for record in classified_data
            if record["state"] == state
        )

        percentage = (occurrences / total_days) * 100

        print(
            f"{state}: {occurrences} dia(s) "
            f"({percentage:.1f}%)"
        )



if __name__ == "__main__":
    data = load_weather_data()

    classified_data = classify_weather_data(data)

    print("DADOS METEOROLOGICOS DE JUIZ DE FORA")
    print("-" * 45)

    print(f"Total de registros: {len(data)}")

    print("\nPrimeiros 5 registros classificados:")

    for record in classified_data[:5]:
        print(
            f"Data: {record['date']} | "
            f"Precipitacao: {record['precipitation']} mm | "
            f"Estado: {record['state']}"
        )

    display_weather_distribution(classified_data)
