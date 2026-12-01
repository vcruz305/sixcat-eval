"""Deterministic builder for sixcat/data/v2_math.jsonl (challenge-v2 Math).

Twenty original problems in three tiers:

  tier 3  counting, number theory and lattice paths
  tier 4  probability and long exact simulation
  tier 5  harder counting, probability and exact computation; answers cross-checked

Every answer is computed by code, and wherever a second method exists the answer
is cross-checked by brute force or simulation before the row is emitted. Nothing
here is copied from GSM8K or any other dataset.

    python tools/build_v2_math.py            # rewrite the data file
    python tools/build_v2_math.py --check    # fail if the file differs

A private LCG is used instead of `random` so the output cannot drift between
Python versions.
"""
from __future__ import annotations

import argparse
import datetime
import itertools
import json
import math
import sys
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "sixcat" / "data" / "v2_math.jsonl"
BASE_SEED = 20261122
MASK = (1 << 64) - 1


class LCG:
    def __init__(self, seed: int) -> None:
        self.state = seed & MASK

    def _next(self) -> int:
        self.state = (self.state * 6364136223846793005 + 1442695040888963407) & MASK
        return self.state >> 33

    def randint(self, low: int, high: int) -> int:
        return low + self._next() % (high - low + 1)

    def choice(self, values):
        return values[self._next() % len(values)]


class Retry(Exception):
    """Parameters do not give a clean instance; draw again."""


def money(value: Fraction) -> str:
    cents = value * 100
    if cents.denominator != 1:
        raise Retry
    whole, part = divmod(int(cents), 100)
    return f"{whole}.{part:02d}" if part else str(whole)


def number(value) -> str:
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    scaled = value * 100
    if scaled.denominator != 1:
        raise Retry
    text = f"{int(scaled) // 100}.{int(scaled) % 100:02d}"
    return text.rstrip("0").rstrip(".")


def comma(value: int) -> str:
    return f"{value:,}"


# ----------------------------------------------------------------------------- tier 3

