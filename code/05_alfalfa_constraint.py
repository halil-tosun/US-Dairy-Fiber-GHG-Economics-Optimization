"""
05_alfalfa_constraint.py (v1.1.0) -- IOFC cost of a minimum alfalfa haylage inclusion at the 28.0% NDF
floor, under two price bases: (A) DM-equivalent of the NASS hay price (0.247 $/kg DM; primary) and
(B) the earlier as-fed haylage basis (0.478 $/kg DM). Produces output/Table5_alfalfa_cost.csv
"""
import pandas as pd
from _paths import OUTPUT
from _opt import Library, solve, stats
L = Library(); ia = L.I["Alfalfa haylage"]
if __name__ == "__main__":
    rows = []
    for label, price in [("A: DM-equivalent hay price (0.247 $/kg DM)", L.price_ton.copy()),
                         ("B: earlier basis (0.478 $/kg DM)", L.price_ton.copy())]:
        if label.startswith("B"): price[ia] = 195 / 1.0
        pk = L.price_kg_dm(price); base = None
        for m in (0.0, 0.10, 0.15, 0.20):
            x = solve(L, price_kg=pk, ndf_floor=0.28, min_alfalfa=m); s = stats(L, x, pk)
            base = s["iofc_cwt"] if base is None else base
            rows.append(dict(price_basis=label, min_alfalfa=f"{m:.0%}", alfalfa_price_usd_kg_dm=round(pk[ia], 3),
                             iofc_cwt=round(s["iofc_cwt"], 2), cost_vs_unconstrained=round(base - s["iofc_cwt"], 2),
                             ghg_intensity=round(s["ghg_intensity"], 4)))
    df = pd.DataFrame(rows); df.to_csv(OUTPUT / "Table5_alfalfa_cost.csv", index=False); print(df.to_string(index=False))
    # price at which alfalfa first enters the unconstrained 28% solution
    for p in (0.247, 0.20, 0.17, 0.15, 0.13, 0.11):
        price = L.price_ton.copy(); price[ia] = p * 907.185 * 0.45
        x = solve(L, price_kg=L.price_kg_dm(price), ndf_floor=0.28)
        print(f"alfalfa at {p:.3f} $/kg DM -> inclusion {x[ia]*100:.1f}%")
