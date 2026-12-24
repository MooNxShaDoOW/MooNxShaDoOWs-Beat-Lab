"""24 Dec: the listening model's 'groove' can't hear timing - it is shown, never counted; 'energy' never claims a beat repeats itself."""
import unittest

import _setup  # noqa: F401
import critic as CR


class Marks(unittest.TestCase):
    def test_groove_is_shown_and_never_counted_for_a_beat(self):
        self.assertIn("groove", CR.INFO_ONLY["beat"])
        self.assertIn("timing", CR.INFO_WHY["groove"])

    def test_energy_claims_only_what_it_hears(self):
        t = next(a for a in CR.ASPECTS if a[0] == "energy")[3]
        self.assertNotIn("repetitive", t)


if __name__ == "__main__":
    unittest.main()
