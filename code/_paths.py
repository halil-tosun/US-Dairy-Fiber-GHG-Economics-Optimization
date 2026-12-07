"""
_paths.py -- Shared path configuration and constants for this repository (v1.1.0).
Not run directly. Imported by every numbered script in code/.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
OUTPUT = ROOT / "output"
FIGURES = ROOT / "figures"
for p in (DATA_PROCESSED, OUTPUT, FIGURES):
    p.mkdir(parents=True, exist_ok=True)

# ---- Fixed animal / production assumptions (held constant across diet scenarios) ----
BW = 650.0                 # body weight, kg
MILK = 38.0                # milk yield, kg/d
FAT = 3.8                  # milk fat, %
PROT_MILK = 3.1            # milk TRUE protein, %
TRUE_TO_CRUDE = 0.93       # true protein = 0.93 x crude protein (Niu et al., 2018)
NEM_COEF = 0.080           # NEmaintenance coefficient, Mcal/kg BW^0.75
NEL_PER_KG_MILK = 0.74     # NEL per kg milk, Mcal/kg
MILK_PRICE_CWT = 21.00     # USD/cwt
PREMIX_USD_PER_COW_DAY = 0.55
LB_PER_KG = 1.0
KG_PER_CWT = 45.359237

# ---- Methane / GWP constants ----
GWP100_CH4 = 27.9          # kg CO2e/kg CH4 (IPCC AR6, 2021)
NIU_RMSPE = 0.186          # RMSPE of Niu et al. (2018) US methane-yield equation (Eq. 65), fraction of observed mean
# Niu et al. (2018) US regional CH4 YIELD equation (Eq. 65, Suppl. Table S2), response in g CH4/kg DMI:
#   yield = 13.3 + 0.118*NDF - 0.130*ECM + 2.20*MF - 1.71*MP + 0.00521*BW
# NDF: dietary NDF (% DM); ECM: kg/d; MF: milk fat (%); MP: milk CRUDE protein (%); BW: kg.
# NOTE: coefficients must be verified by the authors against Suppl. Table S2 of Niu et al. (2018).
NIU_COEF = dict(b0=13.3, ndf=0.118, ecm=-0.130, mf=2.20, mp=-1.71, bw=0.00521)

# ---- Optimization bounds ----
CP_MIN, CP_MAX = 0.160, 0.185
FORAGE_MIN, FORAGE_MAX = 0.35, 0.65
FORAGE_NDF_MIN = 0.20      # forage-sourced NDF minimum (same in 5- and 7-ingredient analyses)
SINGLE_FORAGE_CAP = 0.45
CORNGRAIN_CAP = 0.40
SBM_CAP = 0.20
DDGS_CAP = 0.20
SOYHULLS_CAP = 0.20

# ---- NDF scenario points ----
NDF_POINTS = [0.28, 0.30, 0.32, 0.322, 0.34, 0.35, 0.36, 0.37, 0.372]
NDF_FLOOR_POINTS = NDF_POINTS     # backward-compatible name
NDF_LIKE_FOR_LIKE = [0.28, 0.30, 0.32, 0.34, 0.36, 0.372]

SEED = 42
