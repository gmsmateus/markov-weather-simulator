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

if __name__ == "__main__":
    display_transition_matrix()