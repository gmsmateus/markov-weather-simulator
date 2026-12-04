
import random
from pathlib import Path

import matplotlib.pyplot as plt

from data_processing import load_weather_data, classify_weather_data
from markov_analysis import (
    STATES,
    count_transitions,
    calculate_transition_matrix
)


# Caminho da pasta de resultados
RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"


def choose_next_state(current_state, transition_matrix):
    probabilities = transition_matrix[current_state]

    next_states = list(probabilities.keys())
    weights = list(probabilities.values())

    return random.choices(
        next_states,
        weights=weights,
        k=1
    )[0]


def simulate_weather(initial_state, days, transition_matrix):
    if initial_state not in STATES:
        raise ValueError("Estado inicial invalido.")

    if days <= 0:
        raise ValueError("O numero de dias deve ser positivo.")

    simulation = []
    current_state = initial_state

    for day in range(1, days + 1):
        current_state = choose_next_state(
            current_state,
            transition_matrix
        )

        simulation.append({
            "day": day,
            "state": current_state
        })

    return simulation


def calculate_state_statistics(records):
    statistics = {}

    total_days = len(records)

    for state in STATES:
        occurrences = sum(
            1 for record in records
            if record["state"] == state
        )

        percentage = (occurrences / total_days) * 100

        statistics[state] = {
            "occurrences": occurrences,
            "percentage": percentage
        }

    return statistics


def display_simulation_statistics(statistics):
    print("\nESTATISTICAS DA SIMULACAO")
    print("=" * 55)

    print(f"{'Estado climatico':<22}{'Dias':<12}{'Percentual':<12}")
    print("-" * 55)

    for state, values in statistics.items():
        print(
            f"{state:<22}"
            f"{values['occurrences']:<12}"
            f"{values['percentage']:.2f}%"
        )

    most_frequent_state = max(
        statistics,
        key=lambda state: statistics[state]["occurrences"]
    )

    print("-" * 55)
    print(f"Estado mais frequente: {most_frequent_state}")


def display_distribution_comparison(historical, simulated):
    print("\nCOMPARACAO: HISTORICO X SIMULACAO")
    print("=" * 75)

    print(
        f"{'Estado climatico':<22}"
        f"{'Historico':<25}"
        f"{'Simulacao':<25}"
    )

    print("-" * 75)

    for state in STATES:
        historical_values = historical[state]
        simulated_values = simulated[state]

        print(
            f"{state:<22}"
            f"{historical_values['occurrences']:>4} dias "
            f"({historical_values['percentage']:>5.2f}%)"
            f"{simulated_values['occurrences']:>7} dias "
            f"({simulated_values['percentage']:>5.2f}%)"
        )

    print("=" * 75)


def display_simulation(simulation, initial_state):
    print("\nRESULTADO DA SIMULACAO")
    print("=" * 45)

    print(f"Estado inicial: {initial_state}")
    print(f"Total de dias simulados: {len(simulation)}")

    print("\nSequencia simulada:")
    print("-" * 45)

    for record in simulation:
        print(
            f"Dia {record['day']:02d}: "
            f"{record['state']}"
        )


def display_distribution_chart(historical, simulated):
    states = STATES

    historical_percentages = [
        historical[state]["percentage"]
        for state in states
    ]

    simulated_percentages = [
        simulated[state]["percentage"]
        for state in states
    ]

    positions = list(range(len(states)))
    bar_width = 0.35

    plt.figure(figsize=(10, 6))

    historical_bars = plt.bar(
        [position - bar_width / 2 for position in positions],
        historical_percentages,
        bar_width,
        label="Dados historicos"
    )

    simulated_bars = plt.bar(
        [position + bar_width / 2 for position in positions],
        simulated_percentages,
        bar_width,
        label="Simulacao"
    )

    plt.title("Distribuicao historica x simulacao")
    plt.xlabel("Estados climaticos")
    plt.ylabel("Percentual de dias (%)")

    plt.xticks(positions, states)
    plt.ylim(0, 110)

    plt.legend()
    plt.grid(axis="y", linestyle="--", alpha=0.4)

    plt.bar_label(
        historical_bars,
        fmt="%.1f%%",
        padding=3
    )

    plt.bar_label(
        simulated_bars,
        fmt="%.1f%%",
        padding=3
    )

    plt.tight_layout()

    # Cria a pasta de resultados, caso ainda nao exista
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # Salva o grafico como imagem PNG
    chart_path = RESULTS_DIR / "comparacao_historico_simulacao.png"

    plt.savefig(
        chart_path,
        dpi=300,
        bbox_inches="tight"
    )

    print(f"\nGrafico salvo em: {chart_path}")

    plt.show()


if __name__ == "__main__":
    weather_data = load_weather_data()
    classified_data = classify_weather_data(weather_data)

    transition_counts = count_transitions(classified_data)

    transition_matrix = calculate_transition_matrix(
        transition_counts
    )

    print("SIMULADOR DE CLIMA - CADEIA DE MARKOV")
    print("=" * 45)

    print("\nEscolha o estado climatico inicial:")

    for index, state in enumerate(STATES, start=1):
        print(f"{index} - {state}")

    try:
        state_option = int(input("\nOpcao: "))

        if state_option < 1 or state_option > len(STATES):
            raise ValueError

        initial_state = STATES[state_option - 1]

        days = int(input("Quantidade de dias para simular (7, 15 ou 30): "))

        if days not in [7, 15, 30]:
            raise ValueError

        simulation = simulate_weather(
            initial_state,
            days,
            transition_matrix
        )

        display_simulation(simulation, initial_state)

        historical_statistics = calculate_state_statistics(
            classified_data
        )

        simulation_statistics = calculate_state_statistics(
            simulation
        )

        display_simulation_statistics(simulation_statistics)

        display_distribution_comparison(
            historical_statistics,
            simulation_statistics
        )

        display_distribution_chart(
            historical_statistics,
            simulation_statistics
        )

    except ValueError:
        print("\nEntrada invalida. Verifique as opcoes informadas.")
