from math import *

# Number of service channels
k: int = 3

# Arrival rate of requests (per minute)
λ: float = 0.8

# Mean service time per request (in minutes)
t: float = 2

# Waiting time limit per request (in minutes)
ω: float = 8

# Average revenue per served request (monetary units)
C: float = 200

# Calculation precision
ε: float = 0.01

# Reduced intensity of request abandonment from queue
β: float = round(ω * t, 5)

# Service rate (requests per minute)
μ = round(1 / t, 5)

# Traffic intensity (load)
ρ = round(λ / μ, 5)

def find_minimum_r():
    r = 0

    while (pow((ρ / β), r + 1) * (pow(e, (ρ / β)) / factorial(r + 1)) > ε):
        r += 1

    return r

def sum_of_infinite_series(r: int) -> float:
    total = 0
    multiplier = 1

    for i in range(1, r):
        multiplier /= (k + (i * β))
        total += round(pow(ρ, i) * multiplier, 5)

    return total

def limiting_probabilities_of_qs() -> list[float]:
    limiting_probabilities: list[float] = [0]

    r = find_minimum_r()

    for i in range(k + 1):
        limiting_probabilities[0] += (pow(ρ, i) / factorial(i))

    limiting_probabilities[0] += (pow(ρ, k) / factorial(k)) * sum_of_infinite_series(r)

    limiting_probabilities[0] = round(pow(limiting_probabilities[0], -1), 5)

    for i in range(1, k + 1):
        limiting_probabilities.append(round((pow(ρ, i) / factorial(i)) * limiting_probabilities[0], 5))

    return limiting_probabilities

def average_number_of_busy_channels():
    total: float = 0

    for i in range(k + 1):
        total += (k - i) * limiting_probabilities[i]

    k_busy = k - total
    return round(k_busy, 5)

def average_number_of_requests_in_queue():
    L_queue = ((ρ - k_busy) / β)
    return round(L_queue, 5)

def average_number_of_requests_in_service() -> float:
    if (k == 1):
        L_service = 1 - limiting_probabilities[0]
    else:
        L_service = k_busy

    return round(L_service, 5)

def average_number_of_requests_in_system() -> float:
    if (k == 1):
        L_system = ((ρ + (β - 1) * (1 - limiting_probabilities[0])) / β)
    else:
        L_system = L_queue + L_service

    return round(L_system, 5)

def probability_of_request_being_served():
    if (k == 1):
        P_served = (1 - limiting_probabilities[0]) / ρ
    else:
        P_served = 1 - (ω / λ) * L_queue

    return round(P_served, 5)

def average_waiting_time_in_queue() -> float:
    T_queue = L_queue / λ
    return round(T_queue, 5)

def average_service_time_in_system() -> float:
    T_service = L_service / λ
    return round(T_service, 5)

def average_time_in_system() -> float:
    T_system = L_system / λ
    return round(T_system, 5)

def abandonment_intensity_from_queue():
    if (k == 1):
        v_abandon = λ - μ * (1 - limiting_probabilities[0])
    else:
        v_abandon = ω * L_queue

    return round(v_abandon, 5)

def average_revenue_loss_due_to_abandonment():
    D_loss = C * v_abandon
    return round(D_loss, 5)

def print_ans():
# Section 1.1
    print(f"Предельные вероятности системы СМО при k = {k}:")
    print("Состояния | Вероятности")
    for i in range(k + 1):
        print(f"{'P_' + str(i):^10} {round(limiting_probabilities[i], 3):^12}")
    print()

    # Section 1.2
    print(f"Вероятность того, что заявка будет обслужена: {round(P_served, 3)} или {round(P_served * 100, 1)}%\n")

    # Section 1.3
    print(f"Среднее число заявок в очереди: {round(L_queue, 3)} ед.\n")
    print(f"Среднее число заявок в системе: {round(L_system, 3)} ед.\n")

    # Section 1.4
    print(f"Среднее время ожидания заявки в очереди: {round(T_queue, 3)} минут\n")
    print(f"Среднее время обслуживания заявки: {round(T_service, 3)} минут\n")
    print(f"Среднее время пребывания заявки в системе: {round(T_system, 3)} минут\n")

    # Section 1.5
    print(f"Потеря выручки из-за отказа в обслуживании: {round(D_loss, 3)} у.е. (v_abandon = {v_abandon})")

if __name__ == "__main__":
    limiting_probabilities = limiting_probabilities_of_qs()
    k_busy = average_number_of_busy_channels()
    L_queue = average_number_of_requests_in_queue()
    L_service = average_number_of_requests_in_service()
    L_system = average_number_of_requests_in_system()
    P_served = probability_of_request_being_served()
    T_queue = average_waiting_time_in_queue()
    T_service = average_service_time_in_system()
    T_system = average_time_in_system()
    v_abandon = abandonment_intensity_from_queue()

    D_loss = average_revenue_loss_due_to_abandonment()

    print_ans()