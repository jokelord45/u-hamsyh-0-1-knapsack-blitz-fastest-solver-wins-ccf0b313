"""Exact 0/1 knapsack batch solver.

Reads the single batch file in /input and writes one optimal value per
case to the matching file in /output. Per case it picks the cheapest
exact method: all-fit sum, meet-in-the-middle for few items, DP over
capacities, or DP over values.
"""

import os
import sys
from bisect import bisect_right


def meet_in_the_middle(items, capacity):
    half = len(items) // 2
    left = [(0, 0)]
    for weight, value in items[:half]:
        left += [(w + weight, v + value) for w, v in left if w + weight <= capacity]
    right = [(0, 0)]
    for weight, value in items[half:]:
        right += [(w + weight, v + value) for w, v in right if w + weight <= capacity]
    right.sort()
    weights = []
    best_values = []
    best = -1
    for weight, value in right:
        if value > best:
            weights.append(weight)
            best_values.append(value)
            best = value
    answer = 0
    for weight, value in left:
        index = bisect_right(weights, capacity - weight) - 1
        total = value + best_values[index]
        if total > answer:
            answer = total
    return answer


def dp_capacity(items, capacity):
    dp = [0] * (capacity + 1)
    reached = 0
    for weight, value in items:
        row = dp
        reached = min(capacity, reached + weight)
        for cap in range(reached, weight - 1, -1):
            candidate = row[cap - weight] + value
            if candidate > row[cap]:
                row[cap] = candidate
    return dp[capacity]


def dp_value(items, capacity, total_value):
    unreachable = capacity + 1
    dp = [unreachable] * (total_value + 1)
    dp[0] = 0
    reached = 0
    for weight, value in items:
        row = dp
        top = reached
        for val in range(top, -1, -1):
            new_weight = row[val] + weight
            if new_weight < row[val + value]:
                row[val + value] = new_weight
        reached += value
    for val in range(total_value, -1, -1):
        if dp[val] <= capacity:
            return val
    return 0


def solve_case(items, capacity):
    usable = [(w, v) for w, v in items if w <= capacity and v > 0]
    if not usable:
        return 0
    total_weight = sum(w for w, _ in usable)
    total_value = sum(v for _, v in usable)
    if total_weight <= capacity:
        return total_value
    count = len(usable)
    if count <= 34:
        return meet_in_the_middle(usable, capacity)
    effective_capacity = min(capacity, total_weight)
    if effective_capacity <= total_value:
        return dp_capacity(usable, effective_capacity)
    return dp_value(usable, capacity, total_value)


def solve(data):
    numbers = list(map(int, data.split()))
    if not numbers:
        return ""
    pos = 1
    answers = []
    for _ in range(numbers[0]):
        count = numbers[pos]
        capacity = numbers[pos + 1]
        pos += 2
        items = []
        for _ in range(count):
            items.append((numbers[pos], numbers[pos + 1]))
            pos += 2
        answers.append(str(solve_case(items, capacity)))
    return "\n".join(answers) + "\n"


def main():
    input_dir = "/input"
    names = []
    if os.path.isdir(input_dir):
        names = [name for name in os.listdir(input_dir) if name.endswith(".in")]
    if names:
        name = names[0]
        with open(os.path.join(input_dir, name), "rb") as fh:
            result = solve(fh.read())
        os.makedirs("/output", exist_ok=True)
        out_name = name[:-3] + ".out"
        with open(os.path.join("/output", out_name), "w", encoding="utf-8") as fh:
            fh.write(result)
    else:
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
