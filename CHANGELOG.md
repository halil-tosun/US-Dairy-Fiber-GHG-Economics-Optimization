# CHANGELOG

## Version 1.1.1 (second revision, December 2026)
- Figure 2 annotation corrected: total forage reaches its 65% maximum, and corn silage falls below its 45% cap, at 34.8% dietary NDF
  (previously labelled "about 34.5% NDF"). Verified by bisection on the NDF floor with the existing optimizer.
- Scenario C of the ingredient-library comparison relabelled: it differs from scenario B only in the forage-sourced NDF minimum
  (15% instead of 20%). The total NDF minimum of 25% in the earlier label was redundant at fixed total NDF and was never applied.
- No numerical result changed: all output tables are reproduced identically (script `run_all.py`).

## Version 1.1.0 (revision, November 2026)

### Corrected
- **Methane equation.** The Niu et al. (2018) US equation (Eq. 65) predicts methane yield in g CH4/kg DMI. v1.0.0
  treated the output as MJ CH4/d and divided by 55.65 MJ/kg. Daily methane is now yield x DMI (g/d). GHG intensity
  at 28.0% -> 37.2% NDF changes from 0.2450 -> 0.2599 to 0.2975 -> 0.3492 kg CO2e/kg FPCM (+6.1% -> +17.4%).
  IOFC results are unaffected.
- **Methane predictors.** ECM now uses Niu's definition (7.65 x true protein yield); the protein predictor is milk
  crude protein (true protein / 0.93).
- **Alfalfa price.** NASS price is for dry hay (87% DM). It is converted to a DM-equivalent price (0.247 $/kg DM)
  and applied to haylage (45% DM). The earlier basis (0.478 $/kg DM) is retained as a sensitivity scenario (Table 5).
- **Table 6.** Both libraries now use identical constraints (forage-NDF >= 20%, no 25% total-NDF minimum) and
  identical NDF points (equality constraint). The v1.0.0 constraints are kept as scenario C to isolate their effect.
  The mislabelled "41.7% unconstrained" row (realized NDF was 38.3% under v1.0.0 constraints) is removed.
- Reference NDF points are now computed (script 02): lowest permitted NDF 24.4%, unconstrained cost-minimizing 24.8%.
  The 28.0% start of the sweep is a scenario boundary, not a computed minimum.
- Sensitivity script no longer hard-codes milk yield; alfalfa script uses multi-start solves with feasibility checks.
- All scripts now share one optimizer (`_opt.py`).

### Added
- `08_intake_compensation_bounds.py` (Table 7), `09_price_uncertainty.py` (Table 8, Monte Carlo, N = 200),
  Figure 3, box-whisker overlay in Figure 1, methane benchmarking rows in Table 3 and a 60-70% sensitivity
  range for the lactating-cow share of whole-farm feed cost.

---


All notable changes to this reproducibility package will be documented in
this file.

The format is inspired by *Keep a Changelog* and follows semantic
versioning where appropriate.

---

## Version 1.0.0 (Initial Public Release)

### Added
- Complete Python source code for the constrained nonlinear optimization
  pipeline: diet formulation (`02_diet_optimization.py`), external
  validation against published benchmarks (`03`), price-sensitivity
  ("tornado") analysis (`04`), the minimum-alfalfa-inclusion cost
  analysis (`05`), the seven-ingredient byproduct-feed robustness check
  (`06`), and Figures 1-2 (`07`).
- Supplementary, formula-auditable Excel workbook
  (`excel_model/dairy_ghg_economics_model.xlsx`) implementing the same
  calculations for cell-by-cell inspection, with its own README.
- Ingredient composition and price library (`data/raw/ingredient_library.csv`)
  and external validation benchmark data (`data/raw/external_benchmarks.csv`).
- All six result tables (`output/Table1-6*.csv`) and both figures
  (`figures/Figure1-2*.png`, 300 DPI).
- README.md with repository overview and usage instructions.
- CODEBOOK.md describing the analytical workflow, the methane and
  economic equations, and the script-to-output correspondence.
- DATA_DESCRIPTION.md documenting data sources, provenance, and
  variable-level definitions.
- REPRODUCIBILITY_CHECKLIST.md.
- Replication_Guide.md with complete, step-by-step replication
  instructions.
- CITATION.cff and .zenodo.json for software citation and Zenodo
  metadata.
- LICENSE, requirements.txt, environment.yml, .gitignore.

### Reproducibility
- One-command Python workflow via `run_all.py` (7 scripts, well under
  one minute).
- All figures rendered at 300 DPI.
- Every statistic reported in the accompanying manuscript's Tables 1-5
  and Figures 1-2 was independently regenerated from this package and
  confirmed to match exactly (or within documented floating-point/solver
  tolerance) prior to release; see `docs/REPRODUCIBILITY_CHECKLIST.md`,
  "Internal Consistency Checks".
- Repository organized to remain valid regardless of eventual journal,
  manuscript title, or submission outcome.
- A single, minor ($0.01/cwt) numerical difference between this
  package's Table 6 and the manuscript's Table 6, attributable to
  SLSQP solver reinitialization order across a refactor rather than to
  any methods discrepancy, was identified during package preparation
  and is documented transparently in
  `docs/REPRODUCIBILITY_CHECKLIST.md`.
- Cross-checking this package against the manuscript also caught two
  display-only rounding slips in the manuscript's hand-transcribed
  Table 1 (soybean meal and soybean hull price per kg DM); the
  manuscript has been corrected to match this package's
  programmatically computed values. See
  `docs/REPRODUCIBILITY_CHECKLIST.md`, "A Corrected Manuscript Error,
  Caught by This Package."

### Notes
The Zenodo DOI: https://doi.org/10.5281/zenodo.21900057

The manuscript's own DOI (once published) will be added to this file and to
the citation metadata files at that time.
