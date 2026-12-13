# Bayesian Spatial Mapping of Child Mortality Risk: Cote d'Ivoire (BYM Model)

*Media Marcel Bakayoko. Geospatial Data / GeoAI / M&E Expert*

## Research Question
Which territories exhibit a statistically significant excess of child mortality risk, beyond
what raw rate rankings can tell us, once spatial correlation between neighboring districts and
sampling uncertainty are properly accounted for ?

## Data
- **DHS Cote d'Ivoire 2021** (DHS-8) : individual-level birth history microdata, aggregated and
  survey-weighted at the districtal level (14 administrative districts).
- **GADM 4.1 (level 1)** : administrative boundaries and spatial adjacency structure (Queen
  contiguity, via `libpysal`).

## Methods

Four complementary approaches were implemented and compared :

1. **SMR (Standardized Mortality Ratio)** : observed deaths divided by expected deaths under the
   national average rate. No spatial or statistical correction.
2. **SAR (Spatial Autoregressive / Spatial Lag Model)** : linear regression on aggregated rates,
   with a spatially lagged dependent variable (`rho * W * y`), estimated via Maximum Likelihood
   (`spreg.ML_Lag`).
3. **SEM (Spatial Error Model)** : linear regression with spatially correlated error term
   (`lambda * W * u`), estimated via Maximum Likelihood (`spreg.ML_Error`).
4. **BYM (Besag-York-Mollie, 1991)** : hierarchical Bayesian model for count data (Poisson
   likelihood), combining a structured spatial random effect (ICAR parametrization) and an
   unstructured (i.i.d.) random effect. Implemented in PyMC (NUTS sampler).

Covariates used in SAR/SEM : percentage of households in the two poorest wealth quintiles,
percentage of mothers with no education, percentage of rural population (all aggregated from
DHS individual microdata at the districtal level).

## Key Results

National crude child mortality rate : **65.5 per 1,000 live births**.

**Three districts show a statistically significant excess risk** (95% credible interval entirely
above 1, from the BYM model) :

| District | BYM Relative Risk | 95% CI |
|---|---|---|
| Denguélé | 1.51 | [1.24, 1.80] |
| Woroba | 1.46 | [1.18, 1.77] |
| Montagnes | 1.30 | [1.05, 1.58] |

SAR model : spatial autocorrelation coefficient rho = 0.345 (pseudo-R2 = 0.646) - moderate
positive spatial dependence on the outcome.

SEM model : spatial error coefficient lambda = -0.035 (pseudo-R2 = 0.606) - negligible residual
spatial autocorrelation once covariates are included, suggesting that most of the spatial
pattern is explained by the observable covariates (poverty, maternal education, rurality)
rather than unobserved spatially structured factors.

**Methodological note** : SMR and BYM estimates are closely aligned in this dataset (see
`reports/figures/model_comparison_plot.png`), because districtal sample sizes are large enough
(approx. 450-1,080 births per district) that Bayesian shrinkage has a limited effect. BYM would
provide a larger correction in settings with smaller administrative units or sparser data (e.g.
district-level analysis), which is a relevant consideration for future extensions of this work.

## Why BYM is the methodologically preferred model for this outcome

SAR and SEM are linear regression models appropriate for continuous outcomes. Child mortality
counts are a Poisson-distributed count process with strong small-area variance instability,
which BYM addresses directly through its hierarchical structure and borrowing of strength from
neighboring areas. SAR/SEM remain useful as a robustness check and to quantify how much of the
spatial pattern is explained by observed covariates versus residual spatial structure.

## Limitations
- Only 14 spatial units (Ivorian DHS districts) : statistical power for BYM increases with more
  units. A request to extend this analysis to six additional West African countries (Benin,
  Burkina Faso, Cameroon, Ghana, Mali, Senegal) has been submitted to the DHS Program and is
  under review.
- DHS GPS cluster coordinates are randomly displaced to protect respondent confidentiality ;
  analysis is therefore conducted at the districtal level, not at exact cluster locations.
- Without a C/C++ compiler available on the execution machine, MCMC sampling ran in pure-Python
  mode (PyTensor), substantially slower than with native compilation. Functional, but a relevant
  constraint for the planned multi-country extension (longer compute time expected).

## Reproducibility
```bash
pip install -r requirements.txt
python src/01_prepare_data.py
python src/02_spatial_weights.py
python src/03_bym_model.py
python src/04_mapping.py
python src/05_model_comparison.py
python src/06_atlas.py
```

## Author
Media Marcel Bakayoko. Geospatial Data / Agri-Data / GeoAI / M&E Expert.

## Data License
DHS Program : academic/research use under the DHS data use agreement, redistribution of
individual-level microdata prohibited (only district-level aggregates are versioned here). GADM
4.1 : free for non-commercial use.
