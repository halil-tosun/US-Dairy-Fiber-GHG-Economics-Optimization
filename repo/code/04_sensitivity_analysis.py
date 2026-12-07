"""
04_sensitivity_analysis.py (v1.1.0) -- ingredient price +/-20% and milk price +/-10%; re-solves the
28.0% and 37.2% NDF-floor diets. Reports the IOFC gap and the GHG-intensity change.
Produces output/Table4_price_sensitivity.csv
"""
import pandas as pd
from _paths import OUTPUT, MILK_PRICE_CWT
from _opt import Library, solve, stats
L = Library()

def endpoints(price_ton, milk_price=None):
    pk = L.price_kg_dm(price_ton); r = {}
    for f in (0.28, 0.372):
        x = solve(L, price_kg=pk, ndf_floor=f, milk_price=milk_price); s = stats(L, x, pk, milk_price); r[f] = s
    return (r[0.28]["iofc_cwt"] - r[0.372]["iofc_cwt"],
            100 * (r[0.372]["ghg_intensity"] / r[0.28]["ghg_intensity"] - 1),
            r[0.28]["share_alf"] if "share_alf" in r[0.28] else None)

if __name__ == "__main__":
    base_gap, base_g, _ = endpoints(L.price_ton)
    print(f"Baseline gap ${base_gap:.2f}/cwt; GHG +{base_g:.1f}%")
    rows = []
    for i, n in enumerate(L.names):
        lo, hi = L.price_ton.copy(), L.price_ton.copy(); lo[i] *= .8; hi[i] *= 1.2
        a, ga, _ = endpoints(lo); c, gc, _ = endpoints(hi)
        rows.append(dict(input_perturbed=f"{n} price (+/-20%)", iofc_gap_minus=round(a, 2), iofc_gap_plus=round(c, 2),
                         ghg_increase_pct_minus=round(ga, 1), ghg_increase_pct_plus=round(gc, 1)))
    a, ga, _ = endpoints(L.price_ton, MILK_PRICE_CWT * .9); c, gc, _ = endpoints(L.price_ton, MILK_PRICE_CWT * 1.1)
    rows.append(dict(input_perturbed="Milk price (+/-10%)", iofc_gap_minus=round(a, 2), iofc_gap_plus=round(c, 2),
                     ghg_increase_pct_minus=round(ga, 1), ghg_increase_pct_plus=round(gc, 1)))
    df = pd.DataFrame(rows); df.to_csv(OUTPUT / "Table4_price_sensitivity.csv", index=False); print(df.to_string(index=False))
