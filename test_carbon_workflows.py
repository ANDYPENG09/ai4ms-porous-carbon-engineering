import unittest
from psd_analysis import summarize
from quality_control import compare_matched_steps, mapping_gate, specific_activity_mA_cm2
from molecular_descriptors import describe


class PSDTests(unittest.TestCase):
    def test_span_and_unmeasured_threshold(self):
        r=summarize([(1.0,0.1,0.2),(3.0,0.5,0.2),(5.0,0.9,0.2)])
        self.assertAlmostEqual(r["cumulative_terminal_cm3_g"],0.9)
        self.assertAlmostEqual(r["differential_grid_integral_cm3_g"],0.8)
        self.assertAlmostEqual(r["integral_vs_span_pct"],0)
        self.assertEqual(r["cumulative_threshold_brackets"]["2.0"]["lower_point"],[1.0,0.1])
        self.assertEqual(r["cumulative_threshold_brackets"]["2.0"]["upper_point"],[3.0,0.5])

    def test_invalid_cumulative(self):
        r=summarize([(1.,0.2,0.1),(2.,0.1,0.1)])
        self.assertIsNone(r["cumulative_terminal_cm3_g"])
        self.assertIn("nonmonotonic_cumulative",r["flags"])

    def test_log_basis(self):
        r=summarize([(1.,0.,2.),(10.,2.,2.)],"dVdlog10D")
        self.assertAlmostEqual(r["differential_grid_integral_cm3_g"],2.)


class QCTests(unittest.TestCase):
    def test_exact_numeric_match_is_not_identity(self):
        self.assertFalse(mapping_gate("candidate","exact BET agreement","run-A","material-A"))
        self.assertFalse(mapping_gate("confirmed","","run-A","material-A"))
        self.assertTrue(mapping_gate("confirmed","signed sample log","run-A","material-A"))

    def test_multiplicative_and_exclusions(self):
        ref={"a":(.1,10),"b":(.2,20),"c":(.3,30),"d":(.4,40)}
        candidate={"a":(.1001,20),"b":(.2001,40),"c":(.3,60),"d":(.5,80)}
        r=compare_matched_steps(ref,candidate)
        self.assertEqual(r["n"],3)
        self.assertAlmostEqual(r["multiplicative"]["k"],2)
        self.assertAlmostEqual(r["ratio_cv_pct"],0)
        self.assertEqual(r["excluded"],[("d","pressure_mismatch")])

    def test_units(self):
        self.assertAlmostEqual(specific_activity_mA_cm2(.2,50),.4)


class DescriptorTests(unittest.TestCase):
    def test_smiles_if_rdkit_available(self):
        try:
            import rdkit
        except ImportError:
            self.skipTest("RDKit optional")
        d=describe("CCO")
        self.assertEqual(d["formula"],"C2H6O")
        self.assertEqual(d["theoretical_n_wt_pct"],0)
        self.assertEqual(d["fragment_count"],1)
