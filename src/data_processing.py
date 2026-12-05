
import csv
import math
from datetime import datetime
from pathlib import Path


# Caminho do arquivo CSV
DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "dados_A518_D_2025-12-01_2026-12-01.csv"
)

STATES = [
    "Sem chuva",
    "Chuva moderada",
    "Chuva intensa"
]


def validate_date(date_value):
    """
    Valida datas nos formatos DD/MM/AAAA e AAAA-MM-DD.
    """
    if not isinstance(date_value, str) or not date_value.strip():
        raise ValueError("A data deve ser um texto valido.")

    for date_format in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(
                date_value.strip(),
                date_format
            )
        except ValueError:
            continue

    raise ValueError(f"Formato de data invalido: {date_value}")


def load_weather_data():
    weather_data = []

    try:
        with open(DATA_FILE, "r", encoding="utf-8-sig", newline="") as file:
            reader = csv.reader(file, delimiter=";")

            # Ignora as 10 linhas de metadados
            for line_number in range(1, 11):
                if next(reader, None) is None:
                    raise ValueError(
                        "O arquivo CSV nao possui as 10 linhas "
                        "de metadados esperadas."
                    )

            # Ignora o cabecalho
            if next(reader, None) is None:
                raise ValueError("O arquivo CSV nao possui cabecalho.")

            # Le os registros meteorologicos
            for line_number, row in enumerate(reader, start=12):
                if not row or not any(value.strip() for value in row):
                    continue

                if len(row) < 2:
                    raise ValueError(
                        f"Registro incompleto na linha {line_number} do CSV."
                    )

                date = row[0].strip()
                precipitation = row[1].strip()

                if not date:
                    continue

                try:
                    validate_date(date)
                except ValueError as error:
                    raise ValueError(
                        f"Data invalida na linha {line_number}: {date}"
                    ) from error

                # Registros sem precipitacao nao sao classificados
                if not precipitation:
                    continue

                try:
                    precipitation = float(precipitation)
                except ValueError as error:
                    raise ValueError(
                        f"Precipitacao invalida na linha {line_number}: "
                        f"{precipitation}"
                    ) from error

                if not math.isfinite(precipitation):
                    raise ValueError(
                        f"Precipitacao nao finita na linha {line_number}."
                    )

                if precipitation < 0:
                    raise ValueError(
                        f"Precipitacao negativa na linha {line_number}."
                    )

                weather_data.append({
                    "date": date,
                    "precipitation": precipitation
                })

    except FileNotFoundError as error:
        raise FileNotFoundError(
            f"Arquivo de dados nao encontrado: {DATA_FILE}"
        ) from error

    return weather_data


def classify_precipitation(precipitation):
    if isinstance(precipitation, bool):
        raise ValueError("A precipitacao deve ser um numero valido.")

    try:
        precipitation = float(precipitation)
    except (TypeError, ValueError) as error:
        raise ValueError(
            "A precipitacao deve ser um numero valido."
        ) from error

    if not math.isfinite(precipitation):
        raise ValueError("A precipitacao deve ser um numero finito.")

    if precipitation < 0:
        raise ValueError("A precipitacao nao pode ser negativa.")

    if precipitation == 0:
        return "Sem chuva"

    elif precipitation <= 10:
        return "Chuva moderada"

    else:
        return "Chuva intensa"


def classify_weather_data(weather_data):
    classified_data = []

    for index, record in enumerate(weather_data):
        if not isinstance(record, dict):
            raise ValueError(
                f"Registro invalido na posicao {index}."
            )

        if "date" not in record or "precipitation" not in record:
            raise ValueError(
                f"Registro incompleto na posicao {index}."
            )

        date = record["date"]

        validate_date(date)

        state = classify_precipitation(record["precipitation"])

        classified_data.append({
            "date": date,
            "precipitation": float(record["precipitation"]),
            "state": state
        })

    return classified_data


def display_weather_distribution(classified_data):
    total_days = len(classified_data)

    print("\nDISTRIBUICAO DOS ESTADOS CLIMATICOS")
    print("-" * 45)

    if total_days == 0:
        print("Nenhum registro disponivel para analise.")
        return

    for state in STATES:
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
