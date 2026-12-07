"""
08_intake_compensation_bounds.py (v1.1.0) -- bounding analysis for Reviewer 1, comment 7.
The primary model assumes the cow raises DMI enough to hold milk yield constant on lower-energy-density diets.
Here the cow achieves only a fraction c of the extra intake needed relative to the 28.0% NDF diet;
the energy shortfall reduces milk at 0.74 Mcal NEL/kg (composition constant, no body-reserve mobilization).
Methane = predicted yield (g/kg DMI, recomputed with the reduced ECM) x realized DMI.
Produces output/Table7_intake_compensation_bounds.csv
"""
import json
import pandas as pd
from _paths import DATA_PROCESSED, OUTPUT, NEL_PER_KG_MILK, PREMIX_USD_PER_COW_DAY, MILK_PRICE_CWT, KG_PER_CWT, FAT, PROT_MILK, MILK
from _calc import ecm_kg, fpcm_kg, ch4_yield, NE_MAINTENANCE, GWP100_CH4
fr = json.load(open(DATA_PROCESSED / "frontier_5ingredient.json"))
base = fr[0]; rows = []
for c in (1.0, 0.75, 0.5, 0.25):
    for f in fr:
        if f["ndf_floor"] not in (0.28, 0.32, 0.34, 0.36, 0.372): continue
        dmi = base["dmi"] + c * (f["dmi"] - base["dmi"])
        milk = min(MILK, (dmi * f["nel"] - NE_MAINTENANCE) / NEL_PER_KG_MILK)
        pr = f["feed_cost_d"] - f["dmi"] * (f["feed_cost_d"] - PREMIX_USD_PER_COW_DAY) / f["dmi"]  # premix
        price_kg = (f["feed_cost_d"] - PREMIX_USD_PER_COW_DAY) / f["dmi"]
        cost = dmi * price_kg + PREMIX_USD_PER_COW_DAY
        rev = milk / KG_PER_CWT * MILK_PRICE_CWT
        ecm = ecm_kg(milk); fp = fpcm_kg(milk)
        yld = ch4_yield(f["ndf"] * 100, ecm); ch4 = yld * dmi
        rows.append(dict(intake_compensation=c, ndf_floor=f["ndf_floor"], dmi=round(dmi, 2), milk_kg_d=round(milk, 1),
                         iofc_usd_cow_d=round(rev - cost, 2), iofc_cwt=round((rev - cost) / (milk / KG_PER_CWT), 2),
                         ghg_intensity=round(ch4 / 1000 * GWP100_CH4 / fp, 4)))
df = pd.DataFrame(rows); df.to_csv(OUTPUT / "Table7_intake_compensation_bounds.csv", index=False)
print(df.to_string(index=False))
