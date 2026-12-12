import unittest
import numpy as np
import pandas as pd
from build_voltage_extension import interpolate_short
class TestVoltageRecovery(unittest.TestCase):
 def test_short_gap(self):
  s=pd.Series([220.,np.nan,224.]);v=interpolate_short(s,np.array([0,5,10]),5,s.isna().to_numpy())
  self.assertEqual(v[1],222.)
 def test_long_gap(self):
  s=pd.Series([220.,np.nan,224.]);v=interpolate_short(s,np.array([0,65,130]),65,s.isna().to_numpy())
  self.assertTrue(np.isnan(v[1]))
 def test_irregular_gap(self):
  s=pd.Series([220.,np.nan,224.]);v=interpolate_short(s,np.array([0,5,15]),5,s.isna().to_numpy())
  self.assertTrue(np.isnan(v[1]))
if __name__=='__main__':unittest.main()
