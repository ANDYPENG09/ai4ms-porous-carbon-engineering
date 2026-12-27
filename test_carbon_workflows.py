import csv
from pathlib import Path
import tempfile
import unittest
from psd_analysis import analyze, summarize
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

    def test_zero_cumulative_increment(self):
        flag = "differential_cumulative_mismatch"
        for rate in (0., .1):
            result = summarize([(1., .2, rate), (2., .2, rate)])
            self.assertIsNone(result["integral_vs_span_pct"])
            self.assertEqual(flag in result["flags"], rate > 0)

    def test_duplicate_coordinate_with_blank_ordinate(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            summarize([(1., None, .2), (1., .1, .3)])

    def test_psd_reader_rejects_duplicate_field(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"duplicate.csv"
            source = Path(__file__).parent/"examples"/"synthetic_psd.csv"
            path.write_text(source.read_text().replace("source_page", "pore_nm"))
            with self.assertRaisesRegex(ValueError, "duplicate"):
                analyze(path)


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

    def test_published_activation_grid_and_burnoff_basis(self):
        directory = Path(__file__).parent / "examples" / "co2_activation"
        points = {}
        for filename, expected_runs in [("train.csv", {2, 3, 5, 6, 9, 11}),
                                         ("held_out.csv", {1, 7, 10})]:
            with (directory / filename).open(newline="", encoding="utf-8") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual({int(r["table_run"]) for r in rows}, expected_runs)
            for row in rows:
                self.assertEqual(row["source_doi"], "10.3390/molecules26185641")
                self.assertEqual(row["evidence_type"], "reported_experiment")
                self.assertEqual(row["parent_char"], "C400-90")
                temp, minutes = int(row["temperature_c"]), int(row["hold_time_min"])
                self.assertEqual(row["product_code"], f"AC{temp}-{minutes}")
                self.assertNotIn((temp, minutes), points)
                area, loss = float(row["bet_m2_g"]), float(row["burnoff_pct"])
                self.assertTrue(area > 0 and 0 < loss < 100)
                points[temp, minutes] = area, loss
        self.assertEqual(set(points), {(t, m) for t in (850, 900, 950) for m in (60, 90, 120)})
        self.assertEqual(points[900, 120], (907, 46.2))
        self.assertEqual(points[950, 120], (884, 58.9))

    def test_published_pt_activity_normalization(self):
        source = Path(__file__).parent/"examples"/"meier_2014_orr.csv"
        with source.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 2)
        for row in rows:
            # Rounded means only. See docs/electrochemistry.md for the source and tolerance.
            value = specific_activity_mA_cm2(float(row["ma_A_mg_Pt"]), float(row["ecsa_m2_g_Pt"]))
            self.assertAlmostEqual(value, float(row["sa_mA_cm2_Pt"]), delta=.01)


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
