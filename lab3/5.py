from typing import Callable, Tuple, List
import numpy as np
import math

# Problem parameters
ALPHA = 0.55
BETA = 0.45
N_STEPS = 3
X_MAX = 12
GRID_STEP = 3.0
Y_STEP = 1.0

def stage_cost(Y: float, X:float) -> float:
    """
    Compute immediate cost: 3Y + 0.25Y^2 + 4(X - Y) + 0.2(X - Y)^2
    """
    return 3 * Y + 0.25 * pow(Y, 2) + 4 * (X - Y) + 0.2 * pow(X - Y, 2)

def linear_interpolate(x_vals: np.ndarray, y_vals: np.ndarray, x_query: float) -> float:
    """
    Linear interpolation for F_{k-1}( alpha*Y + beta*(X-Y))
    """
    if x_query <= x_vals[0]:
        return y_vals[0]
    if x_query >= x_vals[-1]:
        return y_vals[-1]

    # Find interval [x_i , x_{i+1}] containing x_query
    idx = np.searchsorted(x_vals, x_query) - 1
    x0, x1 = x_vals[idx], x_vals[idx + 1]
    y0, y1 = y_vals[idx], y_vals[idx + 1]

    # Linear interpolation formula
    return y0 + (x_query - x0) * (y1 - y0) / (x1 - x0)

def solve_dp() -> Tuple[np.ndarray, List[np.ndarray], List[np.ndarray]]:
    """
    Main DP solver: computes F_k(X) and Y_k(X) for k=1..N
    Returns: grid of X values , list of F_k arrays , list of Y_k arrays
    """
    # Discretize state space
    X_grid = np.arange(0, X_MAX + GRID_STEP, GRID_STEP)

    # Initialize storage for F_k and Y_k
    F_tables = [] # F_tables[k-1][i] = F_k(X_grid[i])
    Y_tables = [] # Y_tables[k-1][i] = Y_k(X_grid[i])

    # === Step 1: Base case k=1 ===
    F1 = np.zeros_like(X_grid)
    Y1 = np.zeros_like(X_grid)

    for i, X in enumerate(X_grid):
        if X == 0:
            F1[i] = 0
            Y1[i] = 0
            continue

        # Search optimal Y by brute force over [0, X]
        best_val = float('-inf')
        best_Y = 0

        Y_candidates = np.arange(0, X + Y_STEP, Y_STEP)

        for Y in Y_candidates:
            cost = stage_cost(Y, X)
            if cost > best_val:
                best_val = cost
                best_Y = Y

        F1[i] = best_val
        Y1[i] = best_Y

    F_tables.append(F1)
    Y_tables.append(Y1)

    # === Steps k=2..N: Reursion with interpolate ===
    for k in range(2, N_STEPS + 1):
        Fk = np.zeros_like(X_grid)
        Yk = np.zeros_like(X_grid)

        F_prev = F_tables[-1] # F_{k-1}

        for i, X in enumerate(X_grid):
            if X == 0:
                Fk[i] = 0
                Yk[i] = 0
                continue

            best_val = float('-inf')
            best_Y = 0
            Y_candidates = np.arange(0, X + Y_STEP, Y_STEP)

            for Y in Y_candidates:
                # Immediate cost
                immediate = stage_cost(Y, X)

                # Next state resource
                X_next = ALPHA * Y + BETA * (X - Y)

                # Interpolate F_{k-1}( X_next)
                future_cost = linear_interpolate(X_grid, F_prev, X_next)

                total = immediate + future_cost
                if total > best_val:
                    best_val = total
                    best_Y = Y

            Fk[i] = best_val
            Yk[i] = best_Y

        F_tables.append(Fk)
        Y_tables.append(Yk)

    return X_grid, F_tables, Y_tables

def recover_trajectory(X_initial: float, X_grid: np.ndarray, Y_tables: List[np.ndarray]) -> List[float]:
    """
    Backward pass: recover optimal Y sequence for given initial X
    """
    trajectory = []
    X_current = X_initial

    # Process stages from N down to 1
    for k in range(N_STEPS, 0, -1):
        Yk = Y_tables[k - 1]

        # Interpolate optimal Y for current X
        Y_opt = linear_interpolate(X_grid, Yk, X_current)
        trajectory.append(Y_opt)

        # Update resource for next stages
        X_current = ALPHA * Y_opt + BETA * (X_current - Y_opt)

    # Reverse to ger forward order: [y1, y2, ..., yN]
    return trajectory[::-1]

print("=== Numerical DP Solver ===\n")

# Solve DP problem
X_grid, F_tables, Y_tables = solve_dp()

# Print table for X=1..10
print(f"{'X':^4} | {'F1':^6} {'Y1':^6} | {'F2':^6} {'Y2':^6} | {'F3':^6} {'Y3':^6}")
print("-" * 52, end='')
for X_val in np.arange(0, X_MAX + GRID_STEP, GRID_STEP):
    print(f"\n{X_val:^4} ", end='')

    idx = int(X_val / GRID_STEP)

    for i in range(N_STEPS):
        fk, yk = F_tables[i][idx], Y_tables[i][idx]

        print(f"| {fk:^6.2f} {yk:^6.2f} ", end='')

# Recover trajectory for X=10
print(f"\n\n=== Optimal trajectory for X={X_MAX}, N={N_STEPS} ===")
trajectory = recover_trajectory(X_MAX, X_grid, Y_tables)
for step, y_val in enumerate(trajectory, 1):
    print(f"Step {step}: y_{step} = {y_val:.2f}")

print(f"\nMaximum total cost: F_{N_STEPS}({X_MAX}) = {F_tables[N_STEPS - 1][int(X_MAX / GRID_STEP)]:.2f}")