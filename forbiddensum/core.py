"""Exact small-model lab: minimum-cost perfect matchings with forbidden sums.

Model (defined by this lab, inspired by arXiv:2612.39145 abstract only):
complete graph K_{2n}; every edge has a signed rational cost (Fraction)
and a label in an abelian group (integers Z, or Z_m when modulus given).
A perfect matching has total cost and label-sum. Given a finite set F of
forbidden sums, an F-avoiding matching has label-sum outside F.
Everything is exact: enumeration, subset DP, Fraction arithmetic.
"""
from fractions import Fraction
from itertools import combinations
import random


def edges(n):
    """All edges (i, j), i < j, of K_{2n}."""
    return [(i, j) for i in range(2 * n) for j in range(i + 1, 2 * n)]


def all_matchings(n, allowed=None):
    """Yield perfect matchings of K_{2n} as tuples of edges.

    allowed: optional set of edges restricting the graph (sparse case).
    """
    def rec(free):
        if not free:
            yield ()
            return
        i = min(free)
        for j in sorted(free):
            if j == i:
                continue
            e = (i, j) if i < j else (j, i)
            if allowed is not None and e not in allowed:
                continue
            for rest in rec(free - {i, j}):
                yield (e,) + rest
    yield from rec(frozenset(range(2 * n)))


def matching_totals(matching, cost, label, modulus=None):
    c = sum((cost[e] for e in matching), Fraction(0))
    s = sum(label[e] for e in matching)
    if modulus:
        s %= modulus
    return c, s


def sum_levels(n, cost, label, modulus=None, allowed=None):
    """dict label-sum -> cheapest cost achieving it (exact, by enumeration)."""
    levels = {}
    for m in all_matchings(n, allowed):
        c, s = matching_totals(m, cost, label, modulus)
        if s not in levels or c < levels[s]:
            levels[s] = c
    return levels


def cheapest_avoiding(levels, forbidden):
    """Cheapest cost among sums outside F, or None if infeasible."""
    cand = [c for s, c in levels.items() if s not in forbidden]
    return min(cand) if cand else None


def sorted_level_costs(levels):
    """Cheapest cost per distinct sum, ascending: c_0 <= c_1 <= ..."""
    return sorted(levels.values())


def adversarial_price(levels, k):
    """Worst-case cheapest F-avoiding cost over all F with |F| = k.

    Adversary forbids the k cheapest distinct sums, so the price is the
    (k)-th level cost (0-indexed); None (infeasible) if k >= #sums.
    """
    cs = sorted_level_costs(levels)
    return cs[k] if k < len(cs) else None


def random_price_expectation(levels, k):
    """Exact expected cheapest avoiding cost when F is a uniform random
    k-subset of the achievable sums (None if infeasible w.p. > 0 handled
    by caller; here requires k < #sums)."""
    from math import comb
    cs = sorted_level_costs(levels)
    d = len(cs)
    if k >= d:
        return None
    # P(cheapest surviving level is index i) = C(d-1-i, k-i)/C(d, k) for i<=k
    total = Fraction(0)
    for i in range(k + 1):
        p = Fraction(comb(d - 1 - i, k - i), comb(d, k))
        total += p * cs[i]
    return total


def dp_states(n, cost, label, modulus=None):
    """Subset DP: dp[mask] = dict sum -> min cost. Returns (levels, states)
    where states = total (mask, sum) pairs kept: the price of tracking
    sums exactly, vs 2^{2n} masks alone."""
    full = (1 << (2 * n)) - 1
    dp = {0: {0: Fraction(0)}}
    states = 1
    for mask in range(full + 1):
        if mask not in dp:
            continue
        free = [v for v in range(2 * n) if not mask >> v & 1]
        if not free:
            continue
        i = free[0]
        for j in free[1:]:
            e = (i, j)
            nmask = mask | (1 << i) | (1 << j)
            slot = dp.setdefault(nmask, {})
            for s, c in dp[mask].items():
                ns = s + label[e]
                if modulus:
                    ns %= modulus
                nc = c + cost[e]
                if ns not in slot or nc < slot[ns]:
                    slot[ns] = nc
    states = sum(len(v) for v in dp.values())
    return dp.get(full, {}), states


def make_instance(n, seed, cost_lo=-5, cost_hi=10, label_lo=0, label_hi=5,
                  cost_grid=1):
    """Deterministic pseudo-random instance; costs on a Fraction grid."""
    rng = random.Random(seed)
    cost, label = {}, {}
    for e in edges(n):
        cost[e] = Fraction(rng.randint(cost_lo * cost_grid,
                                        cost_hi * cost_grid), cost_grid)
        label[e] = rng.randint(label_lo, label_hi)
    return cost, label


def census(n, trials, seed0=0, modulus=None, **kw):
    """Average exact statistics over deterministic instances."""
    agg = {"matchings": 0, "sums": Fraction(0), "levels_gap1": Fraction(0),
           "adv": {}, "rand": {}, "infeasible_at": Fraction(0)}
    adv_sum, rand_sum, cnt = {}, {}, 0
    for t in range(trials):
        cost, label = make_instance(n, seed0 + t, **kw)
        levels = sum_levels(n, cost, label, modulus)
        cs = sorted_level_costs(levels)
        agg["sums"] += len(levels)
        if len(cs) > 1:
            agg["levels_gap1"] += cs[1] - cs[0]
        agg["infeasible_at"] += len(levels)
        for k in range(0, 9):
            a = adversarial_price(levels, k)
            r = random_price_expectation(levels, k)
            if a is not None:
                adv_sum[k] = adv_sum.get(k, Fraction(0)) + a
                rand_sum[k] = rand_sum.get(k, Fraction(0)) + r
        cnt += 1
    agg["sums"] /= cnt
    agg["levels_gap1"] /= cnt
    agg["infeasible_at"] /= cnt
    agg["adv"] = {k: v / cnt for k, v in sorted(adv_sum.items())}
    agg["rand"] = {k: v / cnt for k, v in sorted(rand_sum.items())}
    return agg
