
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


if __name__ == "__main__":
    data = load_weather_data()

    print("DADOS METEOROLOGICOS DE JUIZ DE FORA")
    print("-" * 45)

    print(f"Total de registros: {len(data)}")

    print("\nPrimeiros 5 registros:")

    for record in data[:5]:
        print(
            f"Data: {record['date']} | "
            f"Precipitacao: {record['precipitation']} mm"
        )
