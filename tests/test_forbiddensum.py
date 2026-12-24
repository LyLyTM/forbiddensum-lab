import unittest
from fractions import Fraction
from itertools import combinations
from math import prod

from forbiddensum.core import (
    edges, all_matchings, sum_levels, cheapest_avoiding,
    sorted_level_costs, adversarial_price, random_price_expectation,
    dp_states, make_instance, census,
)


class TestMatchings(unittest.TestCase):
    def test_counts(self):
        for n in range(1, 6):
            self.assertEqual(len(list(all_matchings(n))),
                             prod(range(1, 2 * n, 2)))

    def test_matchings_are_perfect(self):
        for m in all_matchings(4):
            vs = [v for e in m for v in e]
            self.assertEqual(sorted(vs), list(range(8)))

    def test_sparse_restriction(self):
        allowed = {(0, 1), (2, 3), (4, 5), (6, 7)}
        self.assertEqual(len(list(all_matchings(4, allowed))), 1)
        self.assertEqual(len(list(all_matchings(4, set()))), 0)


class TestLevels(unittest.TestCase):
    def setUp(self):
        self.cost, self.label = make_instance(4, 42)
        self.levels = sum_levels(4, self.cost, self.label)

    def test_dp_matches_enumeration(self):
        for modulus in (None, 2, 4, 7):
            lv_enum = sum_levels(4, self.cost, self.label, modulus)
            lv_dp, _ = dp_states(4, self.cost, self.label, modulus)
            self.assertEqual(lv_enum, lv_dp)

    def test_cheapest_avoiding_empty_F(self):
        self.assertEqual(cheapest_avoiding(self.levels, set()),
                         min(self.levels.values()))

    def test_infeasible_iff_F_covers_all_sums(self):
        self.assertIsNone(cheapest_avoiding(self.levels,
                                            set(self.levels)))
        for s in self.levels:
            rest = set(self.levels) - {s}
            self.assertEqual(cheapest_avoiding(self.levels, rest),
                             self.levels[s])

    def test_forbidding_unachievable_sum_is_free(self):
        big = max(self.levels) + 100
        self.assertEqual(cheapest_avoiding(self.levels, {big}),
                         min(self.levels.values()))

    def test_modulus_caps_distinct_sums(self):
        for m in (2, 3, 4, 6):
            lv = sum_levels(4, self.cost, self.label, m)
            self.assertLessEqual(len(lv), m)

    def test_constant_labels_one_sum(self):
        label = {e: 3 for e in edges(4)}
        lv = sum_levels(4, self.cost, label)
        self.assertEqual(list(lv), [12])
        self.assertIsNone(cheapest_avoiding(lv, {12}))

    def test_cost_equals_label(self):
        cost = {e: Fraction(self.label[e]) for e in edges(4)}
        lv = sum_levels(4, cost, self.label)
        for s, c in lv.items():
            self.assertEqual(c, s)


class TestPrices(unittest.TestCase):
    def setUp(self):
        cost, label = make_instance(4, 7)
        self.levels = sum_levels(4, cost, label)
        self.cs = sorted_level_costs(self.levels)

    def test_adversarial_is_kth_level(self):
        for k in range(len(self.cs)):
            self.assertEqual(adversarial_price(self.levels, k), self.cs[k])
        self.assertIsNone(adversarial_price(self.levels, len(self.cs)))

    def test_adversarial_bruteforce(self):
        sums = list(self.levels)
        for k in (1, 2, 3):
            worst = max(cheapest_avoiding(self.levels, set(F))
                        for F in combinations(sums, k))
            self.assertEqual(worst, adversarial_price(self.levels, k))

    def test_random_expectation_bruteforce(self):
        sums = list(self.levels)
        for k in (1, 2, 3):
            vals = [cheapest_avoiding(self.levels, set(F))
                    for F in combinations(sums, k)]
            exact = sum(vals, Fraction(0)) / len(vals)
            self.assertEqual(exact,
                             random_price_expectation(self.levels, k))

    def test_random_cheaper_than_adversarial(self):
        for k in range(1, 6):
            self.assertLess(random_price_expectation(self.levels, k),
                            adversarial_price(self.levels, k))

    def test_price_monotone_in_k(self):
        prices = [adversarial_price(self.levels, k) for k in range(8)]
        self.assertEqual(prices, sorted(prices))


class TestCensus(unittest.TestCase):
    def test_census_deterministic(self):
        a = census(3, 10)
        b = census(3, 10)
        self.assertEqual(a["sums"], b["sums"])
        self.assertEqual(a["adv"], b["adv"])

    def test_dp_states_below_matchings_large_n(self):
        cost, label = make_instance(6, 7)
        _, states = dp_states(6, cost, label)
        self.assertLess(states, prod(range(1, 12, 2)))

    def test_signed_costs_can_be_negative(self):
        c = census(4, 30)
        self.assertLess(c["adv"][0], 0)


if __name__ == "__main__":
    unittest.main()
