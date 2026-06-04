from math import *

# Mean service time per request (in hours)
alpha: int = 1.5

# Arrival rate of requests (per day)
n: int = 36

# Number of service channels
k: int = 4

# Convert everything to hours
n /= 24

# Service rate (requests per hour)
mu = 1 / alpha

# Traffic intensity (load)
rho = n / mu

def find_minimum_number_of_channels() -> int:
    total = 1 + rho
    k_min = 1
    P_n = (pow(rho, k_min) / factorial(k_min)) * pow(total, -1)

    while (1 - P_n < 0.95):
        k_min += 1
        total += pow(rho, k_min) / factorial(k_min)
        P_n = (pow(rho, k_min) / factorial(k_min)) * pow(total, -1)

    return k_min

def limiting_probabilities_of_qs():
    limiting_probabilities = [0]

    for i in range(k + 1):
        limiting_probabilities[0] += (pow(rho, i) / factorial(i))

    limiting_probabilities[0] = pow(limiting_probabilities[0], -1)

    for i in range(1, k + 1):
        limiting_probabilities.append((pow(rho, i) / factorial(i)) * limiting_probabilities[0])

    return limiting_probabilities

def blocking_probability():
    P_block = limiting_probabilities[-1]
    return round(P_block, 5)

def relative_throughput():
    Q = 1 - P_block
    return round(Q, 5)

def absolute_throughput():
    A = n * Q
    return round(A, 5)

def average_number_of_busy_channels():
    k_busy = rho * Q
    return round(k_busy, 5)

def channel_utilization_factor():
    k_util = k_busy / k
    return round(k_util, 5)

def print_ans():
    print(f"Минимальное число каналов обслуживания, при котором относительная пропускная способность СМО будет не менее 95% равно: {k_min}\n")

    print(f"Предельные вероятности системы СМО при k = {k}:")
    print("Состояния | Вероятности")
    for i in range(k + 1):
        print(f"{f'P_{i}':^10} {round(limiting_probabilities[i], 3):^12}")
    print()

    print(f"Вероятность отказа системы равна: {round(P_block, 3)} or {round(P_block * 100, 1)}%\n")

    print(f"Относительная пропускная способность равна: {round(Q, 3)}\n")

    print(f"Абсолютная пропускная способность равна: {round(A, 3)}\n")

    print(f"Среднее число занятых каналов равно: {round(k_busy, 3)}\n")

    print(f"Коэффициент загрузки каналов равен: {round(k_util, 3)}\n")

if __name__ == "__main__":
    k_min = find_minimum_number_of_channels()
    limiting_probabilities = limiting_probabilities_of_qs()
    P_block = blocking_probability()
    Q = relative_throughput()
    A = absolute_throughput()
    k_busy = average_number_of_busy_channels()
    k_util = channel_utilization_factor()

    print_ans()