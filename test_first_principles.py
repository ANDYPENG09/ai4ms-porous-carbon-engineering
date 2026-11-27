import unittest
from first_principles import binding_energy

class BindingEnergyTests(unittest.TestCase):
    def test_synthetic_single_pt(self):
        self.assertEqual(binding_energy(-105.5, -100.0, -4.0), (-1.5, -1.5))

    def test_cluster_normalization(self):
        self.assertEqual(binding_energy(-120.0, -100.0, -16.0, pt_count=4), (-4.0, -1.0))

    def test_invalid_inputs(self):
        for n in (0, -1, 1.5, True):
            with self.assertRaises(ValueError):
                binding_energy(-1.0, -1.0, -1.0, pt_count=n)
        with self.assertRaises(ValueError):
            binding_energy(float("nan"), -1.0, -1.0)
