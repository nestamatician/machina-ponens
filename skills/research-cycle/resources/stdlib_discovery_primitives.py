"""Stdlib-only exact & numerical discovery primitives for Machina Ponens v0.5.0.
Zero third-party dependencies (collections, fractions, math). Generic textbook examples only.
"""
from collections import deque
from fractions import Fraction
import math
from typing import Callable, Dict, List, Optional, Sequence, Tuple, Union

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


class QExt:
    """Exact quadratic field element a + b*sqrt(d) over Q."""
    __slots__ = ("a", "b", "d")
    def __init__(self, a: Num, b: Num = 0, d: int = 2) -> None:
        self.a, self.b, self.d = _f(a), _f(b), int(d)
    def _c(self, o: Union["QExt", Num]) -> "QExt":
        if isinstance(o, QExt):
            if o.d != self.d: raise ValueError(f"Mismatched radicals: {self.d} vs {o.d}")
            return o
        return QExt(o, 0, self.d)
    def conjugate(self) -> "QExt": return QExt(self.a, -self.b, self.d)
    def norm(self) -> Fraction: return self.a * self.a - self.d * self.b * self.b
    def as_float(self) -> float: return float(self.a) + float(self.b) * math.sqrt(self.d)
    def __neg__(self) -> "QExt": return QExt(-self.a, -self.b, self.d)
    def __eq__(self, o: object) -> bool: return isinstance(o, QExt) and (self.a, self.b, self.d) == (o.a, o.b, o.d)
    def __add__(self, o: Union["QExt", Num]) -> "QExt": q = self._c(o); return QExt(self.a + q.a, self.b + q.b, self.d)
    def __sub__(self, o: Union["QExt", Num]) -> "QExt": q = self._c(o); return QExt(self.a - q.a, self.b - q.b, self.d)
    def __mul__(self, o: Union["QExt", Num]) -> "QExt":
        q = self._c(o); return QExt(self.a * q.a + self.d * self.b * q.b, self.a * q.b + self.b * q.a, self.d)
    def __truediv__(self, o: Union["QExt", Num]) -> "QExt":
        q = self._c(o); nm = q.norm()
        if nm == 0: raise ZeroDivisionError("Division by zero in QExt")
        num = self * q.conjugate(); return QExt(num.a / nm, num.b / nm, self.d)
    def __repr__(self) -> str: return f"({self.a} + {self.b}*sqrt({self.d}))"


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
