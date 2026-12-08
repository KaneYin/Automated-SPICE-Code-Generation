"""The opt-in checker patch changes only the broken fallback line in a run's copy."""
import shutil
import tempfile
import unittest
from pathlib import Path

from harness_fixes.checker_patches import BROKEN_FALLBACK, FILTER_CHECKERS, apply_checker_patches

UPSTREAM = Path(__file__).resolve().parents[1] / "baselines" / "analogcoder_pro" / "upstream"


class CheckerPatchTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        shutil.copytree(UPSTREAM / "problem_check", self.tmp / "problem_check")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_patches_only_the_filter_fallback_line(self):
        before = {p.name: p.read_text() for p in (self.tmp / "problem_check").glob("*.py")}
        provenance = apply_checker_patches(self.tmp, ["filter-fallback"])
        self.assertEqual(len(provenance), 4)
        for path in (self.tmp / "problem_check").glob("*.py"):
            text = path.read_text()
            if path.stem in FILTER_CHECKERS:
                self.assertNotIn(BROKEN_FALLBACK, text)
                self.assertIn("circuit.V('in', 'Vin', circuit.gnd, 'dc 0 ac 1')", text)
                old_lines, new_lines = before[path.name].splitlines(), text.splitlines()
                self.assertEqual(sum(a != b for a, b in zip(old_lines, new_lines)), 1)
            else:
                self.assertEqual(text, before[path.name])

    def test_pinned_upstream_is_untouched(self):
        apply_checker_patches(self.tmp, ["filter-fallback"])
        for name in FILTER_CHECKERS:
            self.assertIn(BROKEN_FALLBACK, (UPSTREAM / "problem_check" / f"{name}.py").read_text())

    def test_refuses_to_apply_twice(self):
        apply_checker_patches(self.tmp, ["filter-fallback"])
        with self.assertRaises(RuntimeError):
            apply_checker_patches(self.tmp, ["filter-fallback"])


if __name__ == "__main__":
    unittest.main()
