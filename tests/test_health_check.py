import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import health_check as hc  # noqa: E402


class TestLevels(unittest.TestCase):
    def test_ok(self):
        self.assertEqual(hc.level_for(50, 80, 90), "OK")

    def test_warning(self):
        self.assertEqual(hc.level_for(85, 80, 90), "WARNING")

    def test_critical(self):
        self.assertEqual(hc.level_for(95, 80, 90), "CRITICAL")

    def test_unknown(self):
        self.assertEqual(hc.level_for(None, 80, 90), "UNKNOWN")

    def test_disk_percent_in_range(self):
        self.assertTrue(0 <= hc.disk_usage_percent() <= 100)

    def test_report_shape(self):
        report, code = hc.build_report()
        self.assertIn("overall:", report)
        self.assertIn(code, (0, 1, 2))


if __name__ == "__main__":
    unittest.main()
