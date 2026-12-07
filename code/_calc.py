"""
_calc.py -- Shared calculation functions (v1.1.0).

CORRECTION (v1.1.0): the Niu et al. (2018) US equation (Eq. 65) predicts methane YIELD
(g CH4/kg DMI), not methane energy (MJ/d). Daily methane mass is yield x DMI.
"""
import numpy as np
from _paths import (BW, MILK, FAT, PROT_MILK, TRUE_TO_CRUDE, NEM_COEF, NEL_PER_KG_MILK,
                    MILK_PRICE_CWT, GWP100_CH4, PREMIX_USD_PER_COW_DAY, KG_PER_CWT, NIU_COEF)

MP_CRUDE = PROT_MILK / TRUE_TO_CRUDE   # milk crude protein, % (Niu predictor "MP")


def ecm_kg(milk, fat_pct=FAT, tp_pct=PROT_MILK):
    """ECM (3.5% fat), Tyrrell and Reid (1965) as implemented by Niu et al. (2018):
    ECM = 0.327*milk + 12.95*fat yield + 7.65*true protein yield."""
    return 0.327 * milk + 12.95 * milk * fat_pct / 100 + 7.65 * milk * tp_pct / 100


def fpcm_kg(milk, fat_pct=FAT, tp_pct=PROT_MILK):
    """FPCM (Sjaunja et al., 1990; as reconsidered by Hall, 2023) - reported denominator."""
    return milk * (0.337 + 0.116 * fat_pct + 0.06 * tp_pct)


def ch4_yield(ndf_pct, ecm, bw=BW, fat_pct=FAT, mp_pct=MP_CRUDE):
    c = NIU_COEF
    return (c["b0"] + c["ndf"] * ndf_pct + c["ecm"] * ecm + c["mf"] * fat_pct
            + c["mp"] * mp_pct + c["bw"] * bw)


ECM = ecm_kg(MILK)
FPCM = fpcm_kg(MILK)
NE_MAINTENANCE = NEM_COEF * BW ** 0.75
NE_LACTATION = MILK * NEL_PER_KG_MILK
MILK_CWT = MILK / KG_PER_CWT
MILK_REVENUE_USD_PER_DAY = MILK_CWT * MILK_PRICE_CWT


def diet_stats(x, NDF, ADF, CP, NEL, PRICE, forage_mask=None, milk_price=None):
    x = np.asarray(x, dtype=float)
    ndf = float(NDF @ x); adf = float(ADF @ x); cp = float(CP @ x)
    nel = float(NEL @ x); price = float(PRICE @ x)
    dmi = (NE_MAINTENANCE + NE_LACTATION) / nel
    feed_cost_d = dmi * price + PREMIX_USD_PER_COW_DAY
    yld = ch4_yield(ndf * 100, ECM)                  # g CH4 / kg DMI
    ch4_g = yld * dmi                                 # g CH4 / d
    ch4_co2e_kg = ch4_g / 1000 * GWP100_CH4
    rev = MILK_CWT * (MILK_PRICE_CWT if milk_price is None else milk_price)
    iofc_d = rev - feed_cost_d
    out = dict(ndf=ndf, adf=adf, hemicellulose=ndf - adf, cp=cp, nel=nel, dmi=dmi,
               ch4_yield_g_kg_dmi=yld, ch4_g_d=ch4_g, ch4_co2e_kg_d=ch4_co2e_kg,
               ghg_intensity=ch4_co2e_kg / FPCM,
               feed_cost_d=feed_cost_d, feed_cost_cwt=feed_cost_d / MILK_CWT,
               iofc_d=iofc_d, iofc_cwt=iofc_d / MILK_CWT, milk_revenue_d=rev)
    if forage_mask is not None:
        out["forage_ndf"] = float((NDF * forage_mask) @ x)
    return out
