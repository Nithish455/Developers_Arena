"""These checks use the supplied dataset and small deliberately damaged examples."""
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
from src.sales_analysis import prepare_sales, analyze_sales, membership_test
from src.analysis_utils import data_quality

ROOT = Path(__file__).resolve().parents[1]


class SalesAnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = pd.read_csv(ROOT / 'data' / 'supermarket_sales.csv')
        cls.sales, cls.audit, cls.rejected = prepare_sales(cls.raw)

    def test_dataset_integrity(self):
        self.assertEqual(len(self.raw), 2000)
        self.assertEqual(len(self.sales), 2000)
        self.assertEqual(len(self.rejected), 0)
        self.assertTrue(self.sales.Invoice_ID.is_unique)

    def test_missing_schema(self):
        with self.assertRaises(ValueError):
            prepare_sales(self.raw.drop(columns='Total'))

    def test_invalid_values(self):
        sample = self.raw.head(4).copy()
        sample.loc[0, 'Quantity'] = -1
        sample.loc[1, 'Date'] = 'invalid'
        sample.loc[2, 'Total'] = np.nan
        clean, audit, rejected = prepare_sales(sample)
        self.assertEqual(len(clean), 1)
        self.assertEqual(len(rejected), 3)
        self.assertTrue(rejected.Reason.str.len().gt(0).all())

    def test_exact_duplicate(self):
        sample = pd.concat([self.raw.head(2), self.raw.head(1)], ignore_index=True)
        clean, audit, _ = prepare_sales(sample)
        self.assertEqual(len(clean), 2)
        self.assertEqual(audit['Exact duplicate rows'], 1)

    def test_conflicting_invoice_id(self):
        sample = self.raw.head(3).copy()
        sample.loc[1, 'Invoice_ID'] = sample.loc[0, 'Invoice_ID']
        clean, audit, rejected = prepare_sales(sample)
        self.assertEqual(len(clean), 1)
        self.assertEqual(audit['Conflicting invoice ID rows'], 2)

    def test_preserved_totals_and_flags(self):
        np.testing.assert_allclose(self.sales.Total.to_numpy(), self.raw.Total.to_numpy())
        self.assertEqual(int(self.sales.Reconciliation_Flag.sum()), 1999)
        self.assertAlmostEqual(self.sales.Total.sum(), 519280.69, places=2)

    def test_aggregation_reconciliation(self):
        result = analyze_sales(self.sales)
        for name, table in result.items():
            if name != 'weekday':
                self.assertAlmostEqual(table.Recorded_Total.sum(), self.sales.Total.sum(), places=2)
                self.assertEqual(table.Transactions.sum(), len(self.sales))
        self.assertEqual(result['products'].Recorded_Total.idxmax(), 'Health & Beauty')

    def test_membership_statistics(self):
        result = membership_test(self.sales)
        self.assertEqual(result['member_n'] + result['normal_n'], 2000)
        self.assertAlmostEqual(result['p'], .4407017612, places=6)
        self.assertLess(result['ci_low'], 0)
        self.assertGreater(result['ci_high'], 0)

    def test_quality_table(self):
        quality = data_quality(self.raw)
        self.assertEqual(len(quality), 14)
        self.assertEqual(quality.Missing.sum(), 0)


if __name__ == '__main__':
    unittest.main()
