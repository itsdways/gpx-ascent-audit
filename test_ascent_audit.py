from pathlib import Path
import unittest
from ascent_audit import parse, audit


class AuditTest(unittest.TestCase):
    def test_fixture_excludes_segment_and_missing_bridges(self):
        segments = parse(Path("example.gpx").read_text())
        got = audit(segments)
        self.assertEqual(got["total_gain_m"], [29, 29, 27, 27])
        self.assertEqual(got["valid_edges"], 5)
        self.assertEqual(got["potential_edges"], 7)
        self.assertEqual(got["missing_elevation_points"], 1)

    def test_hotspots_no_block_bridge_omissions(self):
        out = audit([[1, 2, 1, 5, 6]], (2,), 2)
        self.assertEqual(out["total_gain_m"], [6, 4])
        self.assertEqual(out["blocks_with_disagreement_or_missing"][1]["from_point"], 3)

    def test_no_coverage_not_zero(self):
        self.assertIsNone(audit([[1, None, 2]])["total_gain_m"])

    def test_validation(self):
        with self.assertRaises(ValueError):
            audit([[1, 2]], (float("nan"),))
        with self.assertRaises(ValueError):
            parse("<!DOCTYPE gpx><gpx/>")


if __name__ == "__main__":
    unittest.main()
