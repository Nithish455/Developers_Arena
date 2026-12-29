"""Test reusable validation and reconcile all five projects against the supplied data."""
from pathlib import Path
import unittest
import numpy as np
import pandas as pd
from src.portfolio_utils import validate_rows, summary_stats, load_data

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
REPORTS = ROOT / 'reports'


class ValidationTests(unittest.TestCase):
    def test_schema_validation(self):
        with self.assertRaises(ValueError):
            load_data(DATA / 'house_prices.csv', ['Not_a_column'])

    def test_duplicates_invalid_and_conflicts(self):
        raw = pd.DataFrame({'id':['a','a','b','b','c','d','e'], 'amount':[1,1,2,3,-1,'bad',np.inf]})
        clean, rejected, audit = validate_rows(raw, ['id'], ['amount'], ['id'],
                                               rules=lambda d: d.amount < 0)
        self.assertEqual(clean.id.tolist(), ['a'])
        self.assertEqual(len(rejected), 6)
        self.assertEqual(audit['Conflicting key rows'], 2)
        self.assertEqual(audit['Exact duplicates'], 1)

    def test_optional_missing_and_negative_revision(self):
        raw = pd.DataFrame({'id':['NA','B','C'],'amount':[np.nan,-4,'bad']})
        clean, rejected, _ = validate_rows(raw, ['id'], ['amount'], ['id'],
                                           optional_numeric=['amount'])
        self.assertTrue(pd.isna(clean.iloc[0].amount))
        self.assertEqual(clean.iloc[1].amount, -4)
        self.assertEqual(rejected.id.tolist(), ['C'])

    def test_summary_mean_and_median(self):
        result = summary_stats(pd.DataFrame({'amount':[1,3,8,np.nan]}), ['amount'])
        self.assertEqual(result.loc['amount','mean'], 4)
        self.assertEqual(result.loc['amount','median'], 3)
        self.assertEqual(result.loc['amount','count'], 3)


class DatasetChecks(unittest.TestCase):
    def test_house_price_totals_and_grouping(self):
        raw = pd.read_csv(DATA / 'house_prices.csv')
        clean = pd.read_csv(DATA / 'house_prices_cleaned.csv')
        groups = pd.read_csv(REPORTS / 'house_prices_location.csv')
        self.assertEqual(len(clean), len(raw))
        self.assertTrue(clean.Property_ID.is_unique)
        self.assertTrue(np.allclose(clean.Price_per_area, clean.Price / clean.Area))
        self.assertEqual(groups.Properties.sum(), len(clean))
        self.assertAlmostEqual((groups.Mean_price * groups.Properties).sum(), clean.Price.sum(), places=4)

    def test_weather_coverage_and_thresholds(self):
        df = pd.read_csv(DATA / 'indian_weather_cleaned.csv', parse_dates=['date'])
        annual = pd.read_csv(REPORTS / 'indian_weather_annual_complete.csv')
        self.assertEqual(len(df), len(pd.read_csv(DATA / 'weather_daily.csv')))
        self.assertFalse(df.duplicated(['city','date']).any())
        self.assertEqual(df.city.nunique(), 50)
        self.assertTrue(df.Hot_day.eq(df.temperature_2m_max >= 40).all())
        self.assertTrue(df.Rain_day.eq(df.precipitation_sum >= 1).all())
        self.assertNotIn(2026, annual.Year.tolist())

    def test_covid_missing_and_revisions_preserved(self):
        options = dict(keep_default_na=False, na_values=[''])
        raw = pd.read_csv(DATA / 'WHO-COVID-19-global-data.csv', **options)
        df = pd.read_csv(DATA / 'covid_analysis_cleaned.csv', **options)
        self.assertEqual(len(df), len(raw))
        self.assertFalse(df.duplicated(['Country_code','Date_reported']).any())
        self.assertTrue(df.loc[df.Country.eq('Namibia'),'Country_code'].eq('NA').all())
        for col in ['New_cases','New_deaths']:
            self.assertEqual(df[col].isna().sum(), raw[col].isna().sum())
            self.assertEqual((df[col]<0).sum(), (raw[col]<0).sum())
        group = df.groupby('Date_reported').New_cases.sum(min_count=1)
        weekly = pd.read_csv(REPORTS / 'covid_analysis_weekly.csv', index_col=0)
        # Weekly reported case counts must equal sum of reported increments.
        self.assertTrue(np.allclose(group, weekly.Reported_cases, equal_nan=True))

    def test_social_engagement_reconciliation(self):
        df = pd.read_csv(DATA / 'social_media_cleaned.csv')
        self.assertEqual(len(df), len(pd.read_csv(DATA / 'social_media_viral_content_dataset.csv')))
        self.assertTrue(df.post_id.is_unique)
        self.assertTrue(df.Interactions.eq(df.likes + df.comments + df.shares).all())
        self.assertTrue(np.allclose(df.Calculated_engagement, df.Interactions / df.views))
        self.assertEqual(df.Rate_mismatch.sum(), 0)


if __name__ == '__main__':
    unittest.main()
