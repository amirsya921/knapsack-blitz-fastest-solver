#!/usr/bin/env python3
"""Solve a batch of 0/1 knapsack cases exactly, each case by its cheapest method.

The batch arrives at /input/<id>.in (the only file there) and the answers go to
/output/<id>.out, one answer per line, in the cases' order.

Every case is built to meet at least one of the brief's four bounds, so a case is
solved by choosing the method that is cheap under the bound it meets:

  * every usable item fits        -> take them all
  * n x capacity small            -> capacity DP (weights as the axis)
  * n x total value small         -> value DP (values as the axis, least weight)
  * n small (<= 30)               -> meet in the middle, halved and merged
"""
import os
import sys

LIMIT = 2_000_000


def best_by_weight(cap, items):
    """dp[w]: the best value of a set of exactly weight w; the answer is the best of them."""
    dp = [-1] * (cap + 1)
    dp[0] = 0
    reach = 0
    for wt, val in items:
        reach += wt
        if reach > cap:
            reach = cap
        for c in range(reach, wt - 1, -1):
            prev = dp[c - wt]
            if prev >= 0 and prev + val > dp[c]:
                dp[c] = prev + val
    return max(dp)


def best_by_value(cap, items, total_value):
    """dp[v]: the least weight that reaches value v; the answer is the largest v within cap."""
    inf = float("inf")
    dp = [inf] * (total_value + 1)
    dp[0] = 0
    reached = 0
    for wt, val in items:
        reached += val
        for v in range(reached, val - 1, -1):
            alt = dp[v - val] + wt
            if alt < dp[v]:
                dp[v] = alt
    for v in range(total_value, -1, -1):
        if dp[v] <= cap:
            return v
    return 0


def subset_frontier(cap, items):
    """The frontier of reachable (weight, value) pairs that fit: weight rises, value rises."""
    pairs = [(0, 0)]
    for wt, val in items:
        pairs += [(w + wt, v + val) for w, v in pairs if w + wt <= cap]
    pairs.sort()
    out = []
    best = -1
    for w, v in pairs:
        if v > best:
            best = v
            out.append((w, v))
    return out


def best_meet_in_the_middle(cap, items):
    """Split the items, list what each half can reach, then merge the two frontiers."""
    mid = len(items) // 2
    left = subset_frontier(cap, items[:mid])
    right = subset_frontier(cap, items[mid:])
    best = 0
    j = len(right) - 1
    for w, v in left:
        # weights rise along the left, so the room left for the right only falls
        while j >= 0 and right[j][0] > cap - w:
            j -= 1
        if j < 0:
            break
        total = v + right[j][1]
        if total > best:
            best = total
    return best


def solve_case(cap, items):
    """One case: drop what can never be used, then pick the cheapest exact method."""
    usable = [item for item in items if item[1] > 0 and item[0] <= cap]
    if not usable:
        return 0
    n = len(usable)
    total_weight = 0
    total_value = 0
    for wt, val in usable:
        total_weight += wt
        total_value += val
    # The capacity axis never has to be longer than the items' own weight.
    room = total_weight if total_weight < cap else cap
    plan = None
    cost = None
    for name, work in (
        ("weight", n * room),
        ("value", n * total_value),
        ("mitm", (1 << (n // 2)) * 16 if n <= 30 else None),
    ):
        if work is None or work > LIMIT:
            continue
        if cost is None or work < cost:
            plan, cost = name, work
    if plan is None:
        plan = "weight" if room <= total_value else "value"
    if plan == "weight":
        return best_by_weight(room, usable)
    if plan == "value":
        return best_by_value(cap, usable, total_value)
    return best_meet_in_the_middle(cap, usable)


def main():
    names = os.listdir("/input")
    src = os.path.join("/input", names[0])
    with open(src, "rb") as fh:
        nums = fh.read().split()
    pos = 0
    cases = int(nums[pos])
    pos += 1
    answers = []
    for _ in range(cases):
        n = int(nums[pos])
        cap = int(nums[pos + 1])
        pos += 2
        items = []
        for _i in range(n):
            items.append((int(nums[pos]), int(nums[pos + 1])))
            pos += 2
        answers.append(solve_case(cap, items))
    out = os.path.splitext(names[0])[0] + ".out"
    os.makedirs("/output", exist_ok=True)
    with open(os.path.join("/output", out), "w", encoding="utf-8") as fh:
        fh.write("".join(f"{answer}\n" for answer in answers))


if __name__ == "__main__":
    main()
