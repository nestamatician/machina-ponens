"""Stdlib-only exact & numerical discovery primitives for Machina Ponens v0.5.1.
Zero third-party dependencies (collections, fractions, math). Generic textbook examples only.
"""
from collections import deque
from fractions import Fraction
import math
from typing import Callable, Dict, FrozenSet, Iterable, List, Mapping, Optional, Sequence, Set, Tuple, Union

Num = Union[int, float, Fraction]


def _f(v: Num) -> Fraction:
    return v if isinstance(v, Fraction) else Fraction(v).limit_denominator(10**9)


def solve_lp_exact(
    c: Sequence[Num], A_ub: Optional[Sequence[Sequence[Num]]] = None, b_ub: Optional[Sequence[Num]] = None,
    A_eq: Optional[Sequence[Sequence[Num]]] = None, b_eq: Optional[Sequence[Num]] = None,
    maximize: bool = False, max_pivots: int = 5000,
) -> Dict[str, object]:
    """Exact Phase-I/II simplex over Q (x >= 0) with Bland's rule and Farkas duals."""
    n = len(c)
    c_min = [-_f(v) if maximize else _f(v) for v in c]
    ub = [([_f(x) for x in r], _f(b)) for r, b in zip(A_ub or [], b_ub or [])]
    eq = [([_f(x) for x in r], _f(b)) for r, b in zip(A_eq or [], b_eq or [])]
    n_ub, m = len(ub), len(ub) + len(eq)
    if m == 0:
        if any(v < 0 for v in c_min):
            return {"status": "unbounded", "obj": None, "x": None, "dual_y": None, "farkas_y": None}
        return {"status": "optimal", "obj": Fraction(0), "x": [Fraction(0)] * n, "dual_y": [], "farkas_y": None}

    n_z, n_cols = n + n_ub, n + n_ub + m
    signs, tab = [], []
    for i, (row, rhs) in enumerate(ub + eq):
        s = -1 if rhs < 0 else 1
        signs.append(s)
        rv = [s * v for v in row] + [Fraction(0)] * (n_ub + m) + [s * rhs]
        if i < n_ub: rv[n + i] = Fraction(s)
        rv[n_z + i] = Fraction(1)
        tab.append(rv)
    basis, pivs = [n_z + i for i in range(m)], 0

    def _pivot(p: int, q: int) -> None:
        nonlocal pivs
        pivs += 1
        pv = tab[p][q]
        tab[p] = [v / pv for v in tab[p]]
        for r in range(len(tab)):
            if r != p and tab[r][q] != 0:
                fac = tab[r][q]
                tab[r] = [tab[r][j] - fac * tab[p][j] for j in range(n_cols + 1)]
        basis[p] = q

    def _simplex(lim: int) -> str:
        while pivs < max_pivots:
            q = next((j for j in range(lim) if tab[-1][j] < 0), -1)
            if q == -1: return "optimal"
            best = min(((tab[i][-1] / tab[i][q], basis[i], i) for i in range(len(basis)) if tab[i][q] > 0), default=None)
            if best is None: return "unbounded"
            _pivot(best[2], q)
        return "limit"

    obj1 = [Fraction(0)] * n_z + [Fraction(1)] * m + [Fraction(0)]
    for i in range(m): obj1 = [obj1[j] - tab[i][j] for j in range(n_cols + 1)]
    tab.append(obj1)
    st1 = _simplex(n_cols)
    if st1 != "optimal":
        return {"status": st1, "obj": None, "x": None, "dual_y": None, "farkas_y": None}
    if -tab[-1][-1] > 0:
        farkas = [-(Fraction(1) - tab[-1][n_z + i]) * signs[i] for i in range(m)]
        return {"status": "infeasible", "obj": None, "x": None, "dual_y": None, "farkas_y": farkas}

    keep = []
    for i in range(m):
        if basis[i] >= n_z:
            cand = next((j for j in range(n_z) if tab[i][j] != 0), -1)
            if cand != -1: _pivot(i, cand); keep.append(i)
        else:
            keep.append(i)
    tab, basis = [tab[i] for i in keep], [basis[i] for i in keep]

    obj2 = c_min + [Fraction(0)] * (n_ub + m + 1)
    for i, bi in enumerate(basis):
        cb = c_min[bi] if bi < n else Fraction(0)
        if cb != 0: obj2 = [obj2[j] - cb * tab[i][j] for j in range(n_cols + 1)]
    tab.append(obj2)
    st2 = _simplex(n_z)
    if st2 != "optimal":
        return {"status": st2, "obj": None, "x": None, "dual_y": None, "farkas_y": None}
    x = [Fraction(0)] * n
    for i, bi in enumerate(basis):
        if bi < n: x[bi] = tab[i][-1]
    obj_val = tab[-1][-1] if maximize else -tab[-1][-1]
    raw_d = [-tab[-1][n_z + i] * signs[i] for i in range(m)]
    return {"status": "optimal", "obj": obj_val, "x": x, "dual_y": ([-v for v in raw_d] if maximize else raw_d), "farkas_y": None}


