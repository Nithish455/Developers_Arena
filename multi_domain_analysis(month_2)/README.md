# Multi-Domain Data Analysis Portfolio

Five independent Jupyter notebooks explore five supplied datasets. Each notebook follows the same process: explore the data, validate and clean it, calculate statistics, create charts, explain the findings and export reports. The original CSV files are included, so no extra downloads are needed.

## Projects

| Notebook | Domain | Analysis |
|---|---|---|
| 01_supermarket_sales.ipynb | Retail | Product performance, recorded transaction totals, payment methods, customer groups, daily and monthly sales |
| 02_house_prices.ipynb | Property | Price distribution, location and property-type comparison, size and age patterns |
| 03_indian_weather.ipynb | Weather | Temperature, seasonal rainfall, city comparisons, extreme observations |
| 04_covid_analysis.ipynb | Healthcare | WHO weekly reporting, trends, reporting completeness, India case/death association |
| 05_social_media.ipynb | Social media | Views, likes, comments, shares, engagement, platforms, content and posting days |

The supplied house-price file is used instead of the example student-performance dataset in the original brief. The two specialized projects use healthcare and social media.

## Run in Jupyter Notebook on Windows

1. Extract the ZIP, open the portfolio folder and type cmd in File Explorer's address bar to open a terminal there.
2. Install the required libraries once:

       python -m pip install -r requirements.txt

3. Start Jupyter Notebook:

       python -m notebook

4. Open the notebooks folder and select any notebook.
5. Use Run > Run All Cells (or the equivalent Restart Kernel and Run All command). The existing outputs are included; running the notebook regenerates its charts and reports.

Each notebook can run on its own, in any order. Keep the data and src folders next to notebooks. No hard-coded drive paths or internet downloads are required during analysis. If Python is not recognized in the terminal, check the Python interpreter installation and PATH.

## Folder structure

- data/ — five original CSVs, cleaned datasets and rejected-row audit files.
- notebooks/ — five notebooks with code, explanations and saved results.
- src/ — reusable data checks, analysis, plotting, dashboard and reporting functions.
- visualizations/ — saved PNG figures, grouped by project.
- reports/ — five PDF reports, five offline HTML dashboards and CSV statistical tables.
- docs/ — data dictionary, recommendations, portfolio overview and testing evidence.
- presentation/ — suggested presentation outline and demo plan.
- tests/ — automated checks for data and calculations.
- requirements.txt — Python dependencies.

The CSV audit counts may overlap (a row can have several problems). Rejected rows remain available separately rather than being silently deleted. For these supplied files, no rows failed the chosen required-field/range checks; important quality flags are still recorded.

## Key analytical limitations

- Supermarket: recorded invoice totals are not verified revenue. 1,999 of 2,000 differ from Unit_Price × Quantity + Tax by more than 0.01, under an assumed formula. Currency and source definitions are unspecified.
- House prices: currency, area units, dates and provenance are unspecified. Trends are cross-sectional, not time-series forecasts.
- Indian weather: observations cover 50 cities, not an area-weighted national climate average. The last supplied year is incomplete; thresholds are exploratory.
- WHO COVID-19: missing weekly counts are not zero; negative corrections are retained. Country code NA means Namibia. The latest cumulative snapshot is not the sum of historical snapshots.
- Social media: actions per view are not unique-person engagement. All supplied timestamps lack within-day variation; hourly analysis is not supported.

## Efficiency and testing

The project uses reusable validation, summary, plotting and reporting helpers. Vectorised pandas operations replace unnecessary row-by-row loops, grouped tables are calculated once and reused in charts and dashboards, and categorical columns reduce repeated text storage. The retail notebook also includes a timing comparison with equal-result verification.

From the portfolio root, run:

    python -m unittest discover -s tests -v

See docs/testing_evidence.txt for the recorded test output. Notebook cells were executed sequentially using Python and outputs were saved in Jupyter notebook format. Re-run them in your own Jupyter session for local evidence. Dashboards are stand-alone HTML files; open them in a browser without a server.

## Submission

The folder is ready to use as a GitHub repository. A GitHub repository has not been published. The presentation outline is included as a guide for the separate slide deck and demo; no recorded demo is included.
