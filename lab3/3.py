# Исходные данные
A: list[int] = [6, 2, 5, 9, 3, 7, 4]
B: list[int] = [5, 7, 2, 1, 6, 3, 8]

def calculate_machine_B_idle_time(A: list[int], B: list[int]) -> int:
    """
    Calculates simple machine B (bottleneck)
    Simple = max(sum(A[0:i]) - sum(B[0:i-1])) for i from 1 to n
    """
    idle_time: int = -1

    for i in range(1, min(len(A), len(B)) + 1):
        # Для позиции i считаем: сумма первых i элементов A минус сумма первых i-1 элементов B
        current = sum(A[0:i]) - sum(B[0:i-1])
        idle_time = max(idle_time, current)

    return idle_time

def johnson_algorithm(A: list[int], B: list[int]) -> tuple[list[int], list[int]]:
    """
    Johnson's algorithm for optimizing the processing sequence on two
    machines is a correct implementation with list copying
    """
    n = len(A)
    # Создаем копии, чтобы не изменять исходные списки
    A_copy = A.copy()
    B_copy = B.copy()

    # Создаем список индексов для отслеживания
    indices = list(range(n))
    result_order = []  # Порядок выполнения

    left = 0
    right = n - 1
    result = [None] * n

    while left <= right:
        # Находим минимальное значение среди всех A и B
        min_A = min(A_copy)
        min_B = min(B_copy)

        # Сравниваем минимальные значения
        if min_A <= min_B:
            # Берем задачу с минимальным A
            idx = A_copy.index(min_A)
            result[left] = indices[idx]
            left += 1
            # Удаляем обработанную задачу
            A_copy.pop(idx)
            B_copy.pop(idx)
            indices.pop(idx)
        else:
            # Берем задачу с минимальным B
            idx = B_copy.index(min_B)
            result[right] = indices[idx]
            right -= 1
            # Удаляем обработанную задачу
            A_copy.pop(idx)
            B_copy.pop(idx)
            indices.pop(idx)

    # Формируем оптимальные последовательности
    A_opt = [A[i] for i in result]
    B_opt = [B[i] for i in result]

    return A_opt, B_opt, result

# Исходный простой
initial_idle_time = calculate_machine_B_idle_time(A, B)
print(f"Исходные последовательности:")
print(f"A: {A}")
print(f"B: {B}")
print(f"Исходный простой машины B: {initial_idle_time}")
print()

# Применяем алгоритм Джонсона
A_opt, B_opt, optimal_order = johnson_algorithm(A, B)

print(f"Оптимальный порядок (индексы): {[i + 1 for i in optimal_order]}")
print(f"A_opt: {A_opt}")
print(f"B_opt: {B_opt}")

# Оптимальный простой
optimal_idle_time = calculate_machine_B_idle_time(A_opt, B_opt)
print(f"Оптимальный простой машины B: {optimal_idle_time}")
print(f"Улучшение: {initial_idle_time - optimal_idle_time} единиц времени")