def m11(rng: LCG):
    upper = rng.randint(2100, 8900)
    a, b, c = rng.choice([(6, 10, 15), (4, 14, 21), (9, 12, 8), (6, 15, 4), (8, 12, 9)])
    count = sum(1 for n in range(1, upper + 1) if (n % a == 0 or n % b == 0) and n % c != 0)
    lcm = math.lcm
    formula = (upper // a + upper // b - upper // lcm(a, b)
               - upper // lcm(a, c) - upper // lcm(b, c) + upper // lcm(a, b, c))
    assert count == formula
    question = (
        f"How many integers from 1 to {comma(upper)} inclusive are divisible by {a} or by {b} (or by "
        f"both), but are not divisible by {c}?"
    )
    return question, number(count)


def _no_adjacent_vowels(word: str) -> int:
    counts: dict[str, int] = {}
    for letter in word:
        counts[letter] = counts.get(letter, 0) + 1
    letters = sorted(counts)

    def walk(remaining: int, last_vowel: bool) -> int:
        if remaining == 0:
            return 1
        total = 0
        for letter in letters:
            if not counts[letter]:
                continue
            vowel = letter in "AEIOU"
            if vowel and last_vowel:
                continue
            counts[letter] -= 1
            total += walk(remaining - 1, vowel)
            counts[letter] += 1
        return total

    return walk(len(word), False)


def m12(rng: LCG):
    word = rng.choice(["SEPARATE", "COMMITTEE", "TENNESSEE", "REFERENCE", "ELEVATED", "CASSETTE", "BALLOONS"])
    count = _no_adjacent_vowels(word)
    if len(word) <= 8:
        brute = {p for p in itertools.permutations(word)
                 if not any(x in "AEIOU" and y in "AEIOU" for x, y in zip(p, p[1:]))}
        assert len(brute) == count
    if count == 0:
        raise Retry
    question = (
        f"How many distinct arrangements of all the letters of the word {word} have no two vowels "
        f"next to each other? (The vowels are A, E, I, O and U. Arrangements that look identical "
        f"count once.)"
    )
    return question, number(count)


def _paths(width, height, via, blocked) -> int:
    """Count monotone paths that visit `via` and avoid `blocked`, tracking a visited flag."""
    table = {(0, 0, (0, 0) == via): 1}
    for x in range(width + 1):
        for y in range(height + 1):
            for seen in (False, True):
                ways = table.get((x, y, seen), 0)
                if not ways:
                    continue
                for nx, ny in ((x + 1, y), (x, y + 1)):
                    if nx > width or ny > height or (nx, ny) == blocked:
                        continue
                    key = (nx, ny, seen or (nx, ny) == via)
                    table[key] = table.get(key, 0) + ways
    return table.get((width, height, True), 0)


def m13(rng: LCG):
    width, height = rng.randint(7, 10), rng.randint(6, 9)
    via = (rng.randint(2, width - 3), rng.randint(2, height - 3))
    blocked = (rng.randint(1, width - 1), rng.randint(1, height - 1))
    if blocked == via:
        raise Retry
    count = _paths(width, height, via, blocked)
    unrestricted = math.comb(via[0] + via[1], via[0]) * math.comb(width - via[0] + height - via[1], width - via[0])
    if count == unrestricted or count == 0:
        raise Retry                              # the blocked point must actually matter
    question = (
        f"A robot starts at the point (0, 0) on a grid and must reach the point ({width}, {height}). "
        f"Each move takes it exactly one unit to the right or exactly one unit up. Its path must "
        f"pass through the point ({via[0]}, {via[1]}) and must not pass through the point "
        f"({blocked[0]}, {blocked[1]}). How many different paths can the robot take?"
    )
    return question, number(count)


def m14(rng: LCG):
    base_a, base_b = rng.choice([(7, 13), (3, 17), (11, 19), (13, 7), (17, 3)])
    exp_a, exp_b = rng.randint(211, 989), rng.randint(211, 989)
    answer = (pow(base_a, exp_a, 1000) + pow(base_b, exp_b, 1000)) % 1000
    assert answer == (base_a ** exp_a + base_b ** exp_b) % 1000
    question = (
        f"What is the remainder when {base_a}^{exp_a} + {base_b}^{exp_b} is divided by 1000? "
        f"(Here ^ means exponentiation.)"
    )
    return question, number(answer)


def m15(rng: LCG):
    digit_sum = rng.randint(14, 23)
    banned = rng.randint(3, 8)
    count = sum(1 for n in range(1000, 10000)
                if sum(map(int, str(n))) == digit_sum and str(banned) not in str(n))
    question = (
        f"How many integers from 1000 to 9999 inclusive have digits that add up to exactly "
        f"{digit_sum} and do not contain the digit {banned} anywhere?"
    )
    return question, number(count)


def m16(rng: LCG):
    red, green, blue = rng.randint(3, 7), rng.randint(3, 7), rng.randint(3, 7)
    if len({red, green, blue}) < 2:
        raise Retry
    marbles = "R" * red + "G" * green + "B" * blue
    draws = list(itertools.combinations(range(len(marbles)), 4))
    good = sum(1 for draw in draws if {marbles[i] for i in draw} == {"R", "G", "B"})
    probability = Fraction(good, len(draws))
    closed = (math.comb(red, 2) * green * blue + red * math.comb(green, 2) * blue
              + red * green * math.comb(blue, 2))
    assert closed == good
    question = (
        f"A bag contains {red} red, {green} green and {blue} blue marbles. Four marbles are drawn at "
        f"random without replacement. The probability that the four marbles include at least one "
        f"marble of each of the three colors can be written as p/q, where p and q are positive "
        f"integers with no common factor greater than 1. What is p + q?"
    )
    return question, number(probability.numerator + probability.denominator)


# ----------------------------------------------------------------------------- tier 4

def m17(rng: LCG):
    start = rng.randint(90, 160)
    removed = rng.randint(20, 45)
    hours = 10
    count = start
    for _ in range(hours):
        grown = count * 3 // 2
        nxt = grown - removed
        if nxt <= count:
            raise Retry
        count = nxt
    question = (
        f"A lab culture starts with {start} bacteria. Every hour, exactly two things happen, in "
        f"this order: first the number of bacteria increases by 50% (if that is not a whole number, "
        f"it is rounded down to a whole number), and then exactly {removed} bacteria are removed for "
        f"testing. How many bacteria are in the culture after {hours} hours?"
    )
    return question, number(count)


def m18(rng: LCG):
    period_h, period_m = rng.choice([(7, 25), (5, 35), (9, 50), (6, 45), (11, 20)])
    start_h, start_m = rng.randint(6, 11), rng.choice([10, 20, 40, 50])
    nth = rng.randint(120, 400)
    period = period_h * 60 + period_m
    total = start_h * 60 + start_m + (nth - 1) * period
    day = (total // 1440) % 7 + 1
    hour, minute = (total % 1440) // 60, total % 60
    # Independent check: step reading by reading.
    d, h, m = 1, start_h, start_m
    for _ in range(nth - 1):
        m += period_m
        h += period_h + m // 60
        m %= 60
        d = (d - 1 + h // 24) % 7 + 1
        h %= 24
    assert (d, h, m) == (day, hour, minute)
    question = (
        f"A sensor takes a reading every {period_h} hours {period_m} minutes. The 1st reading is "
        f"taken on a Monday at {start_h:02d}:{start_m:02d} (24-hour clock). Consider the {nth}th "
        f"reading. Let d be the day of the week on which it is taken, with Monday = 1, Tuesday = 2, "
        f"and so on up to Sunday = 7, and let h and m be the hour (0 to 23) and minute (0 to 59) "
        f"shown on a 24-hour clock at that moment. What is 10000*d + 100*h + m?"
    )
    return question, number(10000 * day + 100 * hour + minute)


def m19(rng: LCG):
    n = rng.randint(150, 400)
    base = rng.choice([12, 18, 20, 24, 45, 48])
    factors: dict[int, int] = {}
    rest, p = base, 2
    while rest > 1:
        while rest % p == 0:
            factors[p] = factors.get(p, 0) + 1
            rest //= p
        p += 1

    def legendre(prime: int) -> int:
        total, power = 0, prime
        while power <= n:
            total += n // power
            power *= prime
        return total

    answer = min(legendre(prime) // exponent for prime, exponent in factors.items())
    value, zeros = math.factorial(n), 0
    while value % base == 0:
        value //= base
        zeros += 1
    assert zeros == answer
    question = (
        f"When the number {n}! (the factorial of {n}) is written in base {base}, how many zeros "
        f"does it end with?"
    )
    return question, number(answer)


def m20(rng: LCG):
    people = rng.randint(43, 90)
    step = rng.randint(3, 7)
    circle = list(range(1, people + 1))
    index = 0
    while len(circle) > 1:
        index = (index + step - 1) % len(circle)
        circle.pop(index)
    survivor = 0
    for size in range(2, people + 1):
        survivor = (survivor + step) % size
    assert circle[0] == survivor + 1
    question = (
        f"{people} people stand in a circle, numbered 1 to {people} clockwise. Counting starts at "
        f"person 1 and goes clockwise: person 1 says \"1\", the next person still in the circle says "
        f"\"2\", and so on. Whoever says \"{step}\" leaves the circle, and the count starts again at "
        f"\"1\" with the next person clockwise who is still in the circle. (So the first person to "
        f"leave is person {step}.) This continues until one person remains. What is the number of "
        f"the last person remaining?"
    )
    return question, number(circle[0])


# ----------------------------------------------------------------------------- tier 5

def _bounded_ie(widths, total):
    """Count y in the box [0, w_1] x ... x [0, w_k] with sum `total`, by inclusion-exclusion."""
    k = len(widths)
    count = 0
    for mask in range(1 << k):
        shift, sign = 0, 1
        for i in range(k):
            if mask >> i & 1:
                shift += widths[i] + 1
                sign = -sign
        if total - shift >= 0:
            count += sign * math.comb(total - shift + k - 1, k - 1)
    return count


def m01(rng: LCG):
    lows = [rng.randint(0, 3) for _ in range(5)]
    highs = [rng.randint(6, 15) for _ in range(5)]
    total = rng.randint(25, 45)
    # A: inclusion-exclusion over the upper bounds of y_i = x_i - l_i
    spread = [hi - lo for lo, hi in zip(lows, highs)]
    shifted = total - sum(lows)
    count = _bounded_ie(spread, shifted) if shifted >= 0 else 0
    # B: dynamic programming over the variables, tracking the running sum
    ways = [1] + [0] * total
    for lo, hi in zip(lows, highs):
        nxt = [0] * (total + 1)
        for s, w in enumerate(ways):
            if w:
                for x in range(lo, hi + 1):
                    if s + x <= total:
                        nxt[s + x] += w
        ways = nxt
    assert count == ways[total], (count, ways[total])
    if count == 0:
        raise Retry
    bounds = "; ".join(f"{lo} <= x{i} <= {hi}" for i, (lo, hi) in enumerate(zip(lows, highs), start=1))
    question = (
        f"How many ordered 5-tuples of integers (x1, x2, x3, x4, x5) satisfy x1 + x2 + x3 + x4 + x5 = "
        f"{total} and, for each i, the inclusive bounds {bounds}? Two tuples are different if they differ "
        f"in at least one coordinate."
    )
    return question, number(count)


def m02(rng: LCG):
    sides = rng.choice([6, 8, 10])
    target = rng.randint(15, 30)
    # A: backward recursion for the expected number of further rolls from each running total
    expect = [Fraction(0)] * (target + sides)
    for t in range(target - 1, -1, -1):
        expect[t] = 1 + sum((expect[t + f] for f in range(1, sides + 1)), Fraction(0)) / sides
    mean = Fraction(expect[0])
    # B: forward distribution of the number of rolls T, summing k * P(T = k)
    alive = {0: Fraction(1)}
    mean_check = Fraction(0)
    for k in range(1, target + 1):
        moved = defaultdict(Fraction)
        for total, p in alive.items():
            for f in range(1, sides + 1):
                moved[total + f] += p / sides
        mean_check += k * sum(p for total, p in moved.items() if total >= target)
        alive = {total: p for total, p in moved.items() if total < target}
    assert mean == mean_check, (mean, mean_check)
    question = (
        f"A fair {sides}-sided die has faces numbered 1 through {sides}. It is rolled again and again, "
        f"and the running total is the sum of all rolls so far. Rolling stops as soon as the running "
        f"total is at least {target}; that final roll is counted. What is the expected number of rolls? "
        f"Write the answer as a fraction m/n in lowest terms and give the value of m + n."
    )
    return question, number(mean.numerator + mean.denominator)


def _cycle_restricted(n: int) -> int:
    """Permutations of n points with every cycle of length >= 3, by the cycle through element 1."""
    table = [1] + [0] * n
    for m in range(1, n + 1):
        table[m] = sum(math.comb(m - 1, k - 1) * math.factorial(k - 1) * table[m - k]
                       for k in range(3, m + 1))
    return table[n]


def _cycle_restricted_brute(n: int) -> int:
    count = 0
    for perm in itertools.permutations(range(n)):
        seen = [False] * n
        ok = True
        for start in range(n):
            if seen[start]:
                continue
            length, x = 0, start
            while not seen[x]:
                seen[x] = True
                x = perm[x]
                length += 1
            if length < 3:
                ok = False
                break
        count += ok
    return count


@lru_cache(maxsize=None)
def _cycle_table_verified() -> bool:
    for n in range(1, 9):
        assert _cycle_restricted(n) == _cycle_restricted_brute(n), n
    return True


def m03(rng: LCG):
    n = rng.randint(9, 12)
    _cycle_table_verified()
    count = _cycle_restricted(n)
    question = (
        f"How many permutations of the set {{1, 2, ..., {n}}} have no cycle of length 1 or 2? (A "
        f"permutation p of the set has cycles: start at any element x, apply p repeatedly to get "
        f"x, p(x), p(p(x)), ... until you return to x; the elements visited form one cycle. Fixed "
        f"points count as cycles of length 1.)"
    )
    return question, number(count)


_SMALL_PRIMES = [2, 3, 5, 7, 11, 13, 17, 19]


def m04(rng: LCG):
    count_primes = rng.choice([3, 4])
    pool = list(_SMALL_PRIMES)
    primes = []
    for _ in range(count_primes):
        p = rng.choice(pool)
        pool.remove(p)
        primes.append(p)
    exps = [rng.randint(1, 4) for _ in primes]
    n_value = math.prod(p ** e for p, e in zip(primes, exps))
    if n_value > 10 ** 9:
        raise Retry
    m = rng.randint(5, 12)
    r = rng.randint(0, m - 1)
    # A: enumerate the divisors from the prime factorization
    divs = [1]
    for p, e in zip(primes, exps):
        divs = [d * p ** j for d in divs for j in range(e + 1)]
    total = sum(d for d in divs if d % m == r)
    # B: trial division of every candidate up to sqrt(N)
    brute = 0
    for d in range(1, math.isqrt(n_value) + 1):
        if n_value % d == 0:
            for cand in {d, n_value // d}:
                if cand % m == r:
                    brute += cand
    assert total == brute, (total, brute)
    if total == 0:
        raise Retry
    question = (
        f"Let N = {n_value}. Find the sum of all positive divisors d of N such that d leaves remainder "
        f"{r} when divided by {m} (that is, d mod {m} = {r})."
    )
    return question, number(total)


@lru_cache(maxsize=None)
def _runs_dp(n: int, j: int, k: int) -> int:
    """Binary strings of length n with exactly j ones and no block of k consecutive ones."""
    dp = {(0, 0): 1}                    # (ones so far, length of the trailing run of ones) -> count
    for _ in range(n):
        nxt = defaultdict(int)
        for (ones, run), c in dp.items():
            nxt[(ones, 0)] += c
            if ones < j and run + 1 < k:
                nxt[(ones + 1, run + 1)] += c
        dp = nxt
    return sum(c for (ones, _), c in dp.items() if ones == j)


@lru_cache(maxsize=None)
def _runs_verified() -> bool:
    for k in (3, 4):
        for n in range(0, 15):
            tally = [0] * (n + 1)
            for bits in itertools.product("01", repeat=n):
                s = "".join(bits)
                if "1" * k not in s:
                    tally[s.count("1")] += 1
            for j in range(n + 1):
                assert _runs_dp(n, j, k) == tally[j], (n, j, k)
    return True


def m05(rng: LCG):
    n = rng.randint(20, 30)
    j = rng.randint(n // 3, n // 2)
    k = rng.choice([3, 4])
    _runs_verified()
    count = _runs_dp(n, j, k)
    if count == 0:
        raise Retry
    question = (
        f"How many binary strings (sequences of 0s and 1s) of length {n} contain exactly {j} ones and "
        f"do not contain {k} consecutive 1s anywhere? (That is, there is no block of {k} adjacent "
        f"positions that all hold a 1.)"
    )
    return question, number(count)


def _solve_linear(matrix, rhs):
    """Gaussian elimination over the rationals."""
    size = len(rhs)
    rows = [list(row) + [rhs[i]] for i, row in enumerate(matrix)]
    for col in range(size):
        pivot = next(r for r in range(col, size) if rows[r][col] != 0)
        rows[col], rows[pivot] = rows[pivot], rows[col]
        lead = rows[col][col]
        rows[col] = [v / lead for v in rows[col]]
        for r in range(size):
            if r != col and rows[r][col] != 0:
                factor = rows[r][col]
                rows[r] = [a - factor * b for a, b in zip(rows[r], rows[col])]
    return [rows[i][size] for i in range(size)]


def m06(rng: LCG):
    target = rng.randint(8, 15)
    start = rng.randint(2, target - 2)
    p = rng.choice([Fraction(2, 5), Fraction(3, 7), Fraction(4, 9), Fraction(3, 5)])
    q = 1 - p
    # A: closed form with r = q/p
    r = q / p
    closed = (r ** start - 1) / (r ** target - 1)
    # B: solve x_i = p x_{i+1} + q x_{i-1} (1 <= i <= T-1) with x_0 = 0, x_T = 1
    size = target - 1
    matrix = [[Fraction(0)] * size for _ in range(size)]
    rhs = [Fraction(0)] * size
    for i in range(1, target):
        row = i - 1
        matrix[row][row] += 1
        if i + 1 <= target - 1:
            matrix[row][i] -= p
        else:
            rhs[row] += p
        if i - 1 >= 1:
            matrix[row][i - 2] -= q
    solution = _solve_linear(matrix, rhs)
    assert solution[start - 1] == closed, (solution[start - 1], closed)
    question = (
        f"A gambler starts with ${start}. In each round the gambler wins $1 with probability "
        f"{p.numerator}/{p.denominator} and loses $1 with probability {q.numerator}/{q.denominator}, "
        f"independently of all other rounds. Play stops as soon as the gambler's fortune reaches $0 "
        f"or ${target}. What is the probability that play stops with the fortune at ${target}? Write "
        f"the answer as a fraction m/n in lowest terms and give the value of m + n."
    )
    return question, number(closed.numerator + closed.denominator)


def _digit_dp_no4_sum7(n: int) -> int:
    """Count x in [0, n] with no digit 4 and decimal digit sum divisible by 7."""
    ways = {(0, True): 1}               # (digit sum mod 7, still equal to the prefix of n) -> count
    for d in map(int, str(n)):
        nxt = defaultdict(int)
        for (s, tight), c in ways.items():
            top = d if tight else 9
            for x in range(top + 1):
                if x == 4:
                    continue
                nxt[((s + x) % 7, tight and x == top)] += c
        ways = nxt
    return sum(c for (s, _), c in ways.items() if s == 0)


def m07(rng: LCG):
    n = rng.randint(300000, 999999)
    count = _digit_dp_no4_sum7(n) - 1  # the digit DP also counts 0, which is not in 1..N
    brute = sum(1 for x in range(1, n + 1)
                if "4" not in str(x) and sum(map(int, str(x))) % 7 == 0)
    assert count == brute, (count, brute)
    question = (
        f"How many integers from 1 to {comma(n)} inclusive have a decimal digit sum that is divisible "
        f"by 7 and contain no digit 4 anywhere in their decimal representation?"
    )
    return question, number(count)


def _fill_column(row, occupied, outgoing, count, height, nxt):
    """Fill one column top-down; `occupied` marks cells already covered from the left."""
    if row == height:
        nxt[outgoing] += count
        return
    if occupied >> row & 1:
        _fill_column(row + 1, occupied, outgoing, count, height, nxt)
        return
    _fill_column(row + 1, occupied, outgoing | (1 << row), count, height, nxt)   # horizontal, into next column
    if row + 1 < height and not (occupied >> (row + 1) & 1):
        _fill_column(row + 2, occupied, outgoing, count, height, nxt)            # vertical pair


def _domino_transfer(n: int, height: int = 4) -> int:
    ways = {0: 1}
    for _ in range(n):
        nxt = defaultdict(int)
        for incoming, count in ways.items():
            _fill_column(0, incoming, 0, count, height, nxt)
        ways = nxt
    return ways.get(0, 0)


def _domino_backtrack(n: int, height: int = 4) -> int:
    full = (1 << (height * n)) - 1

    @lru_cache(maxsize=None)
    def go(filled: int) -> int:
        if filled == full:
            return 1
        idx = (~filled & (filled + 1)).bit_length() - 1   # first empty cell in row-major order
        row, col = divmod(idx, n)
        total = 0
        if col + 1 < n and not (filled >> (idx + 1) & 1):
            total += go(filled | (1 << idx) | (1 << (idx + 1)))
        if row + 1 < height and not (filled >> (idx + n) & 1):
            total += go(filled | (1 << idx) | (1 << (idx + n)))
        return total

    return go(0)


def m08(rng: LCG):
    n = rng.randint(8, 14)
    count = _domino_transfer(n)
    assert count == _domino_backtrack(n), (count, _domino_backtrack(n))
    question = (
        f"A rectangle has 4 rows and {n} columns of unit squares. In how many ways can it be covered "
        f"exactly, with no gaps and no overlaps, by 1-by-2 dominoes? (Each domino covers two "
        f"edge-adjacent squares and nothing may stick out past the rectangle. Two coverings are "
        f"different if some pair of squares is covered by a domino in one and not in the other.)"
    )
    return question, number(count)


def _legendre_valuation(m: int, p: int) -> int:
    total, power = 0, p
    while power <= m:
        total += m // power
        power *= p
    return total


def m09(rng: LCG):
    n = rng.randint(300, 900)
    modulus = rng.choice([1000, 9973, 99991])
    # A: direct computation
    answer = math.comb(2 * n, n) % modulus
    # B: C(2n, n) = product of p^(v_p((2n)!) - 2 v_p(n!)) over primes p <= 2n, reduced mod M
    result = 1
    for p in range(2, 2 * n + 1):
        if all(p % q for q in range(2, math.isqrt(p) + 1)):
            exponent = _legendre_valuation(2 * n, p) - 2 * _legendre_valuation(n, p)
            result = result * pow(p, exponent, modulus) % modulus
    assert result == answer, (result, answer)
    question = (
        f"What is the remainder when the binomial coefficient C({2 * n}, {n}) is divided by {modulus}? "
        f"(C(a, b) is the number of ways to choose b items from a items, equal to a! / (b! (a - b)!).)"
    )
    return question, number(answer)


def m10(rng: LCG):
    first = rng.randint(1950, 2000)
    last = first + rng.randint(30, 80)
    # A: the calendar library
    count_a = sum(1 for y in range(first, last + 1) for m in range(1, 13)
                  if datetime.date(y, m, 13).weekday() == 4)

    # B: Zeller's congruence (h = 0 is Saturday, so Friday is h = 6)
    def zeller_is_friday(year: int, month: int) -> bool:
        m, k = month, year
        if m < 3:
            m += 12
            k -= 1
        j, kk = divmod(k, 100)
        h = (13 + (13 * (m + 1)) // 5 + kk + kk // 4 + j // 4 + 5 * j) % 7
        return h == 6

    count_b = sum(1 for y in range(first, last + 1) for m in range(1, 13) if zeller_is_friday(y, m))
    assert count_a == count_b, (count_a, count_b)
    question = (
        f"Consider every calendar month from January {first} through December {last}, inclusive, in the "
        f"Gregorian calendar. How many of these months have their 13th day fall on a Friday?"
    )
    return question, number(count_a)


PROBLEMS = [
    (m01, 5, "bounded compositions"), (m02, 5, "dice expectation"), (m03, 5, "cycle-restricted permutations"),
    (m04, 5, "divisor residue sums"), (m05, 5, "runs-restricted binary strings"), (m06, 5, "gambler's ruin"),
    (m07, 5, "digit constraints"), (m08, 5, "domino tilings"), (m09, 5, "central binomial residue"),
    (m10, 5, "Friday the 13th"),
    (m11, 3, "inclusion-exclusion"), (m12, 3, "constrained arrangements"), (m13, 3, "lattice paths"),
    (m14, 3, "modular arithmetic"), (m15, 3, "digit counting"),
    (m16, 4, "probability"), (m17, 4, "iterated process"), (m18, 4, "clock arithmetic"),
    (m19, 4, "factorial valuations"), (m20, 4, "elimination game"),
]


def build() -> list[dict]:
    rows = []
    for index, (maker, tier, topic) in enumerate(PROBLEMS, start=1):
        rng = LCG(BASE_SEED * 1000 + index)
        for _ in range(100000):
            try:
                question, answer = maker(rng)
                break
            except Retry:
                continue
        else:
            raise RuntimeError(f"m{index:02d}: no clean instance found")
        rows.append({"key": f"m{index:02d}", "tier": tier, "topic": topic,
                     "question": question, "answer": answer})
    return rows


def render(rows: list[dict]) -> str:
    return "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="verify the shipped file instead of writing it")
    args = parser.parse_args(argv)
    text = render(build())
    if args.check:
        if OUT.read_text(encoding="utf-8") != text:
            print(f"{OUT} differs from the builder output", file=sys.stderr)
            return 1
        print(f"{OUT.name}: up to date")
        return 0
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {OUT} ({text.count(chr(10))} problems)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
