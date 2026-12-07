"""
_opt.py -- Generic constrained optimizer shared by scripts 02, 04, 05, 06, 08, 09 (v1.1.0).

One implementation guarantees that the 5- and 7-ingredient analyses, the sensitivity runs and
the alfalfa runs all use identical constraints unless a difference is requested explicitly.
"""
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from _paths import (DATA_RAW, CP_MIN, CP_MAX, FORAGE_MIN, FORAGE_MAX, FORAGE_NDF_MIN,
                    SINGLE_FORAGE_CAP, CORNGRAIN_CAP, SBM_CAP, DDGS_CAP, SOYHULLS_CAP, SEED)
from _calc import diet_stats


class Library:
    def __init__(self, seven=False):
        df = pd.read_csv(DATA_RAW / "ingredient_library.csv")
        if not seven:
            df = df[df["used_in_primary_model"]].reset_index(drop=True)
        self.df = df
        self.names = df["ingredient"].tolist()
        self.n = len(df)
        self.I = {k: i for i, k in enumerate(self.names)}
        self.NDF = df["ndf_pct_dm"].values / 100
        self.ADF = df["adf_pct_dm"].values / 100
        self.CP = df["cp_pct_dm"].values / 100
        self.NEL = df["nel_mcal_kg_dm"].values
        self.DM = df["dm_pct"].values / 100
        self.price_ton = df["price_usd_per_ton_asfed"].astype(float).values.copy()
        self.FM = df["is_forage"].values.astype(bool)
        self.forage_idx = [i for i, f in enumerate(self.FM) if f]

    def price_kg_dm(self, price_ton=None):
        p = self.price_ton if price_ton is None else price_ton
        return p / 907.185 / self.DM

    def caps(self):
        c = {"Corn grain ground": CORNGRAIN_CAP, "Soybean meal 48pct CP": SBM_CAP,
             "DDGS": DDGS_CAP, "Soybean hulls": SOYHULLS_CAP}
        c.update({self.names[i]: SINGLE_FORAGE_CAP for i in self.forage_idx})
        return {self.I[k]: v for k, v in c.items() if k in self.I}


def _constraints(L, ndf_floor, ndf_ceiling, ndf_eq, forage_ndf_min, min_alfalfa, mins):
    fo = L.forage_idx
    cons = [
        {"type": "eq", "fun": lambda x: np.sum(x) - 1.0},
        {"type": "ineq", "fun": lambda x: L.CP @ x - CP_MIN},
        {"type": "ineq", "fun": lambda x: CP_MAX - L.CP @ x},
        {"type": "ineq", "fun": lambda x: x[fo].sum() - FORAGE_MIN},
        {"type": "ineq", "fun": lambda x: FORAGE_MAX - x[fo].sum()},
        {"type": "ineq", "fun": lambda x: float((L.NDF * L.FM) @ x) - forage_ndf_min},
    ]
    for i, c in L.caps().items():
        cons.append({"type": "ineq", "fun": lambda x, i=i, c=c: c - x[i]})
    if ndf_floor is not None:
        cons.append({"type": "ineq", "fun": lambda x: L.NDF @ x - ndf_floor})
    if ndf_ceiling is not None:
        cons.append({"type": "ineq", "fun": lambda x: ndf_ceiling - L.NDF @ x})
    if ndf_eq is not None:
        cons.append({"type": "eq", "fun": lambda x: L.NDF @ x - ndf_eq})
    if min_alfalfa:
        ia = L.I["Alfalfa haylage"]
        cons.append({"type": "ineq", "fun": lambda x: x[ia] - min_alfalfa})
    return cons


def _feasible(L, x, cons, tol=1e-4):
    if np.any(x < -tol):
        return False
    for c in cons:
        v = c["fun"](x)
        if (c["type"] == "eq" and abs(v) > tol) or (c["type"] == "ineq" and v < -tol):
            return False
    return True


def solve(L, price_kg=None, ndf_floor=None, ndf_ceiling=None, ndf_eq=None,
          forage_ndf_min=FORAGE_NDF_MIN, min_alfalfa=0.0, objective="iofc",
          n_random=6, mins=None, milk_price=None):
    """Return the best feasible solution vector x (or None).
    objective: 'iofc' (maximize), 'min_ndf' (minimize NDF) or 'max_ndf'."""
    price = L.price_kg_dm() if price_kg is None else price_kg
    cons = _constraints(L, ndf_floor, ndf_ceiling, ndf_eq, forage_ndf_min, min_alfalfa, mins)
    if objective == "iofc":
        f = lambda x: -diet_stats(x, L.NDF, L.ADF, L.CP, L.NEL, price, milk_price=milk_price)["iofc_d"]
    elif objective == "min_ndf":
        f = lambda x: float(L.NDF @ x)
    else:
        f = lambda x: -float(L.NDF @ x)
    rng = np.random.default_rng(SEED)
    starts = [np.ones(L.n) / L.n] + [rng.dirichlet(np.ones(L.n)) for _ in range(n_random)]
    best, bestf = None, np.inf
    for x0 in starts:
        r = minimize(f, x0, method="SLSQP", bounds=[(0, 1)] * L.n, constraints=cons,
                     options={"maxiter": 1000, "ftol": 1e-12})
        if _feasible(L, r.x, cons) and r.fun < bestf - 1e-12:
            best, bestf = r.x, r.fun
    return best


def stats(L, x, price_kg=None, milk_price=None):
    price = L.price_kg_dm() if price_kg is None else price_kg
    return diet_stats(x, L.NDF, L.ADF, L.CP, L.NEL, price, L.FM, milk_price=milk_price)
