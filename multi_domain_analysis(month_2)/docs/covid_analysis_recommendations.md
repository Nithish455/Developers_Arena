# Findings and recommendations

## Findings
- The table covers 240 country/territory codes and 87,120 country-week rows.
- 38.4% of weekly case increments and 56.3% of death increments were missing.
- In the last supplied week (2026-12-13), 21.7% of country rows reported cases and 10.8% reported deaths.
- For India, 272 weeks contain both increments; their descriptive Pearson r is 0.811.

## Recommendations
- Always show reporting coverage beside weekly trends; investigate apparent declines in coverage before interpretation.
- Preserve revisions and missing values; use the latest cumulative snapshot per country rather than summing snapshots.
- Confirm changes in reporting definitions and compare only compatible periods before using the series for public-health planning.

## Limitations
- WHO reported counts depend on case definitions, testing and reporting completeness. Missing does not establish zero.
- Cumulative counts may be revised, and weekly case/death correlation is not a measure of individual fatality risk.