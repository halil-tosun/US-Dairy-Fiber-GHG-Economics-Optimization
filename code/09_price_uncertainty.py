"""
09_price_uncertainty.py (v1.1.0) -- Monte Carlo propagation of ingredient-price uncertainty (Reviewer 2).
Each ingredient price is multiplied by an independent U(0.8, 1.2) draw (N = 200, seed 42); the 5-ingredient
problem is re-solved at each NDF floor. Outputs distributions of IOFC, GHG intensity and the 28.0 -> 37.2%
IOFC difference. NOTE: ANOVA is not applicable (deterministic optimization, no replicated observations).
Produces output/Table8_price_uncertainty.csv and data/processed/mc_draws.csv
"""
import numpy as np, pandas as pd
from _paths import OUTPUT, DATA_PROCESSED, NDF_LIKE_FOR_LIKE, SEED
from _opt import Library, solve, stats
L = Library(); rng = np.random.default_rng(SEED); N = 200
if __name__ == "__main__":
    recs = []
    for d in range(N):
        mult = rng.uniform(0.8, 1.2, L.n); pk = L.price_kg_dm(L.price_ton * mult)
        for f in NDF_LIKE_FOR_LIKE:
            x = solve(L, price_kg=pk, ndf_floor=f, n_random=2)
            if x is None: continue
            s = stats(L, x, pk)
            recs.append(dict(draw=d, ndf_floor=f, iofc_cwt=s["iofc_cwt"], ghg=s["ghg_intensity"], dmi=s["dmi"],
                             alfalfa=x[L.I["Alfalfa haylage"]], cornsil=x[L.I["Corn silage"]], grasshay=x[L.I["Grass hay"]]))
    df = pd.DataFrame(recs); df.to_csv(DATA_PROCESSED / "mc_draws.csv", index=False)
    q = lambda s, p: s.quantile(p)
    out = df.groupby("ndf_floor").agg(iofc_median=("iofc_cwt", "median"), iofc_q05=("iofc_cwt", lambda s: q(s, .05)),
         iofc_q95=("iofc_cwt", lambda s: q(s, .95)), ghg_median=("ghg", "median"), ghg_q05=("ghg", lambda s: q(s, .05)),
         ghg_q95=("ghg", lambda s: q(s, .95)), alfalfa_share_mean=("alfalfa", "mean")).round(4)
    piv = df.pivot(index="draw", columns="ndf_floor", values="iofc_cwt"); gap = piv[NDF_LIKE_FOR_LIKE[0]] - piv[NDF_LIKE_FOR_LIKE[-1]]
    pg = df.pivot(index="draw", columns="ndf_floor", values="ghg"); gg = 100 * (pg[NDF_LIKE_FOR_LIKE[-1]] / pg[NDF_LIKE_FOR_LIKE[0]] - 1)
    out.to_csv(OUTPUT / "Table8_price_uncertainty.csv"); print(out.to_string())
    print(f"\nIOFC gap 28->37.2: median {gap.median():.2f}, 5-95% {gap.quantile(.05):.2f}-{gap.quantile(.95):.2f}; share of draws with gap>0: {(gap>0).mean():.2%}")
    print(f"GHG increase: median {gg.median():.1f}%, 5-95% {gg.quantile(.05):.1f}-{gg.quantile(.95):.1f}%")
    print("draws with any alfalfa >1% at 28:", (df[df.ndf_floor==.28].alfalfa>.01).mean(), " at 37.2:", (df[df.ndf_floor==.372].alfalfa>.01).mean())
