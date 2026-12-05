
from datetime import datetime, timedelta
import math
from pathlib import Path

import matplotlib.pyplot as plt

from data_processing import (
    load_weather_data,
    classify_weather_data
)


# Estados climaticos utilizados no projeto
STATES = [
    "Sem chuva",
    "Chuva moderada",
    "Chuva intensa"
]


# Caminho da pasta de resultados
RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"


def parse_record_date(date_value):
    """
    Converte uma data do registro para datetime.date.

    Aceita os formatos DD/MM/AAAA e AAAA-MM-DD.
    """
    if not isinstance(date_value, str) or not date_value.strip():
        raise ValueError("Todo registro precisa possuir uma data valida.")

    for date_format in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(
                date_value.strip(),
                date_format
            ).date()
        except ValueError:
            continue

    raise ValueError(f"Formato de data invalido: {date_value}")


def count_transitions(classified_data):
    transition_counts = {
        state: {
            next_state: 0
            for next_state in STATES
        }
        for state in STATES
    }

    # Conta apenas transicoes entre dias consecutivos
    for index in range(len(classified_data) - 1):
        current_record = classified_data[index]
        next_record = classified_data[index + 1]

        if not isinstance(current_record, dict) or not isinstance(next_record, dict):
            raise ValueError("Os registros climaticos devem ser dicionarios.")

        current_state = current_record.get("state")
        next_state = next_record.get("state")

        if current_state not in STATES or next_state not in STATES:
            raise ValueError("Registro contem estado climatico desconhecido.")

        current_date = parse_record_date(current_record.get("date"))
        next_date = parse_record_date(next_record.get("date"))

        if next_date - current_date == timedelta(days=1):
            transition_counts[current_state][next_state] += 1

    # Valida tambem o estado do ultimo registro
    if classified_data:
        last_record = classified_data[-1]

        if not isinstance(last_record, dict):
            raise ValueError("Os registros climaticos devem ser dicionarios.")

        if last_record.get("state") not in STATES:
            raise ValueError("Registro contem estado climatico desconhecido.")

        parse_record_date(last_record.get("date"))

    return transition_counts


def calculate_transition_matrix(transition_counts):
    if not isinstance(transition_counts, dict):
        raise ValueError("A contagem de transicoes deve ser um dicionario.")

    if set(transition_counts) != set(STATES):
        raise ValueError("A contagem deve conter exatamente os tres estados.")

    transition_matrix = {}

    for state in STATES:
        state_counts = transition_counts[state]

        if not isinstance(state_counts, dict):
            raise ValueError(f"Contagens invalidas para o estado {state}.")

        if set(state_counts) != set(STATES):
            raise ValueError(
                f"As transicoes de {state} devem conter exatamente "
                "os tres estados."
            )

        values = []

        for next_state in STATES:
            count = state_counts[next_state]

            if isinstance(count, bool) or not isinstance(count, int):
                raise ValueError("As contagens devem ser numeros inteiros.")

            if count < 0:
                raise ValueError("As contagens nao podem ser negativas.")

            values.append(count)

        total_transitions = sum(values)

        if total_transitions == 0:
            raise ValueError(
                f"O estado '{state}' nao possui transicoes observadas. "
                "Nao e possivel construir uma linha valida da matriz."
            )

        transition_matrix[state] = {}

        for next_state in STATES:
            probability = (
                state_counts[next_state] / total_transitions
            )

            transition_matrix[state][next_state] = probability

    return transition_matrix


def _validate_transition_matrix(transition_matrix):
    if not isinstance(transition_matrix, dict):
        raise ValueError("A matriz de transicao deve ser um dicionario.")

    if set(transition_matrix) != set(STATES):
        raise ValueError("A matriz deve conter exatamente os tres estados.")

    for state in STATES:
        row = transition_matrix[state]

        if not isinstance(row, dict) or set(row) != set(STATES):
            raise ValueError(
                f"A linha de transicoes de '{state}' esta incompleta."
            )

        probabilities = []

        for next_state in STATES:
            probability = row[next_state]

            if isinstance(probability, bool):
                raise ValueError("As probabilidades devem ser numeros.")

            try:
                probability = float(probability)
            except (TypeError, ValueError) as error:
                raise ValueError(
                    "A matriz contem uma probabilidade invalida."
                ) from error

            if not math.isfinite(probability):
                raise ValueError(
                    "As probabilidades devem ser valores finitos."
                )

            if probability < 0 or probability > 1:
                raise ValueError(
                    "As probabilidades devem estar entre 0 e 1."
                )

            probabilities.append(probability)

        total_probability = sum(probabilities)

        if not math.isclose(
            total_probability,
            1.0,
            rel_tol=1e-9,
            abs_tol=1e-9
        ):
            raise ValueError(
                f"A soma das probabilidades do estado '{state}' "
                f"deve ser 1. Valor encontrado: {total_probability:.6f}."
            )


