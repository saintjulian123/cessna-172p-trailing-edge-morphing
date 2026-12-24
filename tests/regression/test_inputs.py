"""NB001 regression values are test oracles only."""
from copy import deepcopy
from dataclasses import astuple
from pathlib import Path
import unittest

from src.morphing.inputs import load_inputs, read_ledgers

ROOT = Path(__file__).resolve().parents[2]


class InputTests(unittest.TestCase):
    def setUp(self):
        self.tables = read_ledgers(ROOT)

    def test_references(self):
        self.assertEqual(self.tables, read_ledgers(ROOT / "notebooks"))
        aircraft, checks, records = load_inputs(*self.tables)
        self.assertEqual(set(checks), {"T002-14", "T002-15", "T003-21"})
        self.assertEqual(len(records), 10)
        observed = (*astuple(aircraft.geometry), *astuple(aircraft.mass),
                    checks["T002-14"], checks["T002-15"], checks["T003-21"])
        expected = (10.9728, 16.16512896, 665.42000679, 660.1674071454,
                    1091.79683459, 1088.621688, 1088.621688,
                    7.448275862068966, 1.4732, 0.992106339468303)
        for actual, ref in zip(observed, expected, strict=True):
            self.assertIsInstance(actual, float)
            self.assertLessEqual(abs(actual - ref), 1e-8 * abs(ref))

    def test_bad_fields(self):
        for key, change in [
            ("T002-01", dict(original="36")),
            ("T002-02", dict(units="ft")),
            ("T002-14", dict(original="1/0")),
            ("T003-01", dict(si_value="nan")),
            ("T003-02", dict(original="inf")),
            ("T003-03", dict(si_value="1")),
            ("T003-13", dict(conditions="sensitivity")),
            ("T003-14", dict(source_id="T002-P")),
            ("T003-14", dict(locator="6-8")),
            ("T003-14", dict(si_units="N m")),
            ("T003-21", dict(decision_id="D002")),
            ("T002-01", dict(verdict="REVISE")),
            ("T002-01", dict(approval="PENDING")),
        ]:
            tables = deepcopy(self.tables)
            next(r for r in tables[0] if r["parameter_id"] == key).update(change)
            with self.subTest(key=key, change=change), self.assertRaises(ValueError):
                load_inputs(*tables)

    def test_missing_duplicate_and_approval(self):
        for i, field, key in [(0, "parameter_id", "T003-14"), (1, "item", "M02"),
                              (2, "source_id", "T003-P")]:
            tables = deepcopy(self.tables)
            row = next(r for r in tables[i] if r[field] == key)
            tables[i].remove(row)
            with self.assertRaises(ValueError):
                load_inputs(*tables)
            tables[i].extend([row, row])
            with self.assertRaises(ValueError):
                load_inputs(*tables)
        next(a for a in self.tables[1] if a["item"] == "M02")["parameters"] = "T003-13"
        with self.assertRaises(ValueError):
            load_inputs(*self.tables)

    def test_unselected_sensitivity(self):
        baseline = load_inputs(*self.tables)
        self.tables[0].append(dict(baseline[2]["T002-01"], parameter_id="OTHER",
                                   conditions="sensitivity", si_value="0"))
        self.assertEqual(load_inputs(*self.tables), baseline)
