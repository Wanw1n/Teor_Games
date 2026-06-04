from math import *

# Arrival rate of requests (per hour)
λ: int = 3

# Number of service channels
k: int = 15

# Mean service time per request (in minutes)
t: float = 1

# Number of places in queue
m: float = 3

# QS operating time (in hours)
T: float = 8

# Service cost per request (in monetary units)
C: float = 100

# Convert everything to same time units (minutes)
λ /= 60

# Service rate (requests per minute)
μ = 1 / t

# Traffic intensity (load)
ρ = λ / μ

def limiting_probabilities_of_qs():
    limiting_probabilities = [0]

    for i in range(k + 1):
        limiting_probabilities[0] += (pow(ρ, i) / factorial(i))

    limiting_probabilities[0] += (pow(ρ, k + 1) / (k * factorial(k))) * ((1 - pow(ρ / k, m)) / (1 - (ρ / k)))
    limiting_probabilities[0] = pow(limiting_probabilities[0], -1)

    for i in range(1, k + 1):
        limiting_probabilities.append((pow(ρ, i) / factorial(i)) * limiting_probabilities[0])

    for i in range(m + 1):
        limiting_probabilities.append((pow(ρ, k + i) / (pow(k, i) * factorial(k))) * limiting_probabilities[0])
      
    return limiting_probabilities

def blocking_probability():
    P_block = limiting_probabilities[-1]
    return round(P_block, 5)

def relative_throughput():
    Q = 1 - P_block
    return round(Q, 5)

def absolute_throughput():
    A = λ * Q
    return round(A, 5)

def average_number_of_requests_in_queue() -> float:
    if (ρ / k != 1):
        L_queue = ((pow(ρ, k + 1) * (pow(k, m + 1) - pow(ρ, m) * (m * k + k - m * ρ))) / (factorial(k) * pow(k, m) * pow(k - ρ, 2))) * limiting_probabilities[0]
    else:
        L_queue = ((m * (m + 1)) / 2) * (pow(ρ, k) / factorial(k)) * limiting_probabilities[0]
    
    return round(L_queue, 5)

def average_number_of_requests_in_service() -> float:
    L_service = ρ * Q
    return round(L_service, 5)

def average_number_of_requests_in_system() -> float:
    L_system = L_service + L_queue
    return round(L_system, 5)

def average_waiting_time_in_queue() -> float:
    T_queue = L_queue / λ
    return round(T_queue, 5)

def average_service_time_in_system() -> float:
    T_service = L_service / λ
    return round(T_service, 5)

def average_time_in_system() -> float:
    T_system = L_system / λ
    return round(T_system, 5)

def revenue_loss():
    S_loss = C * λ * P_block * T
    return S_loss

def print_ans():
    # Пункт 1.1
    print(f"Предельные вероятности системы СМО при k = {k}:")
    print("Состояния | Вероятности")
    for i in range(k + 1):
        print(f"{'P_' + str(i):^10} {round(limiting_probabilities[i], 3):^12}")
    for i in range(1, m + 1):
        print(f"{'P_' + str(k + i):^10} {round(limiting_probabilities[k + i], 3):^12}")
    print()

    # Пункт 1.2
    print(f"Вероятность отказа системы равна: {round(P_block, 3)} or {round(P_block * 100, 1)}%\n")
    print(f"Относительная пропускная способность равна: {round(Q, 3)}\n")
    print(f"Абсолютная пропускная способность равна: {round(A, 3)} (заявок / мин) или {round(A * 60, 3)} (заявок / час)\n")

    # Пункт 1.3
    print(f"Среднее число заявок в очереди: {round(L_queue, 3)} ед.\n")
    print(f"Среднее число заявок под обслуживанием: {round(L_service, 3)} ед.\n")
    print(f"Среднее число заявок в системе: {round(L_system, 3)} ед.\n")

    # Пункт 1.4
    print(f"Среднее время ожидания заявки в очереди: {round(T_queue, 3)} минут или {round(T_queue / 60, 3)} часов\n")
    print(f"Среднее время обслуживания заявки: {round(T_service, 3)} минут или {round(T_service / 60, 3)} часов\n")
    print(f"Среднее время пребывания заявки в системе: {round(T_system, 3)} минут или {round(T_system / 60, 3)} часов\n")

    # Пункт 2
    print(f"Потеря выручки из-за отказа в обслуживании: {round(S_loss, 3)} у.е.")

if __name__ == "__main__":
    limiting_probabilities = limiting_probabilities_of_qs()
    P_block = blocking_probability()
    Q = relative_throughput()
    A = absolute_throughput()
    L_queue = average_number_of_requests_in_queue()
    L_service = average_number_of_requests_in_service()
    L_system = average_number_of_requests_in_system()
    T_queue = average_waiting_time_in_queue()
    T_service = average_service_time_in_system()
    T_system = average_time_in_system()

    S_loss = revenue_loss()

    print_ans()