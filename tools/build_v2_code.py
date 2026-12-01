"""Deterministic builder for sixcat/data/v2_code.jsonl (challenge-v2 Code).

Twenty original function-level problems, written for this benchmark (no
HumanEval, LeetCode or other dataset text is copied). Each row has the same
shape as HumanEval so the existing guarded runner can execute it:

    task_id, entry_point, prompt, canonical_solution, test

For every problem this script:

  1. runs the reference solution against an independent brute-force / second
     implementation on a few hundred seeded random inputs,
  2. computes expected outputs for the hand-written and larger "performance"
     cases with the reference,
  3. emits a `check(candidate)` test made of literal asserts.

    python tools/build_v2_code.py            # rewrite the data file
    python tools/build_v2_code.py --check    # fail if the file differs
"""
from __future__ import annotations

import argparse
import doctest
import itertools
import json
import sys
import textwrap
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "sixcat" / "data" / "v2_code.jsonl"

PRELUDE = '''\
def _rng(seed):
    state = [seed]
    def nxt(bound):
        state[0] = (state[0] * 6364136223846793005 + 1442695040888963407) % 18446744073709551616
        return (state[0] >> 33) % bound
    return nxt


def _n(value):
    if isinstance(value, (list, tuple)):
        return [_n(item) for item in value]
    return value


def _digest(value):
    import hashlib
    return hashlib.sha256(repr(_n(value)).encode("utf-8")).hexdigest()[:20]
'''

_PRELUDE_NS: dict = {}
exec(PRELUDE, _PRELUDE_NS)
_rng, _n, _digest = _PRELUDE_NS["_rng"], _PRELUDE_NS["_n"], _PRELUDE_NS["_digest"]

PROBLEMS: list[dict] = []


def problem(**spec) -> None:
    spec["prompt"] = textwrap.dedent(spec["prompt"]).lstrip("\n")
    spec["solution"] = textwrap.dedent(spec["solution"]).lstrip("\n")
    spec.setdefault("perf", [])
    spec.setdefault("big", [])
    spec.setdefault("raises", [])
    PROBLEMS.append(spec)


# ----------------------------------------------------------------------------- 01

def _brute_evaluate(expr):
    class Swapped:
        def __init__(self, value):
            self.value = value

        def __add__(self, other):          # written '*' in the source expression
            return Swapped(self.value * other.value)

        def __mul__(self, other):          # written '+' in the source expression
            return Swapped(self.value + other.value)

    out, i = [], 0
    while i < len(expr):
        ch = expr[i]
        if ch.isdigit():
            j = i
            while j < len(expr) and expr[j].isdigit():
                j += 1
            out.append(f"S({int(expr[i:j])})")
            i = j
            continue
        out.append({"+": "*", "*": "+"}.get(ch, ch))
        i += 1
    return eval("".join(out), {"S": Swapped}).value


def _fuzz_evaluate(nxt):
    def build(depth):
        if depth == 0 or nxt(4) == 0:
            return str(nxt(12))
        parts = [build(depth - 1) for _ in range(2 + nxt(3))]
        text = parts[0]
        for part in parts[1:]:
            text += [" + ", "*", " * ", "+"][nxt(4)] + part
        return f"({text})" if nxt(2) else text
    return (build(3),)


problem(
    task_id="sixcat-v2/01", entry="evaluate",
    prompt='''
    def evaluate(expr: str) -> int:
        """Evaluate an arithmetic expression written in a language where addition
        binds TIGHTER than multiplication (the reverse of normal arithmetic).

        `expr` contains non-negative decimal integers, the operators '+' and '*',
        parentheses, and spaces (which are ignored). Parentheses group as usual.
        Both operators are left-associative. The expression is always well-formed.

        >>> evaluate("2 * 3 + 4")
        14
        >>> evaluate("2 + 3 * 4")
        20
        >>> evaluate("(2 * 3) + 4")
        10
        >>> evaluate("1 + 2 * 3 + 4 * 5")
        105
        """
    ''',
    solution='''
    def evaluate(expr: str) -> int:
        tokens = []
        i = 0
        while i < len(expr):
            ch = expr[i]
            if ch == " ":
                i += 1
            elif ch.isdigit():
                j = i
                while j < len(expr) and expr[j].isdigit():
                    j += 1
                tokens.append(int(expr[i:j]))
                i = j
            else:
                tokens.append(ch)
                i += 1
        pos = [0]

        def atom():
            token = tokens[pos[0]]
            pos[0] += 1
            if token == "(":
                value = product()
                pos[0] += 1
                return value
            return token

        def total():
            value = atom()
            while pos[0] < len(tokens) and tokens[pos[0]] == "+":
                pos[0] += 1
                value += atom()
            return value

        def product():
            value = total()
            while pos[0] < len(tokens) and tokens[pos[0]] == "*":
                pos[0] += 1
                value *= total()
            return value

        return product()
    ''',
    cases=[("2 * 3 + 4",), ("2 + 3 * 4",), ("(2 * 3) + 4",), ("1 + 2 * 3 + 4 * 5",), ("7",), ("  12  ",),
           ("((5))",), ("0 * 9 + 9",), ("10+20*30+40",), ("2*(3*4)+5*6",), ("(1+1)*(2+2)*(3+3)",),
           ("100 * 100 + 100 * 100",), ("3 + (4 * 5) + 6 * 2",), ("1*2*3*4+5",)],
    brute=_brute_evaluate, fuzz=_fuzz_evaluate,
)

# ----------------------------------------------------------------------------- 02


def _brute_ways(expr):
    values, ops = expr[0::2], expr[1::2]

    def all_values(lo, hi):
        if hi - lo == 1:
            return [values[lo] == "T"]
        out = []
        for k in range(lo + 1, hi):
            op = ops[k - 1]
            for left in all_values(lo, k):
                for right in all_values(k, hi):
                    if op == "&":
                        out.append(left and right)
                    elif op == "|":
                        out.append(left or right)
                    else:
                        out.append(left != right)
        return out

    return sum(all_values(0, len(values))) % 1_000_000_007


def _fuzz_ways(nxt):
    count = 1 + nxt(8)
    parts = []
    for i in range(count):
        parts.append("TF"[nxt(2)])
        if i < count - 1:
            parts.append("&|^"[nxt(3)])
    return ("".join(parts),)


problem(
    task_id="sixcat-v2/02", entry="ways_true",
    prompt='''
    def ways_true(expr: str) -> int:
        """Return the number of ways to fully parenthesize `expr` so that it
        evaluates to True, reported modulo 1000000007.

        `expr` has no spaces. It alternates operands and operators, starting and
        ending with an operand: each operand is 'T' or 'F' and each operator is
        '&' (and), '|' (or) or '^' (exclusive or). It has at most 150 operands.
        Two parenthesizations are different if they group the operands differently.

        >>> ways_true("T|F")
        1
        >>> ways_true("T&F")
        0
        >>> ways_true("F^T")
        1
        >>> ways_true("T&F|T")
        2
        >>> ways_true("T|T|F")
        2
        """
    ''',
    solution='''
    def ways_true(expr: str) -> int:
        MOD = 1_000_000_007
        values = expr[0::2]
        ops = expr[1::2]
        m = len(values)
        true = [[0] * m for _ in range(m)]
        false = [[0] * m for _ in range(m)]
        for i, ch in enumerate(values):
            if ch == "T":
                true[i][i] = 1
            else:
                false[i][i] = 1
        for length in range(2, m + 1):
            for i in range(m - length + 1):
                j = i + length - 1
                t_total = 0
                f_total = 0
                for k in range(i, j):
                    op = ops[k]
                    lt, lf = true[i][k], false[i][k]
                    rt, rf = true[k + 1][j], false[k + 1][j]
                    all_ways = (lt + lf) * (rt + rf)
                    if op == "&":
                        t = lt * rt
                    elif op == "|":
                        t = all_ways - lf * rf
                    else:
                        t = lt * rf + lf * rt
                    t_total += t
                    f_total += all_ways - t
                true[i][j] = t_total % MOD
                false[i][j] = f_total % MOD
        return true[0][m - 1] % MOD
    ''',
    cases=[("T",), ("F",), ("T|F",), ("F&T",), ("T^T",), ("T&T&T",), ("F|F|F",), ("T^F^T",), ("F^T^T",),
           ("T|F&T^F",), ("T&F|T&F|T",), ("T|T|T|T",), ("F^F^F^T",)],
    brute=_brute_ways,
    fuzz=_fuzz_ways,
    perf=['''
    nxt = _rng(5505)
    symbols = "".join("TF"[nxt(2)] for _ in range(150))
    ops = "".join("&|^"[nxt(3)] for _ in range(149))
    args = ("".join(symbols[i] + ops[i] for i in range(149)) + symbols[149],)
    '''],
)


