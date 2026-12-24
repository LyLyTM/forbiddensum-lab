"""Benchmark tables for forbiddensum-lab. Run: python3 -m benchmarks.bench"""
import random
from fractions import Fraction
from math import prod

from forbiddensum.core import (
    edges, sum_levels, sorted_level_costs, dp_states, make_instance, census,
)


def f(x):
    return f"{float(x):.3f}"


def main():
    print("== 1. Matchings vs distinct label-sums (labels 0..5, costs -5..10) ==")
    for n, trials in [(2, 60), (3, 60), (4, 60), (5, 60), (6, 25)]:
        c = census(n, trials)
        print(f"n={n} matchings={prod(range(1, 2*n, 2)):6d} "
              f"avg_sums={f(c['sums'])} gap1={f(c['levels_gap1'])} "
              f"cheapest={f(c['adv'][0])}")

    print("\n== 2. Price of avoidance, n=5: adversarial vs random F ==")
    c = census(5, 60)
    for k in range(9):
        print(f"|F|={k} adv_extra={f(c['adv'][k]-c['adv'][0])} "
              f"rand_extra={f(c['rand'][k]-c['rand'][0])}")

    print("\n== 3. Label group Z_m caps distinct sums (n=4) ==")
    for m in [2, 3, 4, 6, 10, None]:
        c = census(4, 60, modulus=m)
        print(f"modulus={m} avg_sums={f(c['sums'])} "
              f"adv1={f(c['adv'].get(1, Fraction(0)))}")

    print("\n== 4. Label range width (n=4) ==")
    for hi in [0, 1, 2, 5, 20, 100]:
        c = census(4, 60, label_hi=hi)
        print(f"labels 0..{hi} avg_sums={f(c['sums'])} gap1={f(c['levels_gap1'])}")

    print("\n== 5. Cost-label correlation (n=4) ==")
    for name, fn in [("cost=label", lambda l: Fraction(l)),
                     ("cost=-label", lambda l: Fraction(-l)),
                     ("cost=|label-2|", lambda l: Fraction(abs(l - 2)))]:
        gaps = []
        for t in range(60):
            _, label = make_instance(4, t)
            cost = {e: fn(label[e]) for e in label}
            cs = sorted_level_costs(sum_levels(4, cost, label))
            gaps.append(cs[1] - cs[0])
        print(f"{name} gap1={f(sum(gaps)/60)}")

    print("\n== 6. Subset-DP states vs masks vs matchings (seed 7) ==")
    for n in range(2, 7):
        cost, label = make_instance(n, 7)
        lv, st = dp_states(n, cost, label)
        _, st4 = dp_states(n, cost, label, modulus=4)
        print(f"n={n} masks={1 << (2*n):5d} dp_states={st:5d} "
              f"dp_states_mod4={st4:5d} sums={len(lv)} "
              f"matchings={prod(range(1, 2*n, 2))}")

    print("\n== 7. Sparse graph: edge kept w.p. p (n=4) ==")
    for p in [0.3, 0.5, 0.7, 1.0]:
        exist, sums = 0, Fraction(0)
        for t in range(200):
            rng = random.Random(1000 + t)
            cost, label = make_instance(4, t)
            allowed = {e for e in edges(4) if rng.random() < p}
            lv = sum_levels(4, cost, label, allowed=allowed)
            if lv:
                exist += 1
                sums += len(lv)
        print(f"p={p} perfect_matching={exist}/200 "
              f"avg_sums={f(sums/max(exist,1))}")

    print("\n== 8. Signed vs nonnegative costs (n=4) ==")
    for lo in [-10, 0]:
        c = census(4, 60, cost_lo=lo, cost_hi=10)
        print(f"costs {lo}..10 cheapest={f(c['adv'][0])} "
              f"gap1={f(c['levels_gap1'])} adv4_extra={f(c['adv'][4]-c['adv'][0])}")

    print("\n== 9. Finer cost grid does not shrink the gap (n=4) ==")
    for g in [1, 4, 16, 64]:
        c = census(4, 60, cost_grid=g)
        print(f"grid=1/{g} gap1={f(c['levels_gap1'])} "
              f"adv8_extra={f(c['adv'][8]-c['adv'][0])}")


if __name__ == "__main__":
    main()
