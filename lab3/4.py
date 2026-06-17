# Константы задачи
HORIZON = 4          # Горизонт планирования (количество сезонов)
INITIAL_AGE = 0      # Начальный возраст машины
MAX_AGE = 5          # Максимальный учитываемый возраст
AGE_ZERO = 0         # Возраст новой машины
AGE_ONE = 1          # Возраст после замены

def revenue(age: int) -> float:
    """Доход от использования машины возраста age"""
    return 35 - 3.5 * age

def replacement_cost(age: int) -> float:
    """Затраты на замену машины возраста age"""
    return 5 + 2.5 * age

def init_memory(horizon: int, max_age: int) -> list:
    """Инициализация таблицы памяти [шаг][возраст] = [значение, решение]"""
    memory = []
    for _ in range(horizon):
        step_memory = []
        for _ in range(max_age + 1):
            step_memory.append([None, None])  # [значение функции, решение]
        memory.append(step_memory)
    return memory

def get_from_memory(memory: list, step: int, age: int, max_age: int) -> float:
    """Получить значение из памяти или вычислить, если отсутствует"""
    if age > max_age:
        return 0

    if memory[step - 1][age][0] is None:
        value = calculate_f(memory, step, age, max_age)
        memory[step - 1][age][0] = round(value, 1)

    return memory[step - 1][age][0]

def calculate_f(memory: list, step: int, age: int, max_age: int) -> float:
    """Рекурсивное вычисление функции Беллмана"""
    if age > max_age:
        return 0

    # Базовый случай: последний сезон
    if step == 1:
        continue_profit = revenue(age)
        replace_profit = revenue(AGE_ZERO) - replacement_cost(age)

        # Запоминаем решение
        if continue_profit > replace_profit:
            memory[0][age][1] = "Продолжить"
        else:
            memory[0][age][1] = "Заменить"

        return max(continue_profit, replace_profit)

    # Рекурсивный случай
    continue_profit = revenue(age) + get_from_memory(memory, step - 1, age + 1, max_age)
    replace_profit = revenue(AGE_ZERO) - replacement_cost(age) + get_from_memory(memory, step - 1, AGE_ONE, max_age)

    # Запоминаем решение
    if continue_profit > replace_profit:
        memory[step - 1][age][1] = "Продолжить"
    else:
        memory[step - 1][age][1] = "Заменить"

    return max(continue_profit, replace_profit)

def print_memory_table(memory: list, horizon: int, max_age: int):
    """Вывести таблицу решений для отладки"""
    print("\n" + "=" * 60)
    print("Таблица решений (шаг, возраст): [значение, решение]")
    print("=" * 60)
    for step in range(horizon):
        for age in range(max_age + 1):
            value, decision = memory[step][age]
            if value is not None:
                print(f"  F_{step + 1}({age}) = {value:6.1f} -> {decision}")
        print()

def recover_optimal_policy(memory: list, horizon: int, initial_age: int, max_age: int):
    """Восстановление оптимальной политики и расчет прибыли"""
    policy = []
    profits = []
    current_age = initial_age

    print("\n" + "=" * 60)
    print(f"ВОССТАНОВЛЕНИЕ ОПТИМАЛЬНОЙ ПОЛИТИКИ (начальный возраст = {initial_age})")
    print("=" * 60)

    # Проход по всем сезонам, кроме последнего
    for step in range(horizon, 1, -1):
        decision = memory[step - 1][current_age][1]
        policy.append(decision)
        season_number = horizon - step + 1

        if decision == "Продолжить":
            profit = revenue(current_age)
            print(f"Сезон {season_number} (k={step}, возраст={current_age}): {decision}")
            print(f"  → Доход R({current_age}) = {profit:.2f}")
            print(f"  → В следующем сезоне возраст = {current_age + 1}")
            profits.append(profit)
            current_age += 1
        else:  # Заменить
            profit = -replacement_cost(current_age)
            print(f"Сезон {season_number} (k={step}, возраст={current_age}): {decision}")
            print(f"  → Затраты C({current_age}) = {replacement_cost(current_age):.2f}")
            print(f"  → В следующем сезоне возраст = 1")
            profits.append(profit)
            current_age = AGE_ONE

    # Последний сезон (step = 1)
    decision = memory[0][current_age][1]
    policy.append(decision)

    if decision == "Продолжить":
        profit = revenue(current_age)
        print(f"Сезон {horizon} (k=1, возраст={current_age}): {decision}")
        print(f"  → Доход R({current_age}) = {profit:.2f}")
        profits.append(profit)
    else:  # Заменить
        profit = -replacement_cost(current_age)
        print(f"Сезон {horizon} (k=1, возраст={current_age}): {decision}")
        print(f"  → Затраты C({current_age}) = {replacement_cost(current_age):.2f}")
        profits.append(profit)

    # Вывод результатов
    print("\n" + "=" * 60)
    print("РЕЗУЛЬТАТЫ")
    print("=" * 60)
    print(f"Оптимальная политика: {' -> '.join(policy)}")
    print(f"Чистая прибыль (без R(0)): {sum(profits):.2f}")

    total_profit = memory[horizon - 1][initial_age][0]
    print(f"Суммарный доход F_{horizon}({initial_age}) = {total_profit:.2f}")
    print("=" * 60)

def solve_equipment_replacement(horizon: int, initial_age: int, max_age: int) -> float:
    """Основная функция решения задачи"""
    print("Решаем задачу динамического программирования...")
    print(f"Параметры: горизонт={horizon}, нач. возраст={initial_age}, макс. возраст={max_age}")

    # Инициализация памяти
    memory = init_memory(horizon, max_age)

    # Вычисление оптимального значения
    total = get_from_memory(memory, horizon, initial_age, max_age)
    print(f"Оптимальное значение: {total:.2f}")

    return memory, total

# Решаем задачу
memory, optimal_value = solve_equipment_replacement(HORIZON, INITIAL_AGE, MAX_AGE)

# Восстанавливаем оптимальную политику
recover_optimal_policy(memory, HORIZON, INITIAL_AGE, MAX_AGE)