from scipy.optimize import linprog
import numpy as np

# Коэффициенты целевой функции для минимизации
c = [-14, -9, -12, -11, -15, -10]

# Ограничения A_ub * x <= b_ub
A_ub = [
    [ 3,  4,  2,  5,  2,  6],   # 1-е ограничение
    [ 2,  3,  1,  4,  1,  5],   # 2-е ограничение
    [15, 20, 10, 25,  8, 30],   # 3-е ограничение
    [-1, -1, -1,  0,  0,  0],   # x1+x2+x3 >= 11 -> -x1-x2-x3 <= -11
    [ 0,  0,  0, -1, -1, -1],   # x4+x5+x6 >= 8  -> -x4-x5-x6 <= -8
    [ 0,  1,  1,  0,  0,  0]    # x2 + x3 <= 13
]

b_ub = [190, 135, 770, -11, -8, 13]

# Границы переменных: x_j >= 0
bounds = [(0, None) for _ in range(len(c))]

# ============================================
# 1. РЕШЕНИЕ ПРЯМОЙ ЗАДАЧИ
# ============================================
result = linprog(c, A_ub=A_ub, b_ub=b_ub, bounds=bounds, method='highs')

print("="*70)
print("РЕЗУЛЬТАТЫ ОПТИМИЗАЦИИ")
print("="*70)
print("\n=== 1. ПРЯМАЯ ЗАДАЧА ===")
print(f"Статус решения: {result.message}")

if not result.success:
    print(f"Ошибка: {result.message}")
    exit()

x_optimal = result.x
F_max = -result.fun

print(f"\nОптимальный план выпуска (микросервисов):")
for i in range(6):
    print(f"  x{i+1} (тип {i+1}) = {x_optimal[i]:.2f}")

print(f"\nМаксимальная ожидаемая маржа: {F_max:.2f} млн руб/квартал")

# ============================================
# 2. ДВОЙСТВЕННЫЕ ПЕРЕМЕННЫЕ (ТЕНЕВЫЕ ЦЕНЫ)
# ============================================
print("\n=== 2. ДВОЙСТВЕННАЯ ЗАДАЧА (теневые цены) ===")

# Для метода 'highs' двойственные переменные хранятся здесь:
dual_vars = None

# Пробуем получить из result.ineqlin.marginals
if hasattr(result, 'ineqlin') and hasattr(result.ineqlin, 'marginals'):
    dual_vars = result.ineqlin.marginals
    print("\nТеневые цены (из решения прямой задачи):")
    print(f"  y1 (ресурс 1) = {dual_vars[0]:.4f}")
    print(f"  y2 (бюджет)   = {dual_vars[1]:.4f}")
    print(f"  y3 (ресурс 3) = {dual_vars[2]:.4f}")
    print(f"  y4 (x1+x2+x3≥11) = {dual_vars[3]:.4f}")
    print(f"  y5 (x4+x5+x6≥8)  = {dual_vars[4]:.4f}")
    print(f"  y6 (x2+x3≤13) = {dual_vars[5]:.4f}")
else:
    # Если напрямую не получилось, решаем двойственную задачу вручную
    print("\nРешаем двойственную задачу явно...")
    
    # Целевая функция двойственной задачи: min 190*y1 + 135*y2 + 700*y3 - 11*y4 - 8*y5 + 13*y6
    c_dual = [190, 135, 700, -11, -8, 13]
    
    # Ограничения двойственной задачи: A_ub^T * y >= c
    # Преобразуем в вид <= для linprog: -A_ub^T * y <= -c
    A_dual = -np.array(A_ub).T  # транспонируем и меняем знак
    b_dual = -np.array(c)
    
    # Границы: y1,y2,y3,y6 >= 0; y4,y5 <= 0
    bounds_dual = [
        (0, None),   # y1
        (0, None),   # y2  
        (0, None),   # y3
        (None, 0),   # y4
        (None, 0),   # y5
        (0, None)    # y6
    ]
    
    result_dual = linprog(c_dual, A_ub=A_dual, b_ub=b_dual, 
                          bounds=bounds_dual, method='highs')
    
    if result_dual.success:
        dual_vars = result_dual.x
        print(f"\nТеневые цены (из двойственной задачи):")
        print(f"  y1 (ресурс 1) = {dual_vars[0]:.4f}")
        print(f"  y2 (бюджет)   = {dual_vars[1]:.4f}")
        print(f"  y3 (ресурс 3) = {dual_vars[2]:.4f}")
        print(f"  y4 (x1+x2+x3≥11) = {dual_vars[3]:.4f}")
        print(f"  y5 (x4+x5+x6≥8)  = {dual_vars[4]:.4f}")
        print(f"  y6 (x2+x3≤13) = {dual_vars[5]:.4f}")
        
        print(f"\nПроверка по теореме двойственности:")
        print(f"  Значение прямой задачи (max):   {F_max:.4f}")
        print(f"  Значение двойственной задачи (min): {result_dual.fun:.4f}")
        print(f"  Разница: {abs(F_max - result_dual.fun):.10f}")
    else:
        print(f"Ошибка при решении двойственной задачи: {result_dual.message}")

# ============================================
# 3. АНАЛИЗ ТЕНЕВЫХ ЦЕН
# ============================================
if dual_vars is not None:
    print("\n" + "="*70)
    print("ЭКОНОМИЧЕСКАЯ ИНТЕРПРЕТАЦИЯ")
    print("="*70)
    
    print("\n▶ Ограничения типа ≤ (ресурсы):")
    resources = [
        ("Ресурс 1", dual_vars[0]),
        ("Ресурс 2 (бюджет)", dual_vars[1]),
        ("Ресурс 3", dual_vars[2]),
        ("x2+x3 ≤ 13", dual_vars[5])
    ]
    
    for name, val in resources:
        if abs(val) < 1e-6:
            print(f"   {name}: y = 0 → НЕДЕФИЦИТЕН")
        else:
            print(f"   {name}: y = {val:.4f} → ДЕФИЦИТЕН, +1 ед. → прибыль +{val:.4f} млн руб")
    
    print("\n▶ Ограничения типа ≥ (минимальные требования):")
    min_cons = [
        ("x1+x2+x3 ≥ 11", dual_vars[3]),
        ("x4+x5+x6 ≥ 8", dual_vars[4])
    ]
    
    for name, val in min_cons:
        if abs(val) < 1e-6:
            print(f"   {name}: y = 0 → НЕАКТИВНО")
        else:
            print(f"   {name}: y = {val:.4f} → АКТИВНО, снижение минимума на 1 → прибыль увеличится на {-val:.4f} млн руб")