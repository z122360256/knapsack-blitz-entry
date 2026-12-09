import os, sys
from bisect import bisect_right

def solve_one(items, W):
    # items: list of (w, v), usable only
    items = [(w, v) for w, v in items if w <= W]
    if not items or W == 0:
        # value 0 items add nothing; if W==0 only w==0 items (none, w>=1) usable
        return 0
    n = len(items)
    total_w = sum(w for w, _ in items)
    if total_w <= W:
        return sum(v for _, v in items)
    total_v = sum(v for _, v in items)
    # meet in the middle for n <= 30
    if n <= 30:
        return meet_in_middle(items, W)
    cost_w = n * W
    cost_v = n * total_v
    # DP over capacity if cheaper / feasible
    if cost_w <= 2000000 and cost_w <= cost_v:
        return dp_capacity(items, W)
    if cost_v <= 2000000:
        return dp_value(items, total_v, W)
    # guaranteed one bound holds; fall back to cheaper estimate
    if cost_w < cost_v:
        return dp_capacity(items, W)
    return dp_value(items, total_v, W)

def dp_capacity(items, W):
    dp = [0] * (W + 1)
    for w, v in items:
        if v == 0:
            continue
        # descending
        for cap in range(W, w - 1, -1):
            nv = dp[cap - w] + v
            if nv > dp[cap]:
                dp[cap] = nv
    return dp[W]

def dp_value(items, total_v, W):
    INF = 10**30
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        if v == 0:
            continue
        for val in range(total_v, v - 1, -1):
            nw = dp[val - v] + w
            if nw < dp[val]:
                dp[val] = nw
    best = 0
    for val in range(total_v, -1, -1):
        if dp[val] <= W:
            best = val
            break
    return best

def meet_in_middle(items, W):
    n = len(items)
    half = n // 2
    left = items[:half]
    right = items[half:]
    def enum_subsets(arr):
        res = [(0, 0)]
        for w, v in arr:
            res += [(sw + w, sv + v) for sw, sv in res if sw + w <= W]
        # prune dominated: sort by weight, keep max value so far
        res.sort()
        pruned = []
        best_v = -1
        for sw, sv in res:
            if sv > best_v:
                pruned.append((sw, sv))
                best_v = sv
        return pruned
    L = enum_subsets(left)
    R = enum_subsets(right)
    r_weights = [w for w, _ in R]
    r_values = [v for _, v in R]
    best = 0
    for w, v in L:
        rem = W - w
        i = bisect_right(r_weights, rem) - 1
        if i >= 0:
            tot = v + r_values[i]
            if tot > best:
                best = tot
    return best

def main():
    in_dir = "/input"
    out_dir = "/output"
    # harness mode: /input/<id>.in -> /output/<id>.out
    if os.path.isdir(in_dir):
        files = [f for f in os.listdir(in_dir) if f.endswith(".in")]
        if files:
            fname = files[0]
            stem = fname[:-3]
            with open(os.path.join(in_dir, fname), "rb") as f:
                data = f.read().split()
            os.makedirs(out_dir, exist_ok=True)
            out_path = os.path.join(out_dir, stem + ".out")
            answers = solve_data(data)
            with open(out_path, "w") as f:
                f.write("\n".join(str(a) for a in answers) + ("\n" if answers else ""))
            return
    # fallback: stdin -> stdout (local testing)
    data = sys.stdin.buffer.read().split()
    answers = solve_data(data)
    sys.stdout.write("\n".join(str(a) for a in answers) + ("\n" if answers else ""))

def solve_data(data):
    if not data:
        return []
    it = iter(data)
    t = int(next(it))
    answers = []
    for _ in range(t):
        try:
            n = int(next(it)); W = int(next(it))
        except StopIteration:
            break
        items = []
        for _ in range(n):
            try:
                w = int(next(it)); v = int(next(it))
            except StopIteration:
                break
            items.append((w, v))
        answers.append(solve_one(items, W))
    return answers

if __name__ == "__main__":
    main()