# ----------------------------------------------------------------------------- 03


def _brute_lcs3(a, b, c):
    def is_sub(x, y):
        it = iter(y)
        return all(ch in it for ch in x)
    short = min((a, b, c), key=len)
    for size in range(len(short), -1, -1):
        for combo in itertools.combinations(range(len(short)), size):
            cand = "".join(short[i] for i in combo)
            if is_sub(cand, a) and is_sub(cand, b) and is_sub(cand, c):
                return size
    return 0


problem(
    task_id="sixcat-v2/03", entry="lcs3",
    prompt='''
    def lcs3(a: str, b: str, c: str) -> int:
        """Return the length of the longest string that is a subsequence of all
        three of `a`, `b` and `c`.

        A subsequence keeps characters in their original order but need not be
        contiguous. Each input is at most 60 characters long and may be empty.

        >>> lcs3("abcde", "ace", "aXcYe")
        3
        >>> lcs3("abc", "def", "ghi")
        0
        >>> lcs3("xyzzy", "zyxzy", "yzyzx")
        3
        """
    ''',
    solution='''
    def lcs3(a: str, b: str, c: str) -> int:
        la, lb, lc = len(a), len(b), len(c)
        prev = [[0] * (lc + 1) for _ in range(lb + 1)]
        for i in range(1, la + 1):
            cur = [[0] * (lc + 1) for _ in range(lb + 1)]
            ai = a[i - 1]
            for j in range(1, lb + 1):
                row, up, left = cur[j], prev[j], cur[j - 1]
                diag = prev[j - 1]
                match_ab = ai == b[j - 1]
                for k in range(1, lc + 1):
                    if match_ab and ai == c[k - 1]:
                        row[k] = diag[k - 1] + 1
                    else:
                        best = up[k]
                        if left[k] > best:
                            best = left[k]
                        if row[k - 1] > best:
                            best = row[k - 1]
                        row[k] = best
            prev = cur
        return prev[lb][lc]
    ''',
    cases=[("abcde", "ace", "aXcYe"), ("abc", "def", "ghi"), ("xyzzy", "zyxzy", "yzyzx"), ("", "a", "a"),
           ("aaaa", "aa", "aaa"), ("abcbdab", "bdcaba", "badacb"), ("same", "same", "same"),
           ("abcdefgh", "hgfedcba", "aabbccdd"), ("mississippi", "missouri", "misty isle")],
    big=[("the quick brown fox jumps over the lazy dog", "pack my box with five dozen liquor jugs",
          "how vexingly quick daft zebras jump")],
    brute=_brute_lcs3,
    fuzz=lambda nxt: tuple("".join("abc"[nxt(3)] for _ in range(nxt(9))) for _ in range(3)),
    perf=['''
    nxt = _rng(303)
    args = tuple("".join("abcd"[nxt(4)] for _ in range(60)) for _ in range(3))
    '''],
)

# ----------------------------------------------------------------------------- 04


def _brute_coupons(n, edges, src, dst, k):
    inf = float("inf")
    dist = [[inf] * n for _ in range(k + 1)]
    dist[0][src] = 0
    for _ in range(n * (k + 1) + 1):
        changed = False
        for used in range(k + 1):
            for u, v, w in edges:
                base = dist[used][u]
                if base == inf:
                    continue
                if base + w < dist[used][v]:
                    dist[used][v] = base + w
                    changed = True
                if used < k and base < dist[used + 1][v]:
                    dist[used + 1][v] = base
                    changed = True
        if not changed:
            break
    best = min(dist[used][dst] for used in range(k + 1))
    return -1 if best == inf else best


def _fuzz_coupons(nxt):
    n = 2 + nxt(6)
    edges = [(nxt(n), nxt(n), nxt(20)) for _ in range(nxt(14))]
    return (n, edges, nxt(n), nxt(n), nxt(3))


problem(
    task_id="sixcat-v2/04", entry="cheapest_route",
    prompt='''
    def cheapest_route(n: int, edges: list, src: int, dst: int, k: int) -> int:
        """Return the minimum total toll to travel from city `src` to city `dst`.

        Cities are numbered 0..n-1. `edges` is a list of one-way roads
        (u, v, toll) with integer toll >= 0; there may be several roads between
        the same pair of cities and roads from a city to itself. You hold `k`
        coupons (k >= 0); each coupon makes one road you drive along free, and
        you may use at most one coupon per road. Unused coupons are fine.

        Return -1 if `dst` cannot be reached from `src`. If src == dst the
        answer is 0. n is at most 2,000 and there are at most 10,000 roads.

        >>> cheapest_route(3, [(0, 1, 5), (1, 2, 7)], 0, 2, 0)
        12
        >>> cheapest_route(3, [(0, 1, 5), (1, 2, 7)], 0, 2, 1)
        5
        >>> cheapest_route(3, [(0, 1, 5), (1, 2, 7), (0, 2, 20)], 0, 2, 1)
        0
        >>> cheapest_route(2, [(1, 0, 3)], 0, 1, 5)
        -1
        """
    ''',
    solution='''
    import heapq


    def cheapest_route(n: int, edges: list, src: int, dst: int, k: int) -> int:
        graph = [[] for _ in range(n)]
        for u, v, toll in edges:
            graph[u].append((v, toll))
        inf = float("inf")
        best = [[inf] * (k + 1) for _ in range(n)]
        best[src][0] = 0
        heap = [(0, src, 0)]
        while heap:
            cost, node, used = heapq.heappop(heap)
            if cost > best[node][used]:
                continue
            if node == dst:
                return cost
            for nxt_node, toll in graph[node]:
                if cost + toll < best[nxt_node][used]:
                    best[nxt_node][used] = cost + toll
                    heapq.heappush(heap, (cost + toll, nxt_node, used))
                if used < k and cost < best[nxt_node][used + 1]:
                    best[nxt_node][used + 1] = cost
                    heapq.heappush(heap, (cost, nxt_node, used + 1))
        return -1
    ''',
    cases=[(3, [(0, 1, 5), (1, 2, 7)], 0, 2, 0), (3, [(0, 1, 5), (1, 2, 7)], 0, 2, 1),
           (3, [(0, 1, 5), (1, 2, 7), (0, 2, 20)], 0, 2, 1), (2, [(1, 0, 3)], 0, 1, 5), (1, [], 0, 0, 0),
           (4, [(0, 1, 1), (1, 2, 1), (2, 3, 1), (0, 3, 10)], 0, 3, 0),
           (4, [(0, 1, 9), (1, 2, 9), (2, 3, 9), (0, 3, 30)], 0, 3, 2),
           (5, [(0, 1, 4), (0, 1, 2), (1, 1, 0), (1, 4, 8), (0, 4, 11), (4, 0, 1)], 0, 4, 1),
           (3, [(0, 1, 0), (1, 2, 0)], 0, 2, 3), (4, [(0, 1, 2), (2, 3, 2)], 0, 3, 4)],
    brute=_brute_coupons, fuzz=_fuzz_coupons,
    perf=['''
    nxt = _rng(404)
    n = 2000
    edges = [(i, i + 1, 1 + nxt(50)) for i in range(n - 1)]
    edges += [(nxt(n), nxt(n), 1 + nxt(1000)) for _ in range(8000)]
    args = (n, edges, 0, n - 1, 3)
    '''],
)

# ----------------------------------------------------------------------------- 05


def _brute_islands(rows, cols, cells):
    land, out = set(), []
    for cell in cells:
        land.add(tuple(cell))
        seen, count = set(), 0
        for start in land:
            if start in seen:
                continue
            count += 1
            stack = [start]
            seen.add(start)
            while stack:
                r, c = stack.pop()
                for nb in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if nb in land and nb not in seen:
                        seen.add(nb)
                        stack.append(nb)
        out.append(count)
    return out


def _fuzz_islands(nxt):
    rows, cols = 1 + nxt(5), 1 + nxt(5)
    return (rows, cols, [(nxt(rows), nxt(cols)) for _ in range(nxt(18))])


