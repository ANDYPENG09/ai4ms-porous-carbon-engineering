"""Regression checks for the CC BY 4.0 zinc polymer data, Zenodo 15525104."""
import csv
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from bet_analysis import analyze
from examples.zn_polymer import replay, verify


class ZincPolymerTests(unittest.TestCase):
    def test_window_choice_and_monolayer(self):
        result = replay.summarize(replay.read_adsorption())
        self.assertEqual(result["windows_tested"], 21)
        self.assertEqual(result["consistent"], 20)
        self.assertEqual(result["consistent_without_tool_warnings"], 0)
        low, high = result["consistent_area_range_m2_g"]
        self.assertAlmostEqual(low, 30.48442089)
        self.assertAlmostEqual(high, 35.85476678)

        fixed = result["fixed_0.05_to_0.30"]
        self.assertEqual(fixed["source_lines"], [48, 55])
        self.assertEqual(fixed["fit_status"], "WARNING")
        self.assertTrue(fixed["consistent"])
        self.assertAlmostEqual(fixed["p_at_vm"], 0.12966561)
        self.assertAlmostEqual(fixed["relative_error"], 0.02819048)
        self.assertAlmostEqual(fixed["S_m2_g"], 34.47037016)
        self.assertEqual(fixed["S_m2_g"], analyze(replay.DATA)[replay.RUN]["S_m2_g"])

        best = result["highest_R2"]
        self.assertEqual(best["source_lines"], [51, 55])
        self.assertGreater(best["R2"], fixed["R2"])
        self.assertFalse(best["consistent"])
        self.assertIsNone(best["p_at_vm"])
        self.assertLess(best["monolayer_p_rel"], best["pressure_points"][0])

    def test_independent_normal_equations(self):
        # Decimal uncentered sums, using the same STP factor as the prototype.
        with replay.DATA.open(newline="", encoding="utf-8") as f:
            data = {int(r["source_line"]): (Decimal(r["p_rel"]), Decimal(r["v_cm3_g_stp"]))
                    for r in csv.DictReader(f)}
        for fit in replay.summarize(replay.read_adsorption(), include_windows=True)["windows"]:
            first, last = fit["source_lines"]
            with self.subTest(lines=(first, last)):
                pairs = [data[i] for i in range(first, last+1)]
                x = [p for p, v in pairs]
                y = [1 / (v * (1/p - 1)) for p, v in pairs]
                n = len(x)
                xx = sum(p*p for p in x)
                xy = sum(p*q for p, q in zip(x, y))
                det = n*xx - sum(x)**2
                slope = (n*xy - sum(x)*sum(y)) / det
                intercept = (xx*sum(y) - sum(x)*xy) / det
                area = Decimal("4.3535") / (slope + intercept)
                self.assertAlmostEqual(fit["S_m2_g"], float(area), places=10)
                self.assertAlmostEqual(fit["C"], float(1 + slope/intercept), places=9)

    def test_reject_wrong_identity_basis_and_broken_rows(self):
        raw = replay.DATA.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.csv"
            for old, new in [
                ("Zn_polymer,", "Zn polymer,"), ("Zn_polymer-Portref", "Zn_polymer-Port2"),
                ("N2", "Ar"), ("adsorption", "desorption"), ("v_cm3_g_stp", "v_mmol_g"),
                ("p_rel", "pe_kPa"), (",47,", ",46,"), ("0.1214", "0.1320"),
                ("4.6693", "nan"), ("4.6693", "0"),
            ]:
                with self.subTest(change=new), self.assertRaises(ValueError):
                    path.write_text(raw.replace(old, new, 1), encoding="utf-8")
                    replay.read_adsorption(path)

    def test_xrd_count_rate_and_last_digit_difference(self):
        # Zn polymer, RawData0.xml line 776 and XY line 724. See examples/zn_polymer.
        args = (229.2, 1, 15.3139, 1103)
        dx, dy = verify.xrd_deltas(*args, (15.3140, 4.812), 724)
        self.assertAlmostEqual(dx, 0.0001)
        self.assertAlmostEqual(dy, 0.000390925)
        for xy in [(15.3140, 1103), (15.3141, 4.812), (15.3140, 4.813)]:
            with self.subTest(xy=xy), self.assertRaises(ValueError):
                verify.xrd_deltas(*args, xy, 724)

    def test_bad_archive_rejected_before_reading_members(self):
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            verify.checked("BET.zip", b"wrong version")
