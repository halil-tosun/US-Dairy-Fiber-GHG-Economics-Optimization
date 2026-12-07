"""
02_diet_optimization.py (v1.1.0)

Primary 5-ingredient analysis. (a) Establishes three reference quantities that were previously
asserted rather than computed: the lowest total NDF permitted by the stated constraints, the
unconstrained cost-minimizing NDF, and (b) solves the IOFC-maximizing diet at each scenario NDF
FLOOR (28.0-37.2% DM). The 28.0% start of the sweep is a scenario boundary, not a computed minimum.
Outputs: output/Table2_diet_composition_frontier.csv, output/NDF_reference_points.csv,
data/processed/frontier_5ingredient.json
"""
import json
import pandas as pd
from _paths import DATA_PROCESSED, OUTPUT, NDF_POINTS
from _opt import Library, solve, stats

L = Library(seven=False)

if __name__ == "__main__":
    ref = []
    for label, kw in [("Lowest NDF permitted by constraints", dict(objective="min_ndf")),
                      ("Unconstrained cost-minimizing diet", dict())]:
        x = solve(L, **kw); s = stats(L, x)
        ref.append(dict(quantity=label, ndf_pct=round(s["ndf"] * 100, 2), iofc_cwt=round(s["iofc_cwt"], 3),
                        ghg_intensity=round(s["ghg_intensity"], 4)))
    pd.DataFrame(ref).to_csv(OUTPUT / "NDF_reference_points.csv", index=False)
    print(pd.DataFrame(ref).to_string(index=False))

    frontier = []
    for f in NDF_POINTS:
        x = solve(L, ndf_floor=f)
        assert x is not None, f"No feasible solution at NDF floor {f}"
        s = stats(L, x)
        frontier.append(dict(ndf_floor=f, **s, **{f"share_{n}": round(float(v), 4) for n, v in zip(L.names, x)}))
    df = pd.DataFrame(frontier)
    df.to_csv(OUTPUT / "Table2_diet_composition_frontier.csv", index=False)
    with open(DATA_PROCESSED / "frontier_5ingredient.json", "w") as fh:
        json.dump(frontier, fh, indent=2, default=float)
    print(df[["ndf_floor", "ghg_intensity", "iofc_cwt", "dmi", "ch4_yield_g_kg_dmi", "ch4_g_d", "cp"]
             + [f"share_{n}" for n in L.names]].round(4).to_string(index=False))
    gap = frontier[0]["iofc_cwt"] - frontier[-1]["iofc_cwt"]
    pct = 100 * (frontier[-1]["ghg_intensity"] / frontier[0]["ghg_intensity"] - 1)
    print(f"\nIOFC gap = ${gap:.2f}/cwt; GHG intensity increase = {pct:.1f}%")
