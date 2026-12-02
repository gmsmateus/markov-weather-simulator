import random

#estados climaticos do simulador (uma lista para armazenar todos os estados possiveis)
STATES = [
    "Ensolarado",
    "Nublado",
    "Chuvoso"
]

#matriz de probabilidades de transicao 
TRANSITION_MATRIX = {
    "Ensolarado":{
        "Ensolarado": 0.60,
        "Nublado": 0.30,
        "Chuvoso": 0.10
    },
    "Nublado":{
        "Ensolarado": 0.30,
        "Nublado": 0.40,
        "Chuvoso": 0.30
    },
    "Chuvoso":{
        "Ensolarado": 0.20,
        "Nublado": 0.30,
        "Chuvoso": 0.50
    }
}

def display_transition_matrix():
    print("Matriz de Transicao")
    print("-" * 55)

    for current_state in STATES:
        print(f"\nEstado atual: {current_state}")

        for next_state, probability in TRANSITION_MATRIX[current_state].items():
            percentage = probability * 100
            print(f" {next_state}: {percentage:.0f}%")

def get_next_state(current_state):
    probabilities = TRANSITION_MATRIX[current_state]

    random_number = random.random()
    cumulative_probability = 0.0

    for next_state, probability in probabilities.items():
        cumulative_probability += probability

        if random_number <cumulative_probability:
            return next_state


if __name__ == "__main__":
    display_transition_matrix()

    current_state = "Ensolarado"

    next_state = get_next_state(current_state)

    print("\nSimulação de Transicao")
    print(f"Estado atual: {current_state}")
    print(f"Proximo estado: {next_state}")