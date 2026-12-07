"""
03_external_benchmarking.py (v1.1.0; formerly 03_external_validation.py)
Plausibility comparison (NOT independent validation) of model outputs with published benchmarks.
Produces output/Table3_external_benchmarking.csv
"""
import json
import pandas as pd
from _paths import DATA_RAW, DATA_PROCESSED, OUTPUT
fr = json.load(open(DATA_PROCESSED / "frontier_5ingredient.json"))
b = pd.read_csv(DATA_RAW / "external_benchmarks.csv").set_index("quantity")
v = lambda k, c="benchmark_value": b.loc[k, c]
rng = lambda key: (min(f[key] for f in fr), max(f[key] for f in fr))
fc = rng("feed_cost_cwt"); share = v("Lactating-cow share of whole-farm feed expenditure")
lo, hi = b.loc["Lactating-cow share range tested", ["benchmark_low", "benchmark_high"]]
rows = [
 ("Dietary NDF, %DM", "28.0-37.2 (imposed by design)", f"{v('Dietary NDF')} +/- {v('Dietary NDF','benchmark_sd')}", "Range imposed by design; overlaps published mean"),
 ("Forage-sourced NDF, %DM", "20.0 (imposed minimum)", ">= 19-21 (guidance)", "Constraint set at published guidance; peNDF not modeled"),
 ("Dietary CP, %DM", "16.0 (lower bound in all solutions)", f"{v('Dietary CP')} +/- {v('Dietary CP','benchmark_sd')}", "Set by constraint; not independent"),
 ("DMI, kg/d", f"{rng('dmi')[0]:.1f}-{rng('dmi')[1]:.1f} (energy-balance derived)", f"{v('DMI')} +/- {v('DMI','benchmark_sd')}", "Plausible; intake capacity not tested"),
 ("Body weight, kg", "650 (fixed input)", f"{v('Body weight')} +/- {v('Body weight','benchmark_sd')}", "Input, not a model output"),
 ("CH4 yield, g/kg DMI", f"{rng('ch4_yield_g_kg_dmi')[0]:.1f}-{rng('ch4_yield_g_kg_dmi')[1]:.1f}", "18.2 +/- 3.71 (Niu et al., 2018, US records)", "Within one SD of observed US mean"),
 ("CH4 production, g/d", f"{rng('ch4_g_d')[0]:.0f}-{rng('ch4_g_d')[1]:.0f}", "340 +/- 109 (Niu et al., 2018, US records; mean milk 28 kg/d)", "Higher, consistent with 38 kg/d milk and higher DMI"),
 ("Feed cost, $/cwt (lactating-cow ration)", f"{fc[0]:.2f}-{fc[1]:.2f}", "n/a (different accounting scope)", "Not comparable directly"),
 (f"Feed cost, $/cwt (rescaled assuming {share:.0%} lactating share)", f"{fc[0]/share:.2f}-{fc[1]/share:.2f}", f"{v('Whole-farm feed cost','benchmark_low'):.2f}-{v('Whole-farm feed cost','benchmark_high'):.2f} (USDA FSA/DMC; FBFM)", "Overlap depends on the 65% assumption"),
 (f"Feed cost, $/cwt (lactating share {lo:.0%} to {hi:.0%})", f"{fc[0]/hi:.2f}-{fc[1]/lo:.2f}", f"{v('Whole-farm feed cost','benchmark_low'):.2f}-{v('Whole-farm feed cost','benchmark_high'):.2f}", "Sensitivity of the rescaling"),
]
df = pd.DataFrame(rows, columns=["quantity", "model_value", "published_benchmark", "assessment"])
df.to_csv(OUTPUT / "Table3_external_benchmarking.csv", index=False); print(df.to_string(index=False))