def calculate_stationary_distribution(
    transition_matrix,
    tolerance=1e-10,
    max_iterations=100000
):
    # Valida a matriz antes dos calculos
    _validate_transition_matrix(transition_matrix)

    if isinstance(tolerance, bool) or not isinstance(
        tolerance, (int, float)
    ):
        raise ValueError("A tolerancia deve ser um numero positivo.")

    if not math.isfinite(tolerance) or tolerance <= 0:
        raise ValueError("A tolerancia deve ser um numero positivo e finito.")

    if (
        isinstance(max_iterations, bool)
        or not isinstance(max_iterations, int)
        or max_iterations <= 0
    ):
        raise ValueError("O numero maximo de iteracoes deve ser positivo.")

    # Comeca com uma distribuicao uniforme
    distribution = {
        state: 1 / len(STATES)
        for state in STATES
    }

    # Repete o calculo ate atingir a convergencia
    for _ in range(max_iterations):
        new_distribution = {}

        for next_state in STATES:
            probability = sum(
                distribution[current_state]
                * transition_matrix[current_state][next_state]
                for current_state in STATES
            )

            new_distribution[next_state] = probability

        difference = max(
            abs(new_distribution[state] - distribution[state])
            for state in STATES
        )

        distribution = new_distribution

        if difference < tolerance:
            return distribution

    raise RuntimeError(
        "O calculo da distribuicao estacionaria nao convergiu. "
        "A cadeia pode ser periodica ou exigir outro metodo de calculo."
    )


def display_stationary_distribution(distribution):
    print("\nDISTRIBUICAO ESTACIONARIA")
    print("=" * 55)

    for state in STATES:
        percentage = distribution[state] * 100
        print(f"{state:<22}: {percentage:.2f}%")

    print("-" * 55)

    total = sum(distribution.values())
    print(f"{'Total':<22}: {total * 100:.2f}%")


def display_distribution_comparison_chart(
    historical_distribution,
    stationary_distribution,
    simulated_distribution
):
    historical_percentages = [
        historical_distribution[state]["percentage"]
        for state in STATES
    ]

    stationary_percentages = [
        stationary_distribution[state] * 100
        for state in STATES
    ]

    simulated_percentages = [
        simulated_distribution[state]["percentage"]
        for state in STATES
    ]

    positions = list(range(len(STATES)))
    bar_width = 0.25

    plt.figure(figsize=(11, 7))

    historical_bars = plt.bar(
        [position - bar_width for position in positions],
        historical_percentages,
        bar_width,
        label="Distribuicao historica"
    )

    stationary_bars = plt.bar(
        positions,
        stationary_percentages,
        bar_width,
        label="Distribuicao estacionaria"
    )

    simulated_bars = plt.bar(
        [position + bar_width for position in positions],
        simulated_percentages,
        bar_width,
        label="Media das simulacoes"
    )

    plt.title("Comparacao das distribuicoes climaticas")
    plt.xlabel("Estados climaticos")
    plt.ylabel("Percentual de dias (%)")

    plt.xticks(positions, STATES)
    plt.ylim(0, 110)

    plt.legend()
    plt.grid(axis="y", linestyle="--", alpha=0.4)

    for bars in [
        historical_bars,
        stationary_bars,
        simulated_bars
    ]:
        plt.bar_label(
            bars,
            fmt="%.1f%%",
            padding=3,
            fontsize=8
        )

    plt.tight_layout()

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    chart_path = RESULTS_DIR / "comparacao_distribuicoes.png"

    plt.savefig(
        chart_path,
        dpi=300,
        bbox_inches="tight"
    )

    print(f"\nGrafico comparativo salvo em: {chart_path}")

    plt.show()


