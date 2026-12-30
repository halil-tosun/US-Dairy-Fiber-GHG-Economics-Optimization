"""
06_ingredient_library_robustness.py (v1.1.0) -- like-for-like comparison of ingredient libraries.
Both libraries use the SAME constraints and the SAME NDF points (total NDF fixed at each target,
equality constraint), so differences are attributable to the added ingredients only.
Scenarios:
  A  5 ingredients, common constraints (primary analysis)
  B  7 ingredients (+DDGS, soybean hulls), common constraints
  C  7 ingredients with the forage-sourced NDF minimum relaxed from 20% to 15% (all else as B) -> isolates
     the effect of changing constraints
  D  B with soybean hull price from 110 to 185 $/ton as-fed
Outputs: output/Table6_ingredient_library_robustness.csv, output/Table6b_hull_price.csv,
         data/processed/frontier_7ingredient.json
"""
import json
import numpy as np, pandas as pd
from _paths import OUTPUT, DATA_PROCESSED, NDF_LIKE_FOR_LIKE
from _opt import Library, solve, stats
L5, L7 = Library(False), Library(True)
ih = L7.I["Soybean hulls"]

def run(L, targets, price_ton=None, **kw):
    pk = L.price_kg_dm(price_ton); out = []
    for t in targets:
        x = solve(L, price_kg=pk, ndf_eq=t, **kw)
        if x is None: out.append(None); continue
        s = stats(L, x, pk); out.append(dict(ndf_target=t, x=x, **s))
    return out

def gap(res): return res[0]["iofc_cwt"] - res[-1]["iofc_cwt"] if None not in (res[0], res[-1]) else np.nan

if __name__ == "__main__":
    rows, T = [], NDF_LIKE_FOR_LIKE
    scen = {"A: 5 ingredients, common constraints": (L5, {}),
            "B: 7 ingredients, common constraints": (L7, {}),
            "C: 7 ingredients, forage-sourced NDF minimum relaxed from 20% to 15%": (L7, dict(forage_ndf_min=0.15))}
    save = {}
    for k, (L, kw) in scen.items():
        res = run(L, T, **kw); save[k] = res
        for r in res:
            if r is None: rows.append(dict(scenario=k, ndf_target=None)); continue
            d = dict(scenario=k, ndf_pct=round(r["ndf"] * 100, 1), ghg_intensity=round(r["ghg_intensity"], 4),
                     iofc_cwt=round(r["iofc_cwt"], 2), dmi=round(r["dmi"], 1))
            d.update({f"share_{n}": round(float(v), 3) for n, v in zip(L.names, r["x"])}); rows.append(d)
        print(f"{k}: IOFC gap {T[0]*100:.0f}->{T[-1]*100:.1f}% NDF = ${gap(res):.2f}/cwt")
    pd.DataFrame(rows).to_csv(OUTPUT / "Table6_ingredient_library_robustness.csv", index=False)
    for k in ("B", "A"):
        pass
    # unconstrained optima
    for lab, L in (("5-ingredient", L5), ("7-ingredient", L7)):
        x = solve(L); s = stats(L, x); print(f"{lab} unconstrained: NDF {s['ndf']*100:.1f}%, IOFC {s['iofc_cwt']:.2f}")
        x = solve(L, objective="min_ndf"); print(f"{lab} lowest feasible NDF: {stats(L,x)['ndf']*100:.1f}%")
    # hull price
    hp = []
    for h in (110, 125, 140, 155, 170, 185):
        p = L7.price_ton.copy(); p[ih] = h; res = run(L7, [T[0], T[-1]], price_ton=p)
        hp.append(dict(hull_usd_ton_asfed=h, hull_usd_kg_dm=round(h/907.185/0.9, 3),
                       iofc_28=round(res[0]["iofc_cwt"], 2), iofc_372=round(res[1]["iofc_cwt"], 2),
                       gap=round(res[0]["iofc_cwt"] - res[1]["iofc_cwt"], 2), hull_share_at_28=round(float(res[0]["x"][ih]), 3)))
    hdf = pd.DataFrame(hp); hdf.to_csv(OUTPUT / "Table6b_hull_price.csv", index=False); print(hdf.to_string(index=False))
    json.dump({k: [None if r is None else {a: (b.tolist() if hasattr(b, "tolist") else b) for a, b in r.items()} for r in v]
               for k, v in save.items()}, open(DATA_PROCESSED / "frontier_7ingredient.json", "w"), indent=1, default=float)
