import pathlib, sys, unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"src"))
from generate_events import generate
from analysis import funnel, cohort_retention, ab_test
class TestAnalysis(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.df=generate(n_users=4000)
    def test_funnel_monotonic(self):
        f=funnel(self.df); self.assertTrue(all(f.users.iloc[i]>=f.users.iloc[i+1] for i in range(len(f)-1)))
    def test_funnel_conversion_bounds(self):
        f=funnel(self.df); self.assertTrue(((f.step_conversion_pct>=0)&(f.step_conversion_pct<=100)).all())
    def test_cohort_columns(self):
        c=cohort_retention(self.df)
        for col in ["cohort_week","activated_users","d1_retention_pct","d7_retention_pct","d30_retention_pct"]:
            self.assertIn(col,c.columns)
    def test_ab_detects_lift(self):
        ab=ab_test(generate(n_users=18000))
        self.assertGreater(ab["lift_pp"],0); self.assertLess(ab["p_value"],0.05)
        self.assertEqual(ab["recommendation"],"SHIP")
if __name__=="__main__": unittest.main()
