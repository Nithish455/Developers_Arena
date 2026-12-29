# Data dictionary and validation notes

Source: instructor-supplied supermarket_sales (1).csv, copied byte-for-byte to data/supermarket_sales.csv. Currency and real/simulated provenance were not specified.

| Field | Meaning |
|---|---|
| Invoice_ID | Transaction identifier |
| Branch | Branch label; not a unique city/store mapping |
| City | City label |
| Customer_Type | Member or Normal transaction |
| Gender | Recorded gender category |
| Product_Line | Broad product category, not an individual SKU |
| Unit_Price | Unit price in unspecified currency |
| Quantity | Number of units |
| Tax | Recorded tax field; calculation not documented |
| Total | Original recorded transaction amount |
| Date | Transaction date |
| Time | Transaction time |
| Payment | Payment method |
| Rating | Recorded customer rating |
| Hour, Month, Weekday | Time fields derived during cleaning |
| Calculated_Total | Conditional check: Unit_Price × Quantity + Tax |
| Total_Difference | Recorded total minus calculated total |
| Reconciliation_Flag | Absolute difference above 0.01 |

Validation rejects missing/unparseable values, non-finite numbers, invalid quantity, amount or rating ranges and conflicting invoice IDs. Exact duplicates keep the first copy. Reconciliation flags do not cause exclusion, because the source formula is not documented. Separate reasons can overlap in the audit; total exclusions count each row once.

## Additional projects

Original files retain their source columns and values. These are the main analysis variables.

### House prices (house_prices.csv)
- Property_ID: unique property record identifier.
- Area, Bedrooms, Bathrooms, Age: property characteristics (area and age units follow the dataset; area unit and currency unspecified).
- Location, Property_Type: categorical property labels.
- Price: supplied property price in dataset units.
- Derived: Price_per_area = Price / Area; Age_group and Area_group = age bands and area quartiles.

### Indian weather (weather_daily.csv)
- date, city: observation date and city; together identify a record.
- temperature_2m_max/min/mean, apparent_temperature_max: daily temperatures in °C.
- precipitation_sum, precipitation_hours: precipitation depth (mm) and hours.
- relative_humidity_2m_mean: relative humidity (%).
- wind_speed_10m_max, wind_direction_10m_dominant: wind measures; wind-speed units follow the source.
- shortwave_radiation_sum, et0_fao_evapotranspiration, weather_code: supplied weather measures and code.
- Derived: Year, Month, Season, Hot_day (maximum temperature >= 40°C), Rain_day (precipitation >= 1 mm), Heavy_rain_day (precipitation >= 64.5 mm). These are analytical screening thresholds only.

### WHO COVID-19 (WHO-COVID-19-global-data.csv)
- Date_reported: reporting-week date; Country_code, Country and WHO_region identify geography.
- New_cases, New_deaths: reported weekly increments; negatives are reporting corrections and blanks remain missing.
- Cumulative_cases, Cumulative_deaths: snapshots through the reporting date, not weekly incidence.
- Derived: Year and Month; missing WHO_region labels are marked Unspecified for grouping.
- Reporting coverage: nonmissing increment count divided by country-week rows for that week.

### Social media (social_media_viral_content_dataset.csv)
- post_id: unique post identifier; post_datetime: supplied timestamp (all midnight).
- platform, content_type, topic, language, region, hashtags: description of the post.
- views, likes, comments, shares: supplied action counts.
- engagement_rate: supplied per-view rate; sentiment_score: supplied sentiment metric; is_viral: supplied binary label.
- Derived: Interactions = likes + comments + shares; Calculated_engagement = Interactions / views; Engagement_percent = 100 × Calculated_engagement; Rate_mismatch compares the calculated rate with the supplied rounded rate. More_than_one_interaction_per_view flags rates above 100%. Month and Weekday derived from post_datetime.
- View-weighted engagement (%) = 100 × summed interactions / summed views, not the unweighted average of individual rates.

The provenance of the non-WHO datasets and exact measurement definitions are not independently verified. Original CSVs are provided for reference.
