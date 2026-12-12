import unittest
import pandas as pd
from prepare_curated import measurement, events, canonical_timestamp

class TestCurated(unittest.TestCase):
    def test_measurement_flags_and_duplicates(self):
        d=pd.DataFrame([['01/06/2020 00:00:00','0','4'],['01/06/2020 00:00:00','0','4'],['01/06/2020 00:00:05','-1','-2'],['01/06/2020 00:00:10','nan','Inf'],['01/06/2020 00:00:15','250.000','0']], columns=['timestamp','Vrms','real_power'])
        out,c=measurement(d)
        self.assertEqual(c['exact_duplicate_rows_removed'],1)
        self.assertEqual(out.quality_flag.tolist(),[16,10,5,0])
        self.assertEqual(out.Vrms.tolist(),['0','','','250.000'])
        self.assertEqual(out.real_power.tolist(),['4','-2','','0'])
        self.assertEqual(out.timestamp.iloc[0],'2020-06-01T00:00:00')
    def test_alternate_format(self):
        self.assertEqual(canonical_timestamp(pd.Series(['06-Jun-2021 17:17:50.000'])).iloc[0],'2021-06-06T17:17:50')
    def test_conflict_rejected(self):
        with self.assertRaises(ValueError):
            canonical_timestamp(pd.Series(['01/06/2020 00:00:00','01/06/2020 00:00:00']))
    def test_events(self):
        d=pd.DataFrame([['01/06/2020 00:00:00','A  B']],columns=['Timestamps','Labels'])
        out,c=events(d,{'B'})
        self.assertEqual(out.Timestamps.iloc[0],'2020-06-01T00:00:00')
        self.assertEqual(out.Labels.iloc[0],'A  B')
        self.assertEqual(out.labels_normalized.iloc[0],'A B')
        self.assertEqual(out.held_labels.iloc[0],'B')
        self.assertEqual(c['event_rows_with_held_labels'],1)

if __name__=='__main__':unittest.main()
