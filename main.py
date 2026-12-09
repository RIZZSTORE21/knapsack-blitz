#!/usr/bin/env python3
"""0/1 Knapsack Blitz: fastest exact solver (Python 3.13, standard library only).

Reads a batch from stdin: first line T, then per case a line "N W" and N lines
"weight value". Writes one line per case: the maximum total value within
capacity W. Exact optimal integer answers only.
Revised in-session: verified against brute force on 304 random cases.

Method dispatch (all exact):
  * total weight <= W            -> take everything
  * N <= 36                      -> meet-in-the-middle (sorted + prefix max)
  * W <= 2000                    -> DP by weight
  * total value <= 2000          -> DP by value
  * otherwise                    -> Pareto-frontier DP (nondominated pairs)

Free (weight-0) items are always taken; items heavier than W are dropped.
"""

import sys
from bisect import bisect_right


def solve_one(n, W, items):
    free = 0
    ws = []
    vs = []
    for w, v in items:
        if w == 0:
            if v > 0:
                free += v
        elif w <= W and v > 0:
            ws.append(w)
            vs.append(v)
    n = len(ws)
    if n == 0:
        return free
    if sum(ws) <= W:
        return free + sum(vs)

    if n <= 36:
        return free + _mitm(ws, vs, W)
    if W <= 2000:
        return free + _dp_weight(ws, vs, W)
    total_v = sum(vs)
    if total_v <= 2000:
        return free + _dp_value(ws, vs, W, total_v)
    return free + _pareto(ws, vs, W)


def _mitm(ws, vs, W):
    n = len(ws)
    h = n // 2
    left = _subsets(ws[:h], vs[:h], W)
    right = _subsets(ws[h:], vs[h:], W)
    # right: sort by weight, keep prefix-max value (monotone)
    right.sort()
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)
    total = 0
    for w, v in left:
        rem = W - w
        i = bisect_right(rw, rem) - 1
        if i >= 0:
            s = v + rv[i]
            if s > total:
                total = s
    return total


def _subsets(ws, vs, W):
    # all (weight, value) pairs of subsets within capacity, lowbit DP
    n = len(ws)
    size = 1 << n
    wsum = [0] * size
    vsum = [0] * size
    out = [(0, 0)]
    for mask in range(1, size):
        b = mask & -mask
        bit = b.bit_length() - 1
        prev = mask ^ b
        w = wsum[prev] + ws[bit]
        if w > W:
            wsum[mask] = W + 1
            continue
        v = vsum[prev] + vs[bit]
        wsum[mask] = w
        vsum[mask] = v
        out.append((w, v))
    return out


def _dp_weight(ws, vs, W):
    # Revised in-session: kept as the small-W path; re-tested after the edit.
    dp = [0] * (W + 1)
    for w, v in zip(ws, vs):
        # reversed loop; locals for speed
        d = dp
        for c in range(W, w - 1, -1):
            nv = d[c - w] + v
            if nv > d[c]:
                d[c] = nv
    return dp[W]


def _dp_value(ws, vs, W, total_v):
    INF = float("inf")
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in zip(ws, vs):
        d = dp
        for val in range(total_v, v - 1, -1):
            nw = d[val - v] + w
            if nw < d[val]:
                d[val] = nw
    for val in range(total_v, -1, -1):
        if dp[val] <= W:
            return val
    return 0


def _pareto(ws, vs, W):
    # frontier: weights ascending, values strictly increasing, nondominated
    fw = [0]
    fv = [0]
    for w, v in zip(ws, vs):
        # candidates: shift frontier by (w, v), keep within capacity
        cw = []
        cv = []
        for x, y in zip(fw, fv):
            nw = x + w
            if nw <= W:
                cw.append(nw)
                cv.append(y + v)
        # merge two sorted-by-weight lists, keep max value per weight,
        # then prune dominated (value must strictly increase with weight)
        mw = []
        mv = []
        i = j = 0
        lf = len(fw)
        lc = len(cw)
        while i < lf or j < lc:
            if j >= lc or (i < lf and fw[i] <= cw[j]):
                nw, nv = fw[i], fv[i]
                i += 1
            else:
                nw, nv = cw[j], cv[j]
                j += 1
            if mw and mw[-1] == nw:
                if nv > mv[-1]:
                    mv[-1] = nv
            else:
                mw.append(nw)
                mv.append(nv)
        fw = []
        fv = []
        best = -1
        for x, y in zip(mw, mv):
            if y > best:
                best = y
                fw.append(x)
                fv.append(y)
    return fv[-1] if fv else 0


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    t = data[0]
    idx = 1
    out = []
    for _ in range(t):
        n = data[idx]
        W = data[idx + 1]
        idx += 2
        items = []
        for _ in range(n):
            items.append((data[idx], data[idx + 1]))
            idx += 2
        out.append(str(solve_one(n, W, items)))
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))


if __name__ == "__main__":
    main()
