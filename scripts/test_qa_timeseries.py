import tempfile
import unittest
from pathlib import Path
from qa_timeseries import audit


SPEC = {"timestamp_column": "timestamp", "timestamp_format": "%d/%m/%Y %H:%M:%S", "expected_interval_seconds": 10,
        "numeric_columns": {"Vrms": {"review_min": 0}, "real_power": {}}}


class QA(unittest.TestCase):
    def run_rows(self, rows):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'data.csv'
            p.write_text('timestamp,Vrms,real_power\n' + rows, encoding='utf-8')
            return audit(p, SPEC)

    def test_regular(self):
        r = self.run_rows('18/04/2020 16:18:50,227,110\n18/04/2020 16:19:00,228,120\n')
        self.assertEqual(r['status'], 'checks_passed')
        self.assertEqual(r['coverage_fraction'], 1)

    def test_gap_duplicate_invalid(self):
        r = self.run_rows('18/04/2020 16:18:50,227,110\n18/04/2020 16:19:10,-2,NaN\n18/04/2020 16:19:10,228,\nbad,229,140\n18/04/2020 16:18:50,227,110\nwrong,shape\n')
        self.assertEqual(r['status'], 'review')
        self.assertEqual(r['missing_grid_records'], 1)
        self.assertEqual(r['duplicate_timestamps'], 2)
        self.assertEqual(r['invalid_timestamps'], 1)
        self.assertEqual(r['backward_transitions'], 1)
        self.assertEqual(r['malformed_rows'], 1)
        self.assertEqual(r['numeric_metrics']['Vrms']['outside_review_range'], 1)
        self.assertEqual(r['numeric_metrics']['real_power']['invalid'], 1)
        self.assertEqual(r['numeric_metrics']['real_power']['missing'], 1)

    def test_off_grid(self):
        r = self.run_rows('18/04/2020 16:18:50,228,100\n18/04/2020 16:19:02,228,100\n')
        self.assertEqual(r['off_grid_timestamps'], 1)
        self.assertIsNone(r['coverage_fraction'])

    def test_no_data(self):
        r = self.run_rows('')
        self.assertIn('no_valid_timestamps', r['issues'])


if __name__ == '__main__':
    unittest.main()
