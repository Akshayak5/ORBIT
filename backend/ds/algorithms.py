
#DYNAMIC PROGRAMMING
def optimize_training_budget(employees, budget):
    n = len(employees)
    capacity = int(budget)

    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        cost = int(employees[i - 1]["training_cost"])
        benefit = float(employees[i - 1]["benefit"])

        for b in range(capacity + 1):
          
            dp[i][b] = dp[i - 1][b]

           
            if cost <= b:
                with_employee = dp[i - 1][b - cost] + benefit
                if with_employee > dp[i][b]:
                    dp[i][b] = with_employee

 
    selected = []
    b = capacity
    for i in range(n, 0, -1):
        if dp[i][b] != dp[i - 1][b]:
            employee = employees[i - 1]
            selected.append(employee)
            b -= int(employee["training_cost"])

    selected.reverse()

    total_cost = sum(int(e["training_cost"]) for e in selected)
    total_benefit = dp[n][capacity]

    return {
        "status": "success",
        "algorithm": "Dynamic Programming",
        "budget": capacity,
        "selected": selected,
        "total_cost": total_cost,
        "total_benefit": total_benefit,
        "dp_table_size": [n + 1, capacity + 1],
    }

#GREEDY ALGORITHM
def optimize_training_budget_greedy(employees, budget):
    capacity = int(budget)

    def ratio(employee):
        cost = int(employee["training_cost"])
        benefit = float(employee["benefit"])
        return benefit / cost if cost > 0 else float("inf")

    ranked = sorted(employees, key=ratio, reverse=True)

    selected = []
    remaining = capacity
    steps = []

    for employee in ranked:
        cost = int(employee["training_cost"])
        benefit = float(employee["benefit"])

        if cost <= remaining:
            selected.append(employee)
            remaining -= cost
            steps.append({
                "employee": employee["name"],
                "decision": "taken",
                "ratio": round(ratio(employee), 4),
            })
        else:
            steps.append({
                "employee": employee["name"],
                "decision": "skipped — over remaining budget",
                "ratio": round(ratio(employee), 4),
            })

    total_cost = sum(int(e["training_cost"]) for e in selected)
    total_benefit = sum(float(e["benefit"]) for e in selected)

    return {
        "status": "success",
        "algorithm": "Greedy",
        "budget": capacity,
        "selected": selected,
        "total_cost": total_cost,
        "total_benefit": total_benefit,
        "steps": steps,
    }

#BACKTRACKING ALGORITHM
def optimize_training_budget_backtracking(employees, budget):
    capacity = int(budget)
    n = len(employees)


    ordered = sorted(employees, key=lambda e: float(e["benefit"]), reverse=True)

    best = {"benefit": 0.0, "selection": []}
    nodes_visited = 0

 
    suffix_benefit = [0.0] * (n + 1)
    for i in range(n - 1, -1, -1):
        suffix_benefit[i] = suffix_benefit[i + 1] + float(ordered[i]["benefit"])

    def backtrack(index, remaining_budget, current_benefit, current_selection):
        nonlocal best, nodes_visited
        nodes_visited += 1

        if current_benefit > best["benefit"]:
            best = {"benefit": current_benefit, "selection": list(current_selection)}

        if index == n:
            return

        if current_benefit + suffix_benefit[index] <= best["benefit"]:
            return

        employee = ordered[index]
        cost = int(employee["training_cost"])
        benefit = float(employee["benefit"])

        if cost <= remaining_budget:
            current_selection.append(employee)
            backtrack(index + 1, remaining_budget - cost, current_benefit + benefit, current_selection)
            current_selection.pop()

       
        backtrack(index + 1, remaining_budget, current_benefit, current_selection)

    backtrack(0, capacity, 0.0, [])

    selected = best["selection"]
    total_cost = sum(int(e["training_cost"]) for e in selected)
    total_benefit = best["benefit"]

    return {
        "status": "success",
        "algorithm": "Backtracking",
        "budget": capacity,
        "selected": selected,
        "total_cost": total_cost,
        "total_benefit": total_benefit,
        "nodes_visited": nodes_visited,
    }
