# Portfolio overview

The goal is to use Python to turn raw datasets into understandable results and practical recommendations. The notebooks are independent, but the shared code avoids repeating the same loading, validation, summary, visualization and reporting steps.

| Project | Rows supplied | Statistical methods | Key result |
|---|---:|---|---|
| Supermarket | 2,000 | Mean, median, Pearson correlation, daily/monthly trends, Welch test | Conditional invoice reconciliation flags require investigation before financial use |
| House prices | 300 | Mean, median, Pearson/Spearman correlation, age/size patterns, Kruskal–Wallis | Area–price Pearson correlation 0.796 |
| Indian weather | 127,650 | Mean, median, Pearson correlation, monthly and seasonal trends, paired Wilcoxon test | Sampled city-day mean temperature 24.23°C |
| COVID-19 | 87,120 | Mean, median, Pearson correlation, weekly trends, reporting coverage | Missing increments: 38.4% cases and 56.3% deaths |
| Social media | 2,000 | Mean, median, Pearson/Spearman correlation, monthly/weekday patterns, Kruskal–Wallis | Median post engagement 8.45%; view-weighted engagement 7.47% |

All analyses rely on the supplied records. The conclusions describe the sample rather than claiming causal effects or guaranteed business results. The project folders follow the GitHub structure in the brief.
