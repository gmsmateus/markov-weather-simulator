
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


def run_multiple_simulations(
    initial_state,
    days,
    number_of_simulations,
    transition_matrix
):
    if number_of_simulations <= 0:
        raise ValueError("O numero de simulacoes deve ser positivo.")

    simulations = []

    for _ in range(number_of_simulations):
        simulation = simulate_weather(
            initial_state,
            days,
            transition_matrix
        )

        simulations.append(simulation)

    return simulations


def calculate_state_statistics(records):
    if not records:
        raise ValueError("Nao existem registros para calcular as estatisticas.")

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


def calculate_average_statistics(simulations):
    if not simulations:
        raise ValueError("Nao existem simulacoes para calcular as medias.")

    statistics = {}

    number_of_simulations = len(simulations)

    total_days = sum(
        len(simulation)
        for simulation in simulations
    )

    if total_days == 0:
        raise ValueError("As simulacoes nao possuem dias registrados.")

    for state in STATES:
        total_occurrences = sum(
            sum(
                1 for record in simulation
                if record["state"] == state
            )
            for simulation in simulations
        )

        average_occurrences = (
            total_occurrences / number_of_simulations
        )

        average_percentage = (
            total_occurrences / total_days
        ) * 100

        statistics[state] = {
            "occurrences": average_occurrences,
            "percentage": average_percentage
        }

    return statistics


def display_average_statistics(statistics):
    print("\nRESULTADOS MEDIOS DAS SIMULACOES")
    print("=" * 60)

    print(
        f"{'Estado climatico':<22}"
        f"{'Media de dias':<18}"
        f"{'Percentual medio':<18}"
    )

    print("-" * 60)

    for state, values in statistics.items():
        print(
            f"{state:<22}"
            f"{values['occurrences']:<18.2f}"
            f"{values['percentage']:.2f}%"
        )

    most_frequent_state = max(
        statistics,
        key=lambda state: statistics[state]["percentage"]
    )

    print("-" * 60)
    print(f"Estado mais frequente, em media: {most_frequent_state}")


def display_distribution_comparison(historical, simulated):
    print("\nCOMPARACAO: HISTORICO X MEDIA DAS SIMULACOES")
    print("=" * 85)

    print(
        f"{'Estado climatico':<22}"
        f"{'Historico':<27}"
        f"{'Media das simulacoes':<27}"
    )

    print("-" * 85)

    for state in STATES:
        historical_values = historical[state]
        simulated_values = simulated[state]

        print(
            f"{state:<22}"
            f"{historical_values['occurrences']:>4} dias "
            f"({historical_values['percentage']:>5.2f}%)"
            f"{simulated_values['occurrences']:>9.2f} dias "
            f"({simulated_values['percentage']:>5.2f}%)"
        )

    print("=" * 85)


def display_simulation(simulation, initial_state):
    print("\nRESULTADO DA PRIMEIRA SIMULACAO")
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
        label="Media das simulacoes"
    )

    plt.title("Distribuicao historica x media das simulacoes")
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

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    chart_path = RESULTS_DIR / "comparacao_historico_simulacao.png"

    plt.savefig(
        chart_path,
        dpi=300,
        bbox_inches="tight"
    )

    print(f"\nGrafico salvo em: {chart_path}")

    plt.show()


def compare_initial_states(
    initial_state,
    simulations,
    days,
    number_of_simulations,
    transition_matrix
):
    # Reaproveita as simulacoes ja executadas
    results_by_initial_state = {
        initial_state: simulations
    }

    # Executa simulacoes para os outros estados iniciais
    for state in STATES:
        if state != initial_state:
            results_by_initial_state[state] = run_multiple_simulations(
                state,
                days,
                number_of_simulations,
                transition_matrix
            )

    # Calcula a media de cada experimento
    average_results = {}

    for state in STATES:
        average_results[state] = calculate_average_statistics(
            results_by_initial_state[state]
        )

    return average_results


def display_initial_state_comparison(average_results):
    print("\nCOMPARACAO DOS TRES ESTADOS INICIAIS")
    print("=" * 100)

    print(f"{'Estado inicial':<22}", end="")

    for state in STATES:
        print(f"{state:<25}", end="")

    print()
    print("-" * 100)

    for initial_state in STATES:
        print(f"{initial_state:<22}", end="")

        for resulting_state in STATES:
            percentage = average_results[initial_state][
                resulting_state
            ]["percentage"]

            print(f"{percentage:>8.2f}%{'':<17}", end="")

        print()

    print("=" * 100)


def display_initial_state_chart(average_results):
    positions = list(range(len(STATES)))
    bar_width = 0.25

    plt.figure(figsize=(11, 7))

    for index, initial_state in enumerate(STATES):
        percentages = [
            average_results[initial_state][state]["percentage"]
            for state in STATES
        ]

        offsets = [
            position + (index - 1) * bar_width
            for position in positions
        ]

        bars = plt.bar(
            offsets,
            percentages,
            bar_width,
            label=f"Inicio: {initial_state}"
        )

        plt.bar_label(
            bars,
            fmt="%.1f%%",
            padding=3,
            fontsize=8
        )

    plt.title("Influencia do estado inicial nas simulacoes")
    plt.xlabel("Estado climatico resultante")
    plt.ylabel("Percentual medio de dias")

    plt.xticks(positions, STATES)
    plt.ylim(0, 110)

    plt.legend()
    plt.grid(axis="y", linestyle="--", alpha=0.4)

    plt.tight_layout()

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    chart_path = RESULTS_DIR / "comparacao_estados_iniciais.png"

    plt.savefig(
        chart_path,
        dpi=300,
        bbox_inches="tight"
    )

    print(f"\nGrafico dos estados iniciais salvo em: {chart_path}")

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

        days = int(input(
            "Quantidade de dias por simulacao (7, 15 ou 30): "
        ))

        if days not in [7, 15, 30]:
            raise ValueError

        number_of_simulations = int(input(
            "Quantidade de simulacoes (1 a 1000): "
        ))

        if number_of_simulations < 1 or number_of_simulations > 1000:
            raise ValueError

        print("\nExecutando simulacoes...")

        simulations = run_multiple_simulations(
            initial_state,
            days,
            number_of_simulations,
            transition_matrix
        )

        print(
            f"{number_of_simulations} simulacao(oes) concluida(s)!"
        )

        display_simulation(
            simulations[0],
            initial_state
        )

        historical_statistics = calculate_state_statistics(
            classified_data
        )

        average_statistics = calculate_average_statistics(
            simulations
        )

        print(
            f"\nTotal de dias gerados: "
            f"{days * number_of_simulations}"
        )

        display_average_statistics(average_statistics)

        display_distribution_comparison(
            historical_statistics,
            average_statistics
        )

        display_distribution_chart(
            historical_statistics,
            average_statistics
        )

        # Compara os resultados partindo dos tres estados iniciais
        print("\nExecutando experimento com os tres estados iniciais...")

        initial_state_results = compare_initial_states(
            initial_state,
            simulations,
            days,
            number_of_simulations,
            transition_matrix
        )

        print("Experimento comparativo concluido!")

        display_initial_state_comparison(
            initial_state_results
        )

        display_initial_state_chart(
            initial_state_results
        )

    except ValueError:
        print("\nEntrada invalida. Verifique as opcoes informadas.")
