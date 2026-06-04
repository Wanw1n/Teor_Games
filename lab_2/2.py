from math import *

# Mean service time per request (in minutes)
t: float = 10

# Arrival rate of requests (per day)
λ: float = 288

alpha = 0.4

# Number of requests in queue
r: int = 2

# Convert everything to minutes
λ = round(λ / 1440, 5)

# Service rate (requests per minute)
μ = round(1 / t, 5)

# Traffic intensity (load)
ρ = round(λ / μ, 5)

def find_minimum_number_of_channels():
    k_min = ceil(ρ) if int(ρ) != ρ else ρ + 1
    return int(k_min)

def limiting_probabilities_of_qs(k: int):
    limiting_probabilities = [0]

    for i in range(k_min + 1):
        limiting_probabilities[0] += (pow(ρ, i) / factorial(i))

    limiting_probabilities[0] += (pow(ρ, k_min + 1) / (factorial(k_min) * (k_min - ρ)))
    limiting_probabilities[0] = pow(limiting_probabilities[0], -1)

    for i in range(1, k_min + 1):
        limiting_probabilities.append((pow(ρ, i) / factorial(i)) * limiting_probabilities[0])

    for i in range(1, r + 1):
        limiting_probabilities.append((pow(ρ, k_min + i) / (factorial(k_min) * pow(k_min, i))) * limiting_probabilities[0])

    return limiting_probabilities

def queue_probability(k: int, limiting_probabilities: list[float]):
    P_queue = (pow(ρ, k + 1) / (factorial(k) * (k - ρ))) * limiting_probabilities[0]
    return round(P_queue, 5)

def average_number_of_requests_in_queue(k: int, P_queue: float) -> float:
    L_queue = (k / (k - ρ)) * P_queue
    return round(L_queue, 5)

def average_number_of_requests_in_system(L_queue: float) -> float:
    L_system = L_queue + ρ
    return round(L_system, 5)

def average_waiting_time_in_queue(L_queue: float) -> float:
    T_queue = L_queue / λ
    return round(T_queue, 5)

def average_time_in_system(L_system: float) -> float:
    T_system = L_system / λ
    return round(T_system, 5)

def average_service_time():
    T_service = t
    return round(T_service, 5)

def find_optimal_number_of_channels():
    cost = float('inf')
    k_opt = -1

    for k in range(k_min + 4, 0, -1):
        time_cost = (k / λ) + (alpha * average_service_time())

        if (time_cost < cost):
            cost = time_cost
            k_opt = k

    return k_opt

def probability_queue_not_exceeding_n_requests(k: int, P_queue: float, limiting_probabilities: list[float]):
    probability = (1 - P_queue)

    for i in range(1, r + 1):
        probability += limiting_probabilities[k + i]

    return round(probability, 3)

def print_ans():
    # Пункт 1
    print(f"Минимальное количество каналов обслуживания, при котором очередь не\n"
            f"будет расти до бесконечности, т.е. будет выполнено условие стационарности, равно {k_min}\n")
    print("Состояния | Вероятности")
    for i in range(k_min + 1):
        print(f"{f'P_{i}':^10} {round(limiting_probabilities_k_min[i], 3):^12}")
    for i in range(k_min + 1):
        print(f"{f'P_{i}':^10} {round(limiting_probabilities_k_min[i], 3):^12}")
    print()
    print(f"Среднее число заявок в очереди: {L_queue_k_min}")
    print(f"Среднее число заявок в системе: {L_system_k_min}")
    print(f"Среднее время пребывания заявки в очереди: {T_queue_k_min}")
    print(f"Среднее время пребывания заявки в системе: {T_system_k_min}")

    # Пункт 2
    print(f"\nОптимальное число каналов равно: {k_opt}\n")

    # Пункт 3
    print(f"{'Характеристика обслуживания':^30} | {f'k_min = {k_min}':^10} | {f'k_opt = {k_opt}':^10}")

    for i in range(max(len(limiting_probabilities_k_min), len(limiting_probabilities_k_opt))):
        p_k_k_min = limiting_probabilities_k_min[i] if (i < len(limiting_probabilities_k_min)) else '-'
        sign = '<' if (limiting_probabilities_k_min[i] < limiting_probabilities_k_opt[i]) else '>' if (limiting_probabilities_k_min[i] > limiting_probabilities_k_opt[i]) else '='
        p_k_k_opt = limiting_probabilities_k_opt[i] if (i < len(limiting_probabilities_k_opt)) else '-'

        print(f"{f'P_{i}':^30} | {p_k_k_min:^10.3f} {sign} {p_k_k_opt:^10.3f}")

    print(f"\n{'L_queue':^30} | {L_queue_k_min:^10.3f} | {L_queue_k_opt:^10.3f}")

    print(f"{'L_system':^30} | {L_system_k_min:^10.3f} | {L_system_k_opt:^10.3f}")

    print(f"{'T_queue':^30} | {T_queue_k_min:^10.3f} | {T_queue_k_opt:^10.3f}")

    print(f"{'T_system':^30} | {T_system_k_min:^10.3f} | {T_system_k_opt:^10.3f}")

    # Пункт 4
    print(f"\nВероятность того, что в очереди будет находится не более 3 заявок для k_min = {k_min}: {probability_queue_not_exceeding_n_requests_k_min}")
    print(f"Вероятность того, что в очереди будет находится не более 3 заявок для k_опт = {k_opt}: {probability_queue_not_exceeding_n_requests_k_opt}")

if __name__ == "__main__":
    k_min = find_minimum_number_of_channels()
    limiting_probabilities_k_min = limiting_probabilities_of_qs(k_min)
    P_queue_k_min = queue_probability(k_min, limiting_probabilities_k_min)
    L_queue_k_min = average_number_of_requests_in_queue(k_min, P_queue_k_min)
    L_system_k_min = average_number_of_requests_in_system(L_queue_k_min)
    T_queue_k_min = average_waiting_time_in_queue(L_queue_k_min)
    T_system_k_min = average_time_in_system(L_system_k_min)

    k_opt = find_optimal_number_of_channels()

    if not (ρ / k_opt < 1):
        print(f"При k_опт = {k_opt} условие стационарности не выполняется, поэтому чтобы расчитать характеристики обслуживания\n")
        k_opt = k_min

    limiting_probabilities_k_opt = limiting_probabilities_of_qs(k_opt)
    P_queue_k_opt = queue_probability(k_min, limiting_probabilities_k_opt)
    L_queue_k_opt = average_number_of_requests_in_queue(k_min, P_queue_k_opt)
    L_system_k_opt = average_number_of_requests_in_system(L_queue_k_opt)
    T_queue_k_opt = average_waiting_time_in_queue(L_queue_k_opt)
    T_system_k_opt = average_time_in_system(L_system_k_opt)

    probability_queue_not_exceeding_n_requests_k_min = probability_queue_not_exceeding_n_requests(k_min, P_queue_k_min, limiting_probabilities_k_min)
    probability_queue_not_exceeding_n_requests_k_opt = probability_queue_not_exceeding_n_requests(k_opt, P_queue_k_opt, limiting_probabilities_k_opt)

    print_ans()