problem(
    task_id="sixcat-v2/05", entry="islands_after_each",
    prompt='''
    def islands_after_each(rows: int, cols: int, cells: list) -> list:
        """A `rows` x `cols` grid starts as all water. The (row, col) positions in
        `cells` are turned into land one at a time, in order. Return a list with
        the number of islands after each step.

        An island is a maximal group of land cells connected horizontally or
        vertically (not diagonally). A position may appear more than once in
        `cells`; turning land into land changes nothing, but that step still
        gets an entry in the result. There can be up to 100,000 steps, so
        recounting the whole grid after every step is too slow.

        >>> islands_after_each(3, 3, [(0, 0), (0, 1), (1, 2), (2, 1), (1, 1)])
        [1, 1, 2, 3, 1]
        >>> islands_after_each(1, 4, [(0, 0), (0, 2), (0, 0), (0, 1)])
        [1, 2, 2, 1]
        """
    ''',
    solution='''
    def islands_after_each(rows: int, cols: int, cells: list) -> list:
        parent = {}

        def find(x):
            root = x
            while parent[root] != root:
                root = parent[root]
            while parent[x] != root:
                parent[x], x = root, parent[x]
            return root

        count = 0
        result = []
        for r, c in cells:
            key = r * cols + c
            if key not in parent:
                parent[key] = key
                count += 1
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < rows and 0 <= nc < cols:
                        other = nr * cols + nc
                        if other in parent:
                            a, b = find(key), find(other)
                            if a != b:
                                parent[a] = b
                                count -= 1
            result.append(count)
        return result
    ''',
    cases=[(3, 3, [(0, 0), (0, 1), (1, 2), (2, 1), (1, 1)]), (1, 4, [(0, 0), (0, 2), (0, 0), (0, 1)]),
           (2, 2, []), (1, 1, [(0, 0), (0, 0)]), (3, 3, [(1, 1), (0, 0), (2, 2), (0, 2), (2, 0)]),
           (2, 5, [(0, 0), (1, 4), (0, 4), (0, 2), (0, 1), (0, 3)]),
           (4, 4, [(r, c) for r in range(4) for c in range(4) if (r + c) % 2 == 0] + [(1, 0), (2, 3)])],
    brute=_brute_islands, fuzz=_fuzz_islands,
    perf=['''
    nxt = _rng(505)
    args = (300, 300, [(nxt(300), nxt(300)) for _ in range(100000)])
    '''],
)

# ----------------------------------------------------------------------------- 06

def _brute_pal(s):
    found = set()
    for mask in range(1, 1 << len(s)):
        piece = "".join(s[i] for i in range(len(s)) if mask >> i & 1)
        if piece == piece[::-1]:
            found.add(piece)
    return len(found) % 1_000_000_007


problem(
    task_id="sixcat-v2/06", entry="count_pal_subseq",
    prompt='''
    def count_pal_subseq(s: str) -> int:
        """Return how many DISTINCT non-empty palindromic subsequences the string
        `s` has, reported modulo 1000000007.

        A subsequence keeps the characters of `s` in their original order but need
        not be contiguous. Two subsequences count as the same if they spell the same
        string. `s` contains only the letters 'a', 'b', 'c' and 'd' and has at most
        1000 characters. It may be empty, in which case the answer is 0.

        >>> count_pal_subseq("aa")
        2
        >>> count_pal_subseq("aba")
        4
        >>> count_pal_subseq("aabb")
        4
        >>> count_pal_subseq("aaaa")
        4
        >>> count_pal_subseq("")
        0
        """
    ''',
    solution='''
    def count_pal_subseq(s: str) -> int:
        MOD = 1_000_000_007
        n = len(s)
        if n == 0:
            return 0
        alphabet = sorted(set(s))
        index = {ch: k for k, ch in enumerate(alphabet)}
        codes = [index[ch] for ch in s]
        sigma = len(alphabet)
        rows = [None] * (n + 1)
        first = [n] * sigma
        for i in range(n - 1, -1, -1):
            first[codes[i]] = i
            row = [0] * n
            last = [-1] * sigma
            for j in range(i, n):
                last[codes[j]] = j
                total = 0
                for c in range(sigma):
                    l = first[c]
                    if l > j:
                        continue
                    r = last[c]
                    if l == r:
                        total += 1
                    elif l + 1 < r:
                        total += 2 + rows[l + 1][r - 1]
                    else:
                        total += 2
                row[j] = total % MOD
            rows[i] = row
        return rows[0][n - 1]
    ''',
    cases=[("",), ("a",), ("aa",), ("ab",), ("aba",), ("abcd",), ("aaaa",), ("abab",), ("abcba",),
           ("dcbaabcd",), ("aabbccdd",)],
    brute=_brute_pal,
    fuzz=lambda nxt: ("".join("abcd"[nxt(4)] for _ in range(nxt(12))),),
    perf=['''
    nxt = _rng(9101)
    args = ("".join("abcd"[nxt(4)] for _ in range(1000)),)
    ''', '''
    args = ("ab" * 500,)
    '''],
)

# ----------------------------------------------------------------------------- 07


def _brute_subtract(a, b):
    points = set()
    for s, e in a:
        points.update(range(s, e))
    for s, e in b:
        points.difference_update(range(s, e))
    out = []
    for x in sorted(points):
        if out and out[-1][1] == x:
            out[-1][1] = x + 1
        else:
            out.append([x, x + 1])
    return out


def _fuzz_subtract(nxt):
    def group():
        return [(nxt(24) - 4, nxt(24) - 4) for _ in range(nxt(6))]
    return (group(), group())


problem(
    task_id="sixcat-v2/07", entry="subtract_intervals",
    prompt='''
    def subtract_intervals(a: list, b: list) -> list:
        """`a` and `b` are lists of integer intervals (start, end) that are
        half-open: an interval covers every real x with start <= x < end.
        Intervals within a list may be unsorted, may overlap and may touch.
        An interval with start >= end is empty and must be ignored.

        Return the set of points covered by at least one interval of `a` and by
        no interval of `b`, as a list of (start, end) half-open intervals that
        is sorted by start, pairwise disjoint, and maximal (no two result
        intervals overlap or touch, and none is empty).

        >>> subtract_intervals([(0, 10)], [(3, 5)])
        [(0, 3), (5, 10)]
        >>> subtract_intervals([(0, 4), (4, 8)], [(8, 9)])
        [(0, 8)]
        >>> subtract_intervals([(5, 9), (1, 3)], [(0, 2), (6, 7), (8, 20)])
        [(2, 3), (5, 6), (7, 8)]
        >>> subtract_intervals([(1, 2)], [(0, 5)])
        []
        """
    ''',
    solution='''
    def subtract_intervals(a: list, b: list) -> list:
        def merge(items):
            merged = []
            for start, end in sorted((s, e) for s, e in items if s < e):
                if merged and start <= merged[-1][1]:
                    if end > merged[-1][1]:
                        merged[-1][1] = end
                else:
                    merged.append([start, end])
            return merged

        keep, cut = merge(a), merge(b)
        result = []
        j = 0
        for start, end in keep:
            cursor = start
            while j < len(cut) and cut[j][1] <= cursor:
                j += 1
            i = j
            while i < len(cut) and cut[i][0] < end:
                if cut[i][0] > cursor:
                    result.append((cursor, cut[i][0]))
                if cut[i][1] > cursor:
                    cursor = cut[i][1]
                i += 1
            if cursor < end:
                result.append((cursor, end))
        return result
    ''',
    cases=[([(0, 10)], [(3, 5)]), ([(0, 4), (4, 8)], [(8, 9)]), ([(5, 9), (1, 3)], [(0, 2), (6, 7), (8, 20)]),
           ([(1, 2)], [(0, 5)]), ([], [(0, 1)]), ([(0, 5)], []), ([(3, 3), (7, 2)], [(0, 9)]),
           ([(0, 100)], [(10, 20), (15, 30), (30, 31), (99, 100), (-5, 1)]),
           ([(-10, -5), (-7, 0), (2, 4)], [(-6, -6), (-1, 3)]), ([(0, 2), (2, 4), (6, 8)], [(4, 6)]),
           ([(0, 10), (20, 30)], [(5, 25)]), ([(0, 3)], [(0, 3)])],
    brute=_brute_subtract, fuzz=_fuzz_subtract,
    perf=['''
    nxt = _rng(707)
    a = [(s, s + 1 + nxt(40)) for s in (nxt(4000000) for _ in range(60000))]
    b = [(s, s + 1 + nxt(25)) for s in (nxt(4000000) for _ in range(60000))]
    args = (a, b)
    '''],
)

# ----------------------------------------------------------------------------- 08


def _brute_digit(p, q, n):
    remainder, digit = p % q, 0
    for _ in range(n):
        remainder *= 10
        digit, remainder = divmod(remainder, q)
    return digit


problem(
    task_id="sixcat-v2/08", entry="nth_decimal_digit",
    prompt='''
    def nth_decimal_digit(p: int, q: int, n: int) -> int:
        """Return the n-th digit after the decimal point in the decimal expansion
        of the fraction p/q, where 1 <= p < q and n >= 1 (n = 1 is the first
        digit after the point). Terminating expansions continue with zeros.

        q can be as large as 10**9 and n as large as 10**18, so the digits
        cannot be generated one by one.

        >>> nth_decimal_digit(1, 7, 1)
        1
        >>> nth_decimal_digit(1, 7, 6)
        7
        >>> nth_decimal_digit(1, 4, 5)
        0
        >>> nth_decimal_digit(22, 23, 100)
        0
        """
    ''',
    solution='''
    def nth_decimal_digit(p: int, q: int, n: int) -> int:
        remainder = (p % q) * pow(10, n - 1, q) % q
        return remainder * 10 // q
    ''',
    cases=[(1, 7, 1), (1, 7, 6), (1, 4, 5), (22, 23, 100), (1, 3, 999), (1, 2, 1), (1, 2, 2), (5, 8, 3),
           (1, 97, 96), (1, 97, 97), (355, 452, 12), (1, 1000000007, 1), (999999999, 1000000000, 9),
           (999999999, 1000000000, 10)],
    big=[(123456789, 987654321, 10 ** 18), (1, 7, 10 ** 18), (314159, 999983, 123456789012345678),
         (2, 3, 10 ** 17 + 3)],
    brute=_brute_digit,
    fuzz=lambda nxt: (lambda q: (1 + nxt(q - 1), q, 1 + nxt(60)))(2 + nxt(500)),
)

# ----------------------------------------------------------------------------- 09


def _brute_k_intervals(intervals, m):
    import itertools
    best = 0
    for mask in range(1 << len(intervals)):
        chosen = [intervals[i] for i in range(len(intervals)) if mask >> i & 1]
        if len(chosen) > m:
            continue
        if any(a[0] < b[1] and b[0] < a[1] for a, b in itertools.combinations(chosen, 2)):
            continue
        best = max(best, sum(item[2] for item in chosen))
    return best


def _fuzz_k_intervals(nxt):
    items = []
    for _ in range(nxt(10)):
        start = nxt(20)
        items.append((start, start + 1 + nxt(8), nxt(26) - 5))
    return (items, nxt(4))


problem(
    task_id="sixcat-v2/09", entry="best_k_intervals",
    prompt='''
    def best_k_intervals(intervals: list, m: int) -> int:
        """Return the largest total weight of at most `m` of the given intervals
        that are pairwise non-overlapping.

        `intervals` is a list of (start, end, weight) tuples of integers with
        start < end. An interval covers the half-open range [start, end), so two
        intervals that only touch (one ends exactly where the other starts) do not
        overlap. Weights are integers and may be negative, so it can be better to
        use fewer than `m` intervals. Choosing none gives 0. `m` is a non-negative
        integer. There can be up to 3,000 intervals and m is at most 40.

        >>> best_k_intervals([(1, 4, 5), (2, 6, 9), (4, 7, 6)], 1)
        9
        >>> best_k_intervals([(1, 4, 5), (2, 6, 9), (4, 7, 6)], 2)
        11
        >>> best_k_intervals([(0, 3, -2), (3, 5, 4)], 2)
        4
        >>> best_k_intervals([(0, 2, 7), (1, 3, 8)], 0)
        0
        """
    ''',
    solution='''
    def best_k_intervals(intervals: list, m: int) -> int:
        import bisect
        ordered = sorted(intervals, key=lambda item: item[1])
        ends = [item[1] for item in ordered]
        n = len(ordered)
        best = [[0] * (m + 1) for _ in range(n + 1)]
        for index, (start, end, weight) in enumerate(ordered):
            fits = bisect.bisect_right(ends, start, 0, index)
            prev_row, before, row = best[index], best[fits], best[index + 1]
            for t in range(1, m + 1):
                take = before[t - 1] + weight
                row[t] = take if take > prev_row[t] else prev_row[t]
        return best[n][m]
    ''',
    cases=[([], 3), ([(0, 5, 10)], 0), ([(0, 5, -4)], 2), ([(0, 2, 1), (2, 4, 1), (4, 6, 1)], 2),
           ([(0, 10, 3), (1, 2, 2), (3, 4, 2), (5, 6, 2)], 1), ([(0, 10, 3), (1, 2, 2), (3, 4, 2), (5, 6, 2)], 3),
           ([(0, 3, 4), (1, 4, 5), (2, 5, 6), (3, 6, 7)], 2), ([(-5, -1, 2), (-2, 0, 9)], 4),
           ([(7, 9, -1), (0, 3, -2), (3, 4, -3)], 5)],
    brute=_brute_k_intervals,
    fuzz=_fuzz_k_intervals,
    perf=['''
    nxt = _rng(3303)
    items = []
    for _ in range(3000):
        start = nxt(1000000)
        items.append((start, start + 1 + nxt(5000), nxt(521) - 70))
    args = (items, 40)
    '''],
)

# ----------------------------------------------------------------------------- 10


def _brute_count_sum(nums, lo, hi):
    count = 0
    for i in range(len(nums)):
        total = 0
        for j in range(i, len(nums)):
            total += nums[j]
            if lo <= total <= hi:
                count += 1
    return count


def _fuzz_count_sum(nxt):
    nums = [nxt(13) - 6 for _ in range(nxt(26))]
    lo = nxt(21) - 10
    return (nums, lo, lo + nxt(12))


problem(
    task_id="sixcat-v2/10", entry="count_sum_in_range",
    prompt='''
    def count_sum_in_range(nums: list, lo: int, hi: int) -> int:
        """Return the number of non-empty contiguous subarrays of `nums` whose sum
        s satisfies lo <= s <= hi.

        `nums` holds integers and may contain negative values; it can be empty, in
        which case the answer is 0. `lo` and `hi` are integers with lo <= hi. The
        list can hold up to 100,000 values, so checking every subarray is too slow.

        >>> count_sum_in_range([1, -1, 2], 0, 1)
        3
        >>> count_sum_in_range([2, 2, 2], 4, 4)
        2
        >>> count_sum_in_range([], 0, 5)
        0
        >>> count_sum_in_range([-3, 4, -1], -2, 2)
        3
        """
    ''',
    solution='''
    def count_sum_in_range(nums: list, lo: int, hi: int) -> int:
        from bisect import bisect_left, bisect_right
        from itertools import repeat

        prefix = [0]
        for value in nums:
            prefix.append(prefix[-1] + value)
        total = 0

        def sorted_part(a, b):
            # Returns the sorted prefix sums with indices in [a, b) and counts the
            # pairs i < j, i in [a, mid) and j in [mid, b), with lo <= P[j] - P[i] <= hi.
            nonlocal total
            if b - a == 1:
                return [prefix[a]]
            mid = (a + b) // 2
            left = sorted_part(a, mid)
            right = sorted_part(mid, b)
            high = sum(map(bisect_right, repeat(left), [y - lo for y in right]))
            low = sum(map(bisect_left, repeat(left), [y - hi for y in right]))
            total += high - low
            return sorted(left + right)

        sorted_part(0, len(prefix))
        return total
    ''',
    cases=[([], 0, 0), ([5], 5, 5), ([5], 6, 9), ([1, -1, 2], 0, 1), ([2, 2, 2], 4, 4), ([0, 0, 0], 0, 0),
           ([-3, 4, -1], -2, 2), ([1, 2, 3, 4, 5], 3, 9), ([-1, -2, -3], -100, -1), ([7, -7, 7, -7], -7, 0)],
    brute=_brute_count_sum,
    fuzz=_fuzz_count_sum,
    perf=['''
    nxt = _rng(4404)
    args = ([nxt(2001) - 1000 for _ in range(100000)], -20000, 20000)
    '''],
)

# ----------------------------------------------------------------------------- 11


def _brute_lfu(capacity, ops):
    store, clock, out = {}, 0, []
    for op in ops:
        clock += 1
        if op[0] == "get":
            key = op[1]
            if key in store:
                value, freq, _ = store[key]
                store[key] = (value, freq + 1, clock)
                out.append(value)
            else:
                out.append(-1)
        else:
            _, key, value = op
            if capacity == 0:
                continue
            if key in store:
                store[key] = (value, store[key][1] + 1, clock)
                continue
            if len(store) == capacity:
                victim = min(store, key=lambda k: (store[k][1], store[k][2]))
                del store[victim]
            store[key] = (value, 1, clock)
    return out


def _fuzz_lfu(nxt):
    ops = []
    for _ in range(nxt(40)):
        if nxt(2):
            ops.append(("put", nxt(6), nxt(100)))
        else:
            ops.append(("get", nxt(6)))
    return (nxt(4), ops)


problem(
    task_id="sixcat-v2/11", entry="lfu_trace",
    prompt='''
    def lfu_trace(capacity: int, ops: list) -> list:
        """Simulate a least-frequently-used cache holding at most `capacity`
        keys (capacity >= 0) and return the results of all "get" operations,
        in order.

        Each element of `ops` is ("get", key) or ("put", key, value); keys and
        values are non-negative integers.

        * get: if the key is present, the result is its value and the key's use
          count increases by 1; otherwise the result is -1.
        * put, key present: the value is replaced and the use count increases by 1.
        * put, key absent: if capacity is 0 nothing happens. Otherwise, if the
          cache is full, first evict the key with the smallest use count; among
          keys tied for the smallest count, evict the one whose most recent use
          (a successful get, or any put of that key) is oldest. Then insert the
          key with use count 1.

        >>> lfu_trace(2, [("put", 1, 10), ("put", 2, 20), ("get", 1), ("put", 3, 30), ("get", 2), ("get", 3)])
        [10, -1, 30]
        >>> lfu_trace(0, [("put", 1, 1), ("get", 1)])
        [-1]
        >>> lfu_trace(1, [("put", 5, 1), ("put", 5, 2), ("get", 5), ("put", 6, 3), ("get", 5), ("get", 6)])
        [2, -1, 3]
        """
    ''',
    solution='''
    from collections import OrderedDict


    def lfu_trace(capacity: int, ops: list) -> list:
        values, counts, buckets = {}, {}, {}
        lowest = [0]
        out = []

        def touch(key):
            count = counts[key]
            del buckets[count][key]
            if not buckets[count]:
                del buckets[count]
                if lowest[0] == count:
                    lowest[0] = count + 1
            counts[key] = count + 1
            buckets.setdefault(count + 1, OrderedDict())[key] = None

        for op in ops:
            if op[0] == "get":
                key = op[1]
                if key in values:
                    out.append(values[key])
                    touch(key)
                else:
                    out.append(-1)
                continue
            key, value = op[1], op[2]
            if capacity == 0:
                continue
            if key in values:
                values[key] = value
                touch(key)
                continue
            if len(values) == capacity:
                victim, _ = buckets[lowest[0]].popitem(last=False)
                if not buckets[lowest[0]]:
                    del buckets[lowest[0]]
                del values[victim]
                del counts[victim]
            values[key] = value
            counts[key] = 1
            buckets.setdefault(1, OrderedDict())[key] = None
            lowest[0] = 1
        return out
    ''',
    cases=[(2, [("put", 1, 10), ("put", 2, 20), ("get", 1), ("put", 3, 30), ("get", 2), ("get", 3)]),
           (0, [("put", 1, 1), ("get", 1)]),
           (1, [("put", 5, 1), ("put", 5, 2), ("get", 5), ("put", 6, 3), ("get", 5), ("get", 6)]),
           (2, [("get", 9)]), (3, []),
           (2, [("put", 1, 1), ("put", 2, 2), ("get", 2), ("get", 1), ("put", 3, 3), ("get", 1), ("get", 2), ("get", 3)]),
           (3, [("put", 1, 1), ("put", 2, 2), ("put", 3, 3), ("put", 2, 22), ("get", 1), ("put", 4, 4),
                ("get", 3), ("get", 4), ("get", 2), ("put", 5, 5), ("get", 1), ("get", 4), ("get", 5)]),
           (2, [("put", 3, 1), ("put", 2, 1), ("put", 2, 2), ("put", 4, 4), ("get", 2), ("get", 3), ("get", 4),
                ("put", 5, 5), ("get", 4), ("get", 2), ("get", 5)])],
    brute=_brute_lfu, fuzz=_fuzz_lfu,
    perf=['''
    nxt = _rng(1111)
    ops = []
    for _ in range(60000):
        if nxt(3):
            ops.append(("get", nxt(600)))
        else:
            ops.append(("put", nxt(600), nxt(1000)))
    args = (200, ops)
    '''],
)

# ----------------------------------------------------------------------------- 12


def _brute_kth_pair(nums, k):
    diffs = sorted(abs(nums[i] - nums[j]) for i in range(len(nums)) for j in range(i + 1, len(nums)))
    return diffs[k - 1]


def _fuzz_kth_pair(nxt):
    n = 2 + nxt(11)
    nums = [nxt(41) - 20 for _ in range(n)]
    return (nums, 1 + nxt(n * (n - 1) // 2))


problem(
    task_id="sixcat-v2/12", entry="kth_pair_distance",
    prompt='''
    def kth_pair_distance(nums: list, k: int) -> int:
        """Return the k-th smallest value of |nums[i] - nums[j]| over all pairs of
        positions i < j, counting equal distances separately (k is 1-indexed).

        `nums` holds at least two integers, which may repeat and may be negative,
        with absolute values at most 10**6. 1 <= k <= n(n-1)/2 where n = len(nums).
        There can be up to 100,000 values, so listing every pair is too slow.

        >>> kth_pair_distance([1, 3, 6], 2)
        3
        >>> kth_pair_distance([4, 4, 9], 3)
        5
        >>> kth_pair_distance([10, -10, 0, 5], 4)
        10
        >>> kth_pair_distance([7, 7], 1)
        0
        """
    ''',
    solution='''
    def kth_pair_distance(nums: list, k: int) -> int:
        from bisect import bisect_right
        from itertools import repeat
        arr = sorted(nums)
        n = len(arr)

        def pairs_within(d):
            return sum(map(bisect_right, repeat(arr), [x + d for x in arr])) - n * (n + 1) // 2

        lo, hi = 0, arr[-1] - arr[0]
        while lo < hi:
            mid = (lo + hi) // 2
            if pairs_within(mid) >= k:
                hi = mid
            else:
                lo = mid + 1
        return lo
    ''',
    cases=[([1, 3], 1), ([1, 3, 6], 1), ([1, 3, 6], 2), ([1, 3, 6], 3), ([0, 0, 0, 0], 6), ([5, -5], 1),
           ([10, -10, 0, 5], 4), ([1, 2, 4, 8, 16], 7), ([-1000000, 1000000, 0], 2),
           ([3, 3, 3, 9, 9], 10)],
    brute=_brute_kth_pair,
    fuzz=_fuzz_kth_pair,
    perf=['''
    nxt = _rng(7707)
    nums = [nxt(2000001) - 1000000 for _ in range(100000)]
    args = (nums, 1 + nxt(100000 * 99999 // 2))
    '''],
)

# ----------------------------------------------------------------------------- 13


def _brute_expand(s):
    import re
    inner = re.compile(r"(\d+)\[([a-z]*)\]|<([a-z]*)>")
    while True:
        match = inner.search(s)
        if not match:
            return s
        if match.group(1) is not None:
            piece = match.group(2) * int(match.group(1))
        else:
            piece = match.group(3)[::-1]
        s = s[:match.start()] + piece + s[match.end():]


def _fuzz_expand(nxt):
    def build(depth):
        parts = []
        for _ in range(1 + nxt(3)):
            kind = nxt(4) if depth else 0
            if kind <= 1:
                parts.append("".join("abcde"[nxt(5)] for _ in range(nxt(3))))
            elif kind == 2:
                parts.append(f"{1 + nxt(3)}[{build(depth - 1)}]")
            else:
                parts.append(f"<{build(depth - 1)}>")
        return "".join(parts)
    return (build(3),)


problem(
    task_id="sixcat-v2/13", entry="expand",
    prompt='''
    def expand(s: str) -> str:
        """Expand a compressed string and return the result.

        `s` is built from three kinds of pieces, which may be nested to any
        depth and concatenated freely:
        * lowercase letters a-z, which stand for themselves;
        * k[...], where k is a positive decimal integer (possibly several
          digits): the fully expanded content of the brackets repeated k times;
        * <...>: the fully expanded content of the angle brackets, reversed.

        `s` is always well-formed. Empty brackets are allowed.

        >>> expand("3[ab]")
        'ababab'
        >>> expand("2[ab]<cd>")
        'ababdc'
        >>> expand("<a2[bc]>")
        'cbcba'
        >>> expand("2[x<3[yz]q>]")
        'xqzyzyzyxqzyzyzy'
        """
    ''',
    solution='''
    def expand(s: str) -> str:
        stack = [[]]
        modes = []
        number = ""
        for ch in s:
            if ch.isdigit():
                number += ch
            elif ch == "[":
                modes.append(int(number))
                number = ""
                stack.append([])
            elif ch == "<":
                modes.append(None)
                stack.append([])
            elif ch == "]":
                piece = "".join(stack.pop()) * modes.pop()
                stack[-1].append(piece)
            elif ch == ">":
                modes.pop()
                piece = "".join(stack.pop())[::-1]
                stack[-1].append(piece)
            else:
                stack[-1].append(ch)
        return "".join(stack[0])
    ''',
    cases=[("3[ab]",), ("2[ab]<cd>",), ("<a2[bc]>",), ("2[x<3[yz]q>]",), ("",), ("abc",), ("<>",), ("5[]",),
           ("12[a]",), ("<<abc>>",), ("2[<ab>3[c]]d",), ("<2[ab<cd>]e>",), ("1[1[1[z]]]",),
           ("a2[b2[c2[d<ef>]]]g",), ("<a<b<c<d>>>>",), ("10[<xy>]2[z]",)],
    brute=_brute_expand, fuzz=_fuzz_expand,
)

# ----------------------------------------------------------------------------- 14


def _brute_adjacent(s, t):
    from collections import deque
    if s == t:
        return 0
    dist = {s: 0}
    queue = deque([s])
    while queue:
        cur = queue.popleft()
        for i in range(len(cur) - 1):
            swapped = cur[:i] + cur[i + 1] + cur[i] + cur[i + 2:]
            if swapped not in dist:
                dist[swapped] = dist[cur] + 1
                if swapped == t:
                    return dist[swapped]
                queue.append(swapped)
    return -1


def _fuzz_adjacent(nxt):
    letters = ["abc"[nxt(3)] for _ in range(nxt(8))]
    shuffled = list(letters)
    for i in range(len(shuffled) - 1, 0, -1):
        j = nxt(i + 1)
        shuffled[i], shuffled[j] = shuffled[j], shuffled[i]
    return ("".join(letters), "".join(shuffled))


problem(
    task_id="sixcat-v2/14", entry="min_adjacent_swaps",
    prompt='''
    def min_adjacent_swaps(s: str, t: str) -> int:
        """Return the fewest swaps of two ADJACENT characters needed to turn `s`
        into `t`.

        `s` and `t` are anagrams of each other: they contain the same lowercase
        letters with the same multiplicities, and letters may repeat. Each swap
        exchanges the characters at two neighbouring positions. The string can be
        up to 100,000 characters long, so simulating swaps one at a time is too slow.

        >>> min_adjacent_swaps("abc", "cba")
        3
        >>> min_adjacent_swaps("aabb", "bbaa")
        4
        >>> min_adjacent_swaps("abcab", "bbaac")
        5
        >>> min_adjacent_swaps("ab", "ab")
        0
        """
    ''',
    solution='''
    def min_adjacent_swaps(s: str, t: str) -> int:
        positions = {}
        for index, ch in enumerate(t):
            positions.setdefault(ch, []).append(index)
        cursor = {}
        perm = []
        for ch in s:
            k = cursor.get(ch, 0)
            cursor[ch] = k + 1
            perm.append(positions[ch][k])
        n = len(perm)
        tree = [0] * (n + 1)
        inversions = 0
        for seen, value in enumerate(perm):
            x = value + 1
            count = 0
            while x > 0:
                count += tree[x]
                x -= x & -x
            inversions += seen - count
            x = value + 1
            while x <= n:
                tree[x] += 1
                x += x & -x
        return inversions
    ''',
    cases=[("", ""), ("a", "a"), ("ab", "ba"), ("abc", "cba"), ("aabb", "bbaa"), ("abcab", "bbaac"),
           ("aaaa", "aaaa"), ("abcd", "dcba"), ("aabbcc", "ccbbaa"), ("cabbaa", "aabbac")],
    brute=_brute_adjacent,
    fuzz=_fuzz_adjacent,
    perf=['''
    nxt = _rng(6606)
    s = ["abcd"[nxt(4)] for _ in range(100000)]
    t = list(s)
    for i in range(len(t) - 1, 0, -1):
        j = nxt(i + 1)
        t[i], t[j] = t[j], t[i]
    args = ("".join(s), "".join(t))
    '''],
)

# ----------------------------------------------------------------------------- 15


def _brute_min_window(s, t):
    from collections import Counter
    need = Counter(t)
    for width in range(1, len(s) + 1):
        for start in range(len(s) - width + 1):
            piece = s[start:start + width]
            have = Counter(piece)
            if all(have[ch] >= count for ch, count in need.items()):
                return piece
    return ""


problem(
    task_id="sixcat-v2/15", entry="min_window",
    prompt='''
    def min_window(s: str, t: str) -> str:
        """Return the shortest contiguous substring of `s` that contains, for every
        character of `t`, at least as many copies of that character as `t` has.
        If several substrings have the same shortest length, return the leftmost.
        Return "" if no substring qualifies.

        `t` is non-empty. `s` may be empty and can be up to 200,000 characters
        long. Characters are lowercase letters.

        >>> min_window("xaybzcxyz", "abc")
        'aybzc'
        >>> min_window("abab", "ab")
        'ab'
        >>> min_window("aabbcc", "abc")
        'abbc'
        >>> min_window("aaa", "b")
        ''
        """
    ''',
    solution='''
    def min_window(s: str, t: str) -> str:
        need = {}
        for ch in t:
            need[ch] = need.get(ch, 0) + 1
        missing = len(t)
        left = 0
        best_start, best_len = 0, None
        for right, ch in enumerate(s):
            if ch in need:
                if need[ch] > 0:
                    missing -= 1
                need[ch] -= 1
            while missing == 0:
                width = right - left + 1
                if best_len is None or width < best_len:
                    best_start, best_len = left, width
                out = s[left]
                if out in need:
                    need[out] += 1
                    if need[out] > 0:
                        missing += 1
                left += 1
        return "" if best_len is None else s[best_start:best_start + best_len]
    ''',
    cases=[("xaybzcxyz", "abc"), ("abab", "ab"), ("aabbcc", "abc"), ("aaa", "b"), ("", "a"), ("a", "a"),
           ("aabbcc", "aab"), ("bbaacbbcaabb", "abc"), ("abcabc", "cba"), ("aaaaaaaa", "aaa"),
           ("cbaxyzabc", "abcc")],
    brute=_brute_min_window,
    fuzz=lambda nxt: ("".join("abc"[nxt(3)] for _ in range(nxt(31))),
                      "".join("abc"[nxt(3)] for _ in range(1 + nxt(4)))),
    perf=['''
    nxt = _rng(8808)
    args = ("".join("abcd"[nxt(4)] for _ in range(200000)), "abcdd")
    '''],
)

# ----------------------------------------------------------------------------- 16


def _second_hull(points):
    pts = sorted(set(map(tuple, points)))
    if len(pts) < 3:
        return 0

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    def dist2(a, b):
        return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2

    start = pts[0]
    hull, current = [], start
    while True:
        hull.append(current)
        candidate = None
        for p in pts:
            if p == current:
                continue
            if candidate is None:
                candidate = p
                continue
            turn = cross(current, candidate, p)
            if turn < 0 or (turn == 0 and dist2(current, p) > dist2(current, candidate)):
                candidate = p
        current = candidate
        if current == start or len(hull) > len(pts):
            break
    area = 0
    for i in range(len(hull)):
        x1, y1 = hull[i]
        x2, y2 = hull[(i + 1) % len(hull)]
        area += x1 * y2 - x2 * y1
    return abs(area)


problem(
    task_id="sixcat-v2/16", entry="hull_area_doubled",
    prompt='''
    def hull_area_doubled(points: list) -> int:
        """Return twice the area of the convex hull of the given points, as an
        integer.

        `points` is a list of (x, y) pairs with integer coordinates between
        -10**6 and 10**6. Points may repeat. If fewer than three distinct points
        are given, or all points lie on one straight line, the answer is 0.
        (Twice the area of a polygon with integer vertices is always an
        integer.) There can be up to 100,000 points.

        >>> hull_area_doubled([(0, 0), (4, 0), (0, 3)])
        12
        >>> hull_area_doubled([(0, 0), (2, 0), (2, 2), (0, 2), (1, 1)])
        8
        >>> hull_area_doubled([(0, 0), (1, 1), (2, 2), (5, 5)])
        0
        """
    ''',
    solution='''
    def hull_area_doubled(points: list) -> int:
        pts = sorted(set((x, y) for x, y in points))
        if len(pts) < 3:
            return 0

        def cross(o, a, b):
            return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

        lower = []
        for p in pts:
            while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
                lower.pop()
            lower.append(p)
        upper = []
        for p in reversed(pts):
            while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
                upper.pop()
            upper.append(p)
        hull = lower[:-1] + upper[:-1]
        total = 0
        for i in range(len(hull)):
            x1, y1 = hull[i]
            x2, y2 = hull[(i + 1) % len(hull)]
            total += x1 * y2 - x2 * y1
        return abs(total)
    ''',
    cases=[([(0, 0), (4, 0), (0, 3)],), ([(0, 0), (2, 0), (2, 2), (0, 2), (1, 1)],),
           ([(0, 0), (1, 1), (2, 2), (5, 5)],), ([],), ([(3, 3)],), ([(1, 1), (1, 1), (1, 1)],),
           ([(0, 0), (0, 5), (0, 5), (0, -2)],), ([(-1, -1), (1, -1), (1, 1), (-1, 1)],),
           ([(0, 0), (10, 0), (5, 1), (5, -1), (5, 0), (2, 0), (8, 0)],),
           ([(-1000000, -1000000), (1000000, -1000000), (1000000, 1000000), (-1000000, 1000000)],),
           ([(0, 0), (3, 0), (6, 0), (6, 3), (6, 6), (3, 6), (0, 6), (0, 3), (3, 3)],),
           ([(1, 0), (2, 3), (4, 1), (3, 5), (0, 4), (2, 2)],)],
    brute=_second_hull,
    fuzz=lambda nxt: ([(nxt(9) - 4, nxt(9) - 4) for _ in range(nxt(12))],),
    perf=['''
    nxt = _rng(1616)
    args = ([(nxt(2000001) - 1000000, nxt(2000001) - 1000000) for _ in range(100000)],)
    ''', '''
    args = ([(i, i * i % 1000003) for i in range(-50000, 50000)],)
    '''],
)

# ----------------------------------------------------------------------------- 17


def _brute_window(nums, limit):
    best = 0
    for i in range(len(nums)):
        low = high = nums[i]
        for j in range(i, len(nums)):
            low, high = min(low, nums[j]), max(high, nums[j])
            if high - low > limit:
                break
            best = max(best, j - i + 1)
    return best


problem(
    task_id="sixcat-v2/17", entry="longest_steady_run",
    prompt='''
    def longest_steady_run(nums: list, limit: int) -> int:
        """Return the length of the longest contiguous run of `nums` in which
        the largest value minus the smallest value is at most `limit`.

        `nums` is a list of integers (possibly empty, possibly negative) and
        `limit` >= 0. An empty list gives 0. The list can hold up to 200,000
        values, so checking every run is too slow.

        >>> longest_steady_run([8, 2, 4, 7], 4)
        2
        >>> longest_steady_run([10, 1, 2, 4, 7, 2], 5)
        4
        >>> longest_steady_run([4, 2, 2, 2, 4, 4, 2, 2], 0)
        3
        """
    ''',
    solution='''
    from collections import deque


    def longest_steady_run(nums: list, limit: int) -> int:
        highs, lows = deque(), deque()
        left = best = 0
        for right, value in enumerate(nums):
            while highs and nums[highs[-1]] <= value:
                highs.pop()
            highs.append(right)
            while lows and nums[lows[-1]] >= value:
                lows.pop()
            lows.append(right)
            while nums[highs[0]] - nums[lows[0]] > limit:
                left += 1
                if highs[0] < left:
                    highs.popleft()
                if lows[0] < left:
                    lows.popleft()
            if right - left + 1 > best:
                best = right - left + 1
        return best
    ''',
    cases=[([8, 2, 4, 7], 4), ([10, 1, 2, 4, 7, 2], 5), ([4, 2, 2, 2, 4, 4, 2, 2], 0), ([], 3), ([5], 0),
           ([1, 2, 3, 4, 5], 100), ([-5, -1, -9, 0, 3, -2], 4), ([7, 7, 7, 7], 0), ([1, 5, 1, 5, 1, 5], 3),
           ([3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5, 8, 9, 7, 9], 3)],
    brute=_brute_window,
    fuzz=lambda nxt: ([nxt(21) - 10 for _ in range(nxt(16))], nxt(8)),
    perf=['''
    nxt = _rng(1717)
    args = ([nxt(1000000) for _ in range(200000)], 250000)
    ''', '''
    args = (list(range(200000)), 150000)
    '''],
)

# ----------------------------------------------------------------------------- 18


def _brute_xor_sub(nums):
    best = 0
    for i in range(len(nums)):
        acc = 0
        for j in range(i, len(nums)):
            acc ^= nums[j]
            best = max(best, acc)
    return best


problem(
    task_id="sixcat-v2/18", entry="max_xor_run",
    prompt='''
    def max_xor_run(nums: list) -> int:
        """Return the largest value obtainable by XOR-ing together all the
        elements of some non-empty contiguous run of `nums`.

        `nums` holds between 1 and 30,000 non-negative integers below 2**30.
        Trying every run is too slow at that size.

        >>> max_xor_run([1, 2, 3, 4])
        7
        >>> max_xor_run([8, 1, 2, 12, 7, 6])
        15
        >>> max_xor_run([4, 6])
        6
        >>> max_xor_run([0])
        0
        """
    ''',
    solution='''
    def max_xor_run(nums: list) -> int:
        prefixes = [0]
        acc = 0
        for value in nums:
            acc ^= value
            prefixes.append(acc)
        best = 0
        for bit in range(29, -1, -1):
            best <<= 1
            want = best | 1
            seen = set()
            found = False
            for prefix in prefixes:
                top = prefix >> bit
                if top ^ want in seen:
                    found = True
                    break
                seen.add(top)
            if found:
                best = want
        return best
    ''',
    cases=[([1, 2, 3, 4],), ([8, 1, 2, 12, 7, 6],), ([4, 6],), ([0],), ([0, 0, 0],), ([5],),
           ([2 ** 30 - 1, 2 ** 30 - 1],), ([1, 1, 1, 1, 1],), ([3, 8, 15, 17, 2, 9, 31],),
           ([1023, 512, 256, 128, 64, 32, 16, 8, 4, 2, 1],)],
    brute=_brute_xor_sub,
    fuzz=lambda nxt: ([nxt(1 << (1 + nxt(9))) for _ in range(1 + nxt(12))],),
    perf=['''
    nxt = _rng(1818)
    args = ([nxt(1 << 30) for _ in range(30000)],)
    ''', '''
    args = ([1 << (i % 30) for i in range(30000)],)
    '''],
)

# ----------------------------------------------------------------------------- 19


def _brute_escape(grid, k):
    from collections import deque
    from itertools import combinations
    rows, cols = len(grid), len(grid[0])
    walls = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "#"]
    best = -1
    for size in range(min(k, len(walls)) + 1):
        for combo in combinations(walls, size):
            opened = set(combo)
            dist = {(0, 0): 0}
            queue = deque([(0, 0)])
            while queue:
                r, c = queue.popleft()
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in dist:
                        if grid[nr][nc] == "." or (nr, nc) in opened:
                            dist[(nr, nc)] = dist[(r, c)] + 1
                            queue.append((nr, nc))
            end = (rows - 1, cols - 1)
            if end in dist and (best < 0 or dist[end] < best):
                best = dist[end]
    return best


def _fuzz_escape(nxt):
    rows, cols = 1 + nxt(5), 1 + nxt(5)
    grid = [["#" if nxt(3) == 0 else "." for _ in range(cols)] for _ in range(rows)]
    grid[0][0] = "."
    grid[-1][-1] = "."
    return (["".join(row) for row in grid], nxt(4))


problem(
    task_id="sixcat-v2/19", entry="escape_with_breaks",
    prompt='''
    def escape_with_breaks(grid: list, k: int) -> int:
        """Return the fewest moves needed to walk from the top-left cell to the
        bottom-right cell of `grid`, moving one cell at a time up, down, left or
        right, while stepping onto at most `k` wall cells in total.

        `grid` is a non-empty list of equal-length strings. '.' is an open cell and
        '#' is a wall. Every time you step onto a wall cell it counts once toward
        the limit `k`. The start and end cells are always '.'. Return -1 if the
        end cannot be reached within the limit. A 1 x 1 grid needs 0 moves.
        `k` is a non-negative integer.

        >>> escape_with_breaks(["...", "...", "..."], 0)
        4
        >>> escape_with_breaks([".#.", "#..", "..."], 0)
        -1
        >>> escape_with_breaks([".#.", "#..", "..."], 1)
        4
        >>> escape_with_breaks(["."], 0)
        0
        """
    ''',
    solution='''
    def escape_with_breaks(grid: list, k: int) -> int:
        from collections import deque
        rows, cols = len(grid), len(grid[0])
        seen = [[[False] * (k + 1) for _ in range(cols)] for _ in range(rows)]
        seen[0][0][0] = True
        queue = deque([(0, 0, 0, 0)])
        while queue:
            r, c, used, dist = queue.popleft()
            if r == rows - 1 and c == cols - 1:
                return dist
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < rows and 0 <= nc < cols:
                    nused = used + (grid[nr][nc] == "#")
                    if nused <= k and not seen[nr][nc][nused]:
                        seen[nr][nc][nused] = True
                        queue.append((nr, nc, nused, dist + 1))
        return -1
    ''',
    cases=[(["..."] * 3, 0), ([".#.", "#..", "..."], 0), ([".#.", "#..", "..."], 1), (["."], 0), ([".."], 0),
           (["..#.", "#.#.", "...."], 0), (["..#.", "#.#.", "...."], 1), (["..", ".."], 5),
           (["...#", "##.#", "...."], 1), (["...#", "##.#", "...."], 2), (["..##.", "#.#..", "..#.."], 3)],
    brute=_brute_escape,
    fuzz=_fuzz_escape,
    perf=['''
    nxt = _rng(2202)
    grid = [["#" if nxt(100) < 28 else "." for _ in range(80)] for _ in range(80)]
    grid[0][0] = "."
    grid[79][79] = "."
    args = (["".join(row) for row in grid], 6)
    ''', '''
    args = (["".join("#" if c == 40 and r % 3 else "." for c in range(80)) for r in range(80)], 6)
    '''],
)

# ----------------------------------------------------------------------------- 20


def _brute_duration(text):
    units = "dhms"
    scale = {"d": 86400, "h": 3600, "m": 60, "s": 1}
    i, n = 0, len(text)
    total, last, seen = 0, -1, 0
    while True:
        while i < n and text[i] == " ":
            i += 1
        if i == n:
            break
        j = i
        while j < n and text[j] in "0123456789":
            j += 1
        if j == i or j == n or text[j] not in units:
            raise ValueError(text)
        rank = units.index(text[j])
        if rank <= last:
            raise ValueError(text)
        last = rank
        total += int(text[i:j]) * scale[text[j]]
        seen += 1
        i = j + 1
    if not seen:
        raise ValueError(text)
    return total


def _fuzz_duration(nxt):
    parts = []
    for unit in "dhms":
        if nxt(2):
            parts.append(f"{nxt(200)}{unit}")
    if nxt(6) == 0 and len(parts) > 1:
        parts.reverse()
    text = [" " * nxt(3)]
    for part in parts:
        text.append(part + " " * nxt(3))
    return ("".join(text),)


problem(
    task_id="sixcat-v2/20", entry="parse_duration",
    prompt='''
    def parse_duration(text: str) -> int:
        """Convert a duration such as "1d 2h 30m 15s" into a total number of
        seconds.

        A valid duration is one or more components. A component is one or more
        digits 0-9 immediately followed by one unit letter: d (86400 seconds),
        h (3600), m (60) or s (1). Unit letters are lowercase only.

        * Components must appear in the order d, h, m, s, and each unit may be
          used at most once (so "2h30m" is valid; "30m2h" and "1h1h" are not).
        * Components may be separated by any number of spaces, including none.
          Leading and trailing spaces are allowed. A space between a number and
          its unit is not allowed.
        * Leading zeros in a number are allowed ("007m" is 420 seconds).
        * Nothing else may appear: no signs, decimal points, other letters or
          other whitespace.

        Raise ValueError for any string that is not a valid duration, including
        the empty string and a string of only spaces.

        >>> parse_duration("1d 2h 30m 15s")
        95415
        >>> parse_duration("90m")
        5400
        >>> parse_duration(" 2h30m ")
        9000
        >>> parse_duration("0s")
        0
        """
    ''',
    solution='''
    import re


    def parse_duration(text: str) -> int:
        match = re.fullmatch(r" *(?:([0-9]+)d)? *(?:([0-9]+)h)? *(?:([0-9]+)m)? *(?:([0-9]+)s)? *", text)
        if not match or all(group is None for group in match.groups()):
            raise ValueError("invalid duration: %r" % (text,))
        total = 0
        for group, scale in zip(match.groups(), (86400, 3600, 60, 1)):
            if group is not None:
                total += int(group) * scale
        return total
    ''',
    cases=[("1d 2h 30m 15s",), ("90m",), (" 2h30m ",), ("0s",), ("007m",), ("1d2h3m4s",), ("3d   4s",),
           ("12h",), ("100d 100h 100m 100s",), ("5m 5s",), ("1d1s",), ("   9s",), ("0d0h0m0s",)],
    raises=["", "   ", "5", "h", "1h1h", "30m2h", "1 h", "-1h", "1.5h", "1H", "1h 30", "1h, 30m", "1h\t30m",
            "1h\n", "2w", "1s1d", "h1", "1d 2h 3m 4s 5s", "1dd", "+3m", "1h30"],
    brute=_brute_duration, fuzz=_fuzz_duration,
)


# ----------------------------------------------------------------------------- build

def _load(spec: dict):
    namespace: dict = {}
    exec(spec["solution"], namespace)
    return namespace[spec["entry"]]


def _call(function, args):
    try:
        return ("ok", _n(function(*args)))
    except ValueError:
        return ("raises", None)


def _perf_args(snippet: str):
    namespace = {"_rng": _rng}
    exec(textwrap.dedent(snippet), namespace)
    return namespace["args"]


def _check_docstring_examples(spec: dict) -> None:
    """Every `>>>` example shown to the model must be true of the reference solution."""
    stub: dict = {}
    exec(spec["prompt"], stub)
    namespace: dict = {}
    exec(spec["solution"], namespace)
    test = doctest.DocTestParser().get_doctest(stub[spec["entry"]].__doc__, namespace, spec["task_id"], None, 0)
    if not test.examples:
        raise AssertionError(f"{spec['task_id']}: prompt has no examples")
    runner = doctest.DocTestRunner(verbose=False)
    runner.run(test, out=lambda text: None)
    if runner.failures:
        raise AssertionError(f"{spec['task_id']}: {runner.failures} docstring example(s) disagree with the reference")


def _verify(spec: dict, reference) -> None:
    _check_docstring_examples(spec)
    nxt = _rng(int(spec["task_id"].split("/")[1]) * 7919 + 17)
    for _ in range(400):
        args = spec["fuzz"](nxt)
        expected = _call(spec["brute"], args)
        got = _call(reference, args)
        if expected != got:
            raise AssertionError(f"{spec['task_id']}: reference {got!r} != brute {expected!r} for {args!r}")
    for args in spec["cases"]:
        outcome = _call(reference, args)
        if outcome[0] != "ok":
            raise AssertionError(f"{spec['task_id']}: case {args!r} unexpectedly raises")
        if outcome != _call(spec["brute"], args):
            raise AssertionError(f"{spec['task_id']}: brute disagrees on case {args!r}")
    for args in spec["big"]:
        if _call(reference, args)[0] != "ok":
            raise AssertionError(f"{spec['task_id']}: big case {args!r} unexpectedly raises")
    for bad in spec["raises"]:
        if _call(reference, (bad,))[0] != "raises" or _call(spec["brute"], (bad,))[0] != "raises":
            raise AssertionError(f"{spec['task_id']}: {bad!r} should raise ValueError")


def _test_source(spec: dict, reference) -> str:
    lines = [PRELUDE, "", "def check(candidate):"]
    for args in spec["cases"] + spec["big"]:
        expected = _n(reference(*args))
        rendered = ", ".join(repr(arg) for arg in args)
        lines.append(f"    assert _n(candidate({rendered})) == {expected!r}")
    for bad in spec["raises"]:
        lines += [
            "    try:",
            f"        candidate({bad!r})",
            "    except ValueError:",
            "        pass",
            "    else:",
            f"        raise AssertionError({bad!r})",
        ]
    for snippet in spec["perf"]:
        body = textwrap.dedent(snippet).strip("\n")
        expected = _n(reference(*_perf_args(snippet)))
        lines += ["    " + line for line in body.splitlines()]
        if len(repr(expected)) > 120:
            # Large outputs are compared by digest so the data file stays small.
            lines.append(f"    assert _digest(candidate(*args)) == {_digest(expected)!r}")
        else:
            lines.append(f"    assert _n(candidate(*args)) == {expected!r}")
    return "\n".join(lines) + "\n"


def build() -> list[dict]:
    rows = []
    for spec in PROBLEMS:
        reference = _load(spec)
        _verify(spec, reference)
        rows.append({
            "task_id": spec["task_id"],
            "entry_point": spec["entry"],
            "prompt": spec["prompt"],
            "canonical_solution": spec["solution"],
            "test": _test_source(spec, reference),
        })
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
    print(f"wrote {OUT} ({len(PROBLEMS)} problems)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