def display_transition_counts(transition_counts):
    print("\nQUANTIDADE DE TRANSICOES")
    print("-" * 65)

    print(f"{'Estado atual':<20}", end="")

    for state in STATES:
        print(f"{state:<17}", end="")

    print()

    for state in STATES:
        print(f"{state:<20}", end="")

        for next_state in STATES:
            count = transition_counts[state][next_state]
            print(f"{count:<17}", end="")

        print()


def display_transition_matrix(transition_matrix):
    print("\nMATRIZ DE PROBABILIDADES DE TRANSICAO")
    print("-" * 65)

    print(f"{'Estado atual':<20}", end="")

    for state in STATES:
        print(f"{state:<17}", end="")

    print()

    for state in STATES:
        print(f"{state:<20}", end="")

        for next_state in STATES:
            probability = transition_matrix[state][next_state]
            percentage = probability * 100

            print(f"{percentage:<17.2f}", end="")

        print()


def validate_transition_matrix(transition_matrix):
    # A validacao agora interrompe a execucao se houver erros
    _validate_transition_matrix(transition_matrix)

    print("\nVALIDACAO DA MATRIZ")
    print("-" * 40)

    for state in STATES:
        total_probability = sum(
            transition_matrix[state].values()
        )

        print(
            f"{state}: "
            f"{total_probability * 100:.2f}%"
        )

    return True


def display_transition_heatmap(transition_matrix):
    _validate_transition_matrix(transition_matrix)

    matrix = [
        [
            transition_matrix[state][next_state] * 100
            for next_state in STATES
        ]
        for state in STATES
    ]

    plt.figure(figsize=(9, 7))

    heatmap = plt.imshow(
        matrix,
        cmap="YlOrRd",
        vmin=0,
        vmax=100
    )

    plt.xticks(range(len(STATES)), STATES)
    plt.yticks(range(len(STATES)), STATES)

    plt.xlabel("Proximo estado")
    plt.ylabel("Estado atual")
    plt.title("Matriz de probabilidades de transicao")

    for row in range(len(STATES)):
        for column in range(len(STATES)):
            value = matrix[row][column]

            plt.text(
                column,
                row,
                f"{value:.2f}%",
                ha="center",
                va="center",
                color="black",
                fontsize=12,
                fontweight="bold"
            )

    colorbar = plt.colorbar(heatmap)
    colorbar.set_label("Probabilidade (%)")

    plt.tight_layout()

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    chart_path = RESULTS_DIR / "matriz_transicao.png"

    plt.savefig(
        chart_path,
        dpi=300,
        bbox_inches="tight"
    )

    print(f"\nHeatmap salvo em: {chart_path}")

    plt.show()


if __name__ == "__main__":
    weather_data = load_weather_data()
    classified_data = classify_weather_data(weather_data)

    if len(classified_data) < 2:
        raise ValueError(
            "Sao necessarios pelo menos dois registros climaticos."
        )

    transition_counts = count_transitions(classified_data)

    transition_matrix = calculate_transition_matrix(
        transition_counts
    )

    print("ANALISE DE MARKOV - JUIZ DE FORA")
    print("=" * 65)

    total_transitions = sum(
        sum(transition_counts[state].values())
        for state in STATES
    )

    print(f"Total de registros classificados: {len(classified_data)}")
    print(f"Total de transicoes entre dias consecutivos: {total_transitions}")

    display_transition_counts(transition_counts)
    display_transition_matrix(transition_matrix)

    validate_transition_matrix(transition_matrix)

    stationary_distribution = calculate_stationary_distribution(
        transition_matrix
    )

    display_stationary_distribution(stationary_distribution)

    # Calcula a distribuicao historica
    historical_distribution = {}
    total_days = len(classified_data)

    for state in STATES:
        occurrences = sum(
            1 for record in classified_data
            if record["state"] == state
        )

        historical_distribution[state] = {
            "occurrences": occurrences,
            "percentage": (occurrences / total_days) * 100
        }

    # Importacao local para evitar importacao circular
    from simulation import (
        run_multiple_simulations,
        calculate_average_statistics
    )

    number_of_simulations = 1000
    days_per_simulation = 30

    simulated_results = run_multiple_simulations(
        "Sem chuva",
        days_per_simulation,
        number_of_simulations,
        transition_matrix
    )

    simulated_distribution = calculate_average_statistics(
        simulated_results
    )

    display_distribution_comparison_chart(
        historical_distribution,
        stationary_distribution,
        simulated_distribution
    )

    display_transition_heatmap(transition_matrix)