def _squarefree_split(n: int) -> Tuple[int, int]:
    """Factor integer n = k^2 * d0 with k >= 0 and d0 squarefree (d0 = 0 iff n == 0)."""
    if n == 0:
        return 0, 0
    sign = -1 if n < 0 else 1
    m = abs(n)
    k, f = 1, 2
    while f * f <= m:
        while m % (f * f) == 0:
            m //= f * f
            k *= f
        f += 1 if f == 2 else 2
    return k, sign * m


class QExt:
    """Exact quadratic field element a + b*sqrt(d) over Q with canonical squarefree d and zero-float ordering."""
    __slots__ = ("a", "b", "d")

    def __init__(self, a: Num, b: Num = 0, d: int = 2) -> None:
        if any(isinstance(x, (bool, float)) for x in (a, b, d)):
            raise TypeError("QExt requires exact int or Fraction coefficients and int radical, not bool or float")
        a_f, b_f, d_i = _f(a), _f(b), int(d)
        if b_f == 0 or d_i == 0:
            self.a, self.b, self.d = a_f, Fraction(0), 1
        else:
            k, d0 = _squarefree_split(d_i)
            if d0 == 1:
                self.a, self.b, self.d = a_f + b_f * k, Fraction(0), 1
            else:
                self.a, self.b, self.d = a_f, b_f * k, d0

    def _c(self, o: object) -> Optional["QExt"]:
        if isinstance(o, QExt):
            if o.d != self.d and not (o.b == 0 or self.b == 0):
                raise ValueError(f"Mismatched radicals: {self.d} vs {o.d}")
            return QExt(o.a, o.b, self.d if self.b != 0 else o.d)
        if isinstance(o, bool) or isinstance(o, float):
            return None
        if isinstance(o, (int, Fraction)):
            return QExt(o, 0, self.d)
        return None

    def conjugate(self) -> "QExt": return QExt(self.a, -self.b, self.d)
    def norm(self) -> Fraction: return self.a * self.a - self.d * self.b * self.b
    def as_float(self) -> float: return float(self.a) + float(self.b) * math.sqrt(self.d)

    def sign(self) -> int:
        """Exact zero-float sign in {-1, 0, +1} for real quadratic extensions (d >= 0)."""
        if self.d < 0:
            raise ValueError(f"Real ordering undefined for negative radical d={self.d}")
        if self.b == 0 or self.d == 0:
            return 1 if self.a > 0 else (-1 if self.a < 0 else 0)
        if self.a == 0:
            return 1 if self.b > 0 else -1
        if self.a > 0 and self.b > 0:
            return 1
        if self.a < 0 and self.b < 0:
            return -1
        diff = self.a * self.a - self.d * self.b * self.b
        if self.a > 0:
            return 1 if diff > 0 else (-1 if diff < 0 else 0)
        return -1 if diff > 0 else (1 if diff < 0 else 0)

    def __bool__(self) -> bool: return self.sign() != 0 if self.d >= 0 else (self.a != 0 or self.b != 0)
    def __neg__(self) -> "QExt": return QExt(-self.a, -self.b, self.d)
    def __abs__(self) -> "QExt": return -self if self.sign() < 0 else self

    def __eq__(self, o: object) -> bool:
        if isinstance(o, QExt):
            return self.a == o.a and self.b == o.b and (self.b == 0 or self.d == o.d)
        if isinstance(o, bool) or isinstance(o, float):
            return NotImplemented
        if isinstance(o, (int, Fraction)):
            return self.b == 0 and self.a == Fraction(o)
        return NotImplemented

    def __hash__(self) -> int:
        return hash(self.a) if self.b == 0 else hash((self.a, self.b, self.d))

    def __lt__(self, o: object) -> bool:
        q = self._c(o)
        return NotImplemented if q is None else (self - q).sign() < 0
    def __le__(self, o: object) -> bool:
        q = self._c(o)
        return NotImplemented if q is None else (self - q).sign() <= 0
    def __gt__(self, o: object) -> bool:
        q = self._c(o)
        return NotImplemented if q is None else (self - q).sign() > 0
    def __ge__(self, o: object) -> bool:
        q = self._c(o)
        return NotImplemented if q is None else (self - q).sign() >= 0

    def __add__(self, o: object) -> "QExt":
        q = self._c(o)
        if q is None: return NotImplemented
        return QExt(self.a + q.a, self.b + q.b, self.d if self.b != 0 else q.d)
    def __radd__(self, o: object) -> "QExt": return self.__add__(o)
    def __sub__(self, o: object) -> "QExt":
        q = self._c(o)
        if q is None: return NotImplemented
        return QExt(self.a - q.a, self.b - q.b, self.d if self.b != 0 else q.d)
    def __rsub__(self, o: object) -> "QExt":
        q = self._c(o)
        return NotImplemented if q is None else q - self
    def __mul__(self, o: object) -> "QExt":
        q = self._c(o)
        if q is None: return NotImplemented
        rad = self.d if self.b != 0 else q.d
        return QExt(self.a * q.a + rad * self.b * q.b, self.a * q.b + self.b * q.a, rad)
    def __rmul__(self, o: object) -> "QExt": return self.__mul__(o)
    def __truediv__(self, o: object) -> "QExt":
        q = self._c(o)
        if q is None: return NotImplemented
        nm = q.norm()
        if nm == 0: raise ZeroDivisionError("Division by zero in QExt")
        rad = self.d if self.b != 0 else q.d
        num = self * q.conjugate()
        return QExt(num.a / nm, num.b / nm, rad)
    def __rtruediv__(self, o: object) -> "QExt":
        q = self._c(o)
        return NotImplemented if q is None else q / self
    def __repr__(self) -> str: return f"({self.a} + {self.b}*sqrt({self.d}))"


class FinitePoset:
    """Compact finite poset helper for Two-Sided Prototypes (downsets, co-Heyting sub, p-morphisms, products)."""
    def __init__(
        self,
        elements: Sequence[object],
        leq: Union[Callable[[object, object], bool], Iterable[Tuple[object, object]]],
        auto_close: bool = True,
    ) -> None:
        self.elements: List[object] = list(dict.fromkeys(elements))
        if callable(leq):
            self._rel: Set[Tuple[object, object]] = {
                (x, y) for x in self.elements for y in self.elements if leq(x, y)
            }
        else:
            self._rel = {(x, y) for x, y in leq}
            if auto_close:
                for x in self.elements:
                    self._rel.add((x, x))
                changed = True
                while changed:
                    changed = False
                    add_pairs = {
                        (x, z) for (x, y) in self._rel for (y2, z) in self._rel
                        if y == y2 and (x, z) not in self._rel
                    }
                    if add_pairs:
                        self._rel.update(add_pairs)
                        changed = True
        self._downs: Dict[object, FrozenSet[object]] = {
            x: frozenset(z for z in self.elements if (z, x) in self._rel) for x in self.elements
        }
        self._ups: Dict[object, FrozenSet[object]] = {
            x: frozenset(z for z in self.elements if (x, z) in self._rel) for x in self.elements
        }

    def leq(self, x: object, y: object) -> bool:
        return (x, y) in self._rel

    def is_valid(self) -> bool:
        els = self.elements
        return (
            all((x, x) in self._rel for x in els)
            and all(x == y for x, y in self._rel if (y, x) in self._rel)
            and all((x, z) in self._rel for x, y in self._rel for z in self._ups[y])
        )

    def downset(self, subset: Iterable[object]) -> FrozenSet[object]:
        out: Set[object] = set()
        for x in subset:
            out.update(self._downs[x])
        return frozenset(out)

    def upset(self, subset: Iterable[object]) -> FrozenSet[object]:
        out: Set[object] = set()
        for x in subset:
            out.update(self._ups[x])
        return frozenset(out)

    def downsets(self) -> List[FrozenSet[object]]:
        """Enumerate all downsets of P (elements of the finite co-Heyting algebra Down(P))."""
        rem = set(self.elements)
        els: List[object] = []
        while rem:
            mins = [x for x in self.elements if x in rem and all(z not in rem or z == x for z in self._downs[x])]
            if not mins:
                raise ValueError("Relation is not acyclic (not a valid poset)")
            els.extend(mins)
            rem.difference_update(mins)
        n = len(els)
        idx = {x: i for i, x in enumerate(els)}
        down_mask = [sum(1 << idx[z] for z in self._downs[x]) for x in els]
        res: List[FrozenSet[object]] = []
        def _dfs(pos: int, cur_mask: int) -> None:
            if pos == n:
                res.append(frozenset(els[i] for i in range(n) if (cur_mask >> i) & 1))
                return
            _dfs(pos + 1, cur_mask)
            if (cur_mask & (1 << pos)) == 0 and (down_mask[pos] & ~(cur_mask | (1 << pos))) == 0:
                _dfs(pos + 1, cur_mask | (1 << pos))
        _dfs(0, 0)
        return res

    def coheyting_sub(self, a: Iterable[object], b: Iterable[object]) -> FrozenSet[object]:
        """Exact co-Heyting subtraction a \\ b = downset(a - b) in Down(P)."""
        return self.downset(set(a) - set(b))

    def height(self) -> int:
        """Maximum cardinality of a chain in P (0 for empty, 1 for antichain, 2 for 0<1, 3 for 0<1<2)."""
        if not self.elements:
            return 0
        memo: Dict[object, int] = {}
        def _h(x: object) -> int:
            if x not in memo:
                below = [z for z in self._downs[x] if z != x]
                memo[x] = 1 + max((_h(z) for z in below), default=0)
            return memo[x]
        return max(_h(x) for x in self.elements)

    @staticmethod
    def _eval_map(f: Union[Callable[[object], object], Mapping[object, object]], x: object) -> object:
        return f(x) if callable(f) else f[x]

    def is_monotone(
        self, other: "FinitePoset", f: Union[Callable[[object], object], Mapping[object, object]]
    ) -> bool:
        img = {x: self._eval_map(f, x) for x in self.elements}
        return all(other.leq(img[x], img[y]) for x, y in self._rel)

    def is_p_morphism(
        self,
        other: "FinitePoset",
        f: Union[Callable[[object], object], Mapping[object, object]],
        direction: str = "down",
    ) -> bool:
        """Check whether f: self -> other is a bounded morphism / Esakia p-morphism ('down' for Down(P) co-Heyting)."""
        if not self.is_monotone(other, f):
            return False
        img = {x: self._eval_map(f, x) for x in self.elements}
        if direction == "up":
            return all(
                any(img[x2] == y2 for x2 in self._ups[x])
                for x in self.elements for y2 in other._ups[img[x]]
            )
        return all(
            any(img[x2] == y2 for x2 in self._downs[x])
            for x in self.elements for y2 in other._downs[img[x]]
        )

    def product(self, other: "FinitePoset") -> "FinitePoset":
        """Cartesian product poset P x Q with coordinatewise order (already transitively closed)."""
        els = [(x, y) for x in self.elements for y in other.elements]
        rel = [((x1, y1), (x2, y2)) for x1, x2 in self._rel for y1, y2 in other._rel]
        return FinitePoset(els, rel, auto_close=False)


def finite_closure_quotient(elements: Sequence[object], leq: Callable[[object, object], bool], closure_op: Callable[[object], object]) -> Dict[str, object]:
    """Validate a closure operator on a finite poset and return its quotient poset."""
    el = list(elements)
    img = {x: closure_op(x) for x in el}
    ok = all(leq(x, img[x]) for x in el) and all((not leq(x, y)) or leq(img[x], img[y]) for x in el for y in el) and all(img[img[x]] == img[x] for x in el)
    closed = [x for x in el if img[x] == x]
    return {"valid": ok, "closed": closed, "quotient_map": img, "order": [(x, y) for x in closed for y in closed if leq(x, y)]}


def orbit_quotient_lp(
    c: Sequence[Num], A_ub: Sequence[Sequence[Num]], b_ub: Sequence[Num], perms: Sequence[Sequence[int]],
    A_eq: Optional[Sequence[Sequence[Num]]] = None, b_eq: Optional[Sequence[Num]] = None, maximize: bool = False,
) -> Dict[str, object]:
    """Reduce a symmetry-invariant LP to G-orbit variables & deduplicated rows (`U36`)."""
    n, oid, orbits = len(c), [-1] * len(c), []
    for s in range(n):
        if oid[s] != -1: continue
        k, comp, q = len(orbits), [], deque([s]); oid[s] = k
        while q:
            u = q.popleft(); comp.append(u)
            for p in perms:
                if oid[p[u]] == -1: oid[p[u]] = k; q.append(p[u])
        orbits.append(sorted(comp))
    c_red = [sum((_f(c[j]) for j in orb), Fraction(0)) for orb in orbits]
    def _proj(rows: Sequence[Sequence[Num]], rhss: Sequence[Num]) -> Tuple[List[List[Fraction]], List[Fraction]]:
        seen, oa, ob = set(), [], []
        for row, rhs in zip(rows, rhss):
            pr = [sum((_f(row[j]) for j in orb), Fraction(0)) for orb in orbits]
            key = tuple(pr) + (_f(rhs),)
            if key not in seen: seen.add(key); oa.append(pr); ob.append(_f(rhs))
        return oa, ob
    rua, rub = _proj(A_ub, b_ub); rea, reb = _proj(A_eq or [], b_eq or [])
    res = solve_lp_exact(c_red, rua, rub, rea, reb, maximize=maximize)
    xl = [res["x"][oid[j]] for j in range(n)] if res["x"] is not None else None
    return {**res, "x_orbit": res["x"], "x": xl, "orbits": orbits, "orig_vars": n, "orbit_vars": len(orbits), "orig_rows": len(A_ub) + len(A_eq or []), "reduced_rows": len(rua) + len(rea)}


def rk4_asymptotic_slope(f: Callable[[float, List[float]], Sequence[float]], y0: Sequence[float], t0: float, t1: float, steps: int = 200) -> Dict[str, object]:
    """4th-order Runge-Kutta integrator returning endpoint and tail asymptotic slope."""
    h, y, t, ym, tm, mid = (t1 - t0) / max(1, steps), [float(v) for v in y0], float(t0), [float(v) for v in y0], float(t0), steps // 2
    for st in range(steps):
        if st == mid: ym, tm = list(y), t
        k1 = list(f(t, y))
        k2 = list(f(t + 0.5 * h, [y[i] + 0.5 * h * k1[i] for i in range(len(y))]))
        k3 = list(f(t + 0.5 * h, [y[i] + 0.5 * h * k2[i] for i in range(len(y))]))
        k4 = list(f(t + h, [y[i] + h * k3[i] for i in range(len(y))]))
        y = [y[i] + (h / 6.0) * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i]) for i in range(len(y))]
        t += h
    dt = max(1e-12, t - tm)
    return {"t_end": t, "y_end": y, "asymptotic_slopes": [(y[i] - ym[i]) / dt for i in range(len(y))]}
