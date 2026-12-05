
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


def count_transitions(classified_data):
    transition_counts = {
        state: {
            next_state: 0
            for next_state in STATES
        }
        for state in STATES
    }

    # Conta as transicoes entre dias consecutivos
    for index in range(len(classified_data) - 1):
        current_state = classified_data[index]["state"]
        next_state = classified_data[index + 1]["state"]

        transition_counts[current_state][next_state] += 1

    return transition_counts


def calculate_transition_matrix(transition_counts):
    transition_matrix = {}

    for state in STATES:
        total_transitions = sum(
            transition_counts[state].values()
        )

        transition_matrix[state] = {}

        for next_state in STATES:
            if total_transitions > 0:
                probability = (
                    transition_counts[state][next_state]
                    / total_transitions
                )
            else:
                probability = 0.0

            transition_matrix[state][next_state] = probability

    return transition_matrix



def calculate_stationary_distribution(
    transition_matrix,
    tolerance=1e-10,
    max_iterations=100000
):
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

        # Verifica se os valores praticamente nao mudaram
        difference = max(
            abs(
                new_distribution[state] - distribution[state]
            )
            for state in STATES
        )

        distribution = new_distribution

        if difference < tolerance:
            return distribution

    raise RuntimeError(
        "O calculo da distribuicao estacionaria nao convergiu."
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


def display_transition_heatmap(transition_matrix):
    # Converte o dicionario em uma matriz numerica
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

    # Identificacao dos eixos
    plt.xticks(
        range(len(STATES)),
        STATES
    )

    plt.yticks(
        range(len(STATES)),
        STATES
    )

    plt.xlabel("Proximo estado")
    plt.ylabel("Estado atual")
    plt.title("Matriz de probabilidades de transicao")

    # Adiciona os percentuais dentro das celulas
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

    # Barra lateral indicando a intensidade das probabilidades
    colorbar = plt.colorbar(heatmap)
    colorbar.set_label("Probabilidade (%)")

    plt.tight_layout()

    # Cria a pasta de resultados, caso ainda nao exista
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # Salva o heatmap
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

    transition_counts = count_transitions(classified_data)

    transition_matrix = calculate_transition_matrix(
        transition_counts
    )

    print("ANALISE DE MARKOV - JUIZ DE FORA")
    print("=" * 65)

    print(f"Total de dias analisados: {len(classified_data)}")
    print(f"Total de transicoes: {len(classified_data) - 1}")

    display_transition_counts(transition_counts)

    display_transition_matrix(transition_matrix)

    validate_transition_matrix(transition_matrix)

    stationary_distribution = calculate_stationary_distribution(
        transition_matrix
    )

    display_stationary_distribution(stationary_distribution)

    display_transition_heatmap(transition_matrix)
