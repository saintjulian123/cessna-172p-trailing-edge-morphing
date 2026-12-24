"""D004 input boundary. Aircraft fields are full-precision SI magnitudes."""
import csv
from dataclasses import dataclass
from fractions import Fraction
import math
from pathlib import Path
import re

from pint import UnitRegistry

units = UnitRegistry()


@dataclass(frozen=True)
class Geometry:
    """Handbook normalization only, m and m²."""
    span: float
    reference_area: float


@dataclass(frozen=True)
class Mass:
    """Mass in kg, mass moment in kg m. Empty fields form one Fig 6-5 proxy."""
    empty_mass: float
    empty_mass_moment: float
    maximum_ramp_mass: float
    maximum_takeoff_mass: float
    maximum_landing_mass: float


@dataclass(frozen=True)
class Aircraft:
    geometry: Geometry
    mass: Mass


# Item, original units, SI units, locator, use condition
FIG = "6-9 Fig 6-5"
SAMPLE = "printed sample only"
CLEAN = "D001 clean | POH "
RULES = {
    "T002-01": ("G01", "ft-in", "m", "1-2 Fig 1-1 n1", CLEAN + "normalization, includes lights"),
    "T002-02": ("G01", "ft2", "m2", "1-2 Fig 1-1 n5", CLEAN + "reference area"),
    "T003-01": ("M01", "lb", "kg", "2-6", "ground"),
    "T003-02": ("M01", "lb", "kg", "2-6", "start of roll"),
    "T003-03": ("M01", "lb", "kg", "2-6", "touchdown"),
    "T003-13": ("M02", "lb", "kg", FIG, SAMPLE),
    "T003-14": ("M02", "1000 lb in", "kg m", FIG, SAMPLE),
    "T002-14": ("G04", "1", "1", "1-2 Fig 1-1", CLEAN + "normalization"),
    "T002-15": ("G04", "ft", "m", "1-2 Fig 1-1", CLEAN + "S/b, not MAC"),
    "T003-21": ("M03", "in", "m", FIG, SAMPLE),
}
CHECKS = ("T002-14", "T002-15", "T003-21")
FACTORS = {"ft2": units.foot**2, "ft": units.foot, "lb": units.pound,
           "1000 lb in": 1000 * units.pound * units.inch,
           "in": units.inch, "1": units.dimensionless}
TARGET = {"m": units.meter, "m2": units.meter**2, "kg": units.kilogram,
          "kg m": units.kilogram * units.meter, "1": units.dimensionless}


def convert(raw, unit, target):
    if unit == "ft-in":
        match = re.fullmatch(r"([0-9]+)'-([0-9]+)\"", raw)
        if not match or int(match[2]) >= 12:
            raise ValueError(raw)
        quantity = int(match[1]) * units.foot + int(match[2]) * units.inch
    else:
        if unit in ("1", "ft"):
            if not re.fullmatch(r"[0-9]+/[1-9][0-9]*", raw):
                raise ValueError(raw)
            number = float(Fraction(raw))
        else:
            if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", raw):
                raise ValueError(raw)
            number = float(raw)
        quantity = number * FACTORS[unit]
    return float(quantity.to(TARGET[target]).magnitude)


def read_ledgers(start=None):
    root = Path(start or Path.cwd()).resolve()
    if root.name == "notebooks":
        root = root.parent

    def read(path):
        with (root / path).open(encoding="utf-8-sig", newline="") as stream:
            return list(csv.DictReader(stream, strict=True))

    return (read("data/approved/parameters.csv"), read("management/approvals.csv"),
            read("references/source-register.csv"))


def unique(rows, **fields):
    matches = [r for r in rows if all(r[k] == v for k, v in fields.items())]
    if len(matches) != 1 or None in matches[0] or not all(
            value and value.strip() for value in matches[0].values()):
        raise ValueError(f"Expected one complete record for {fields}")
    return matches[0]


def load_inputs(parameters, approvals, sources):
    """Return aircraft, verification magnitudes and selected documentary rows."""
    values, records = {}, {}
    for key, (item, original, si, locator, condition) in RULES.items():
        row = unique(parameters, parameter_id=key)
        task = key.split("-")[0]
        decision = "D" + task[1:]
        source = task + "-P"
        variant = "1981 172P" + (" normal landplane" if task == "T003" else "")
        expected = dict(task=task, item=item, decision_id=decision, source_id=source,
                        locator=locator, conditions=condition, variant=variant,
                        units=original, si_units=si, verdict="PASS", approval="APPROVED",
                        classification="derived" if key in CHECKS else "published")
        for field, required in expected.items():
            if row[field] != required:
                raise ValueError(f"{key} unexpected {field}")
        approval = unique(approvals, task=task, item=item)
        memberships = sum(a["parameters"].split().count(key) for a in approvals)
        if (approval["status"] != "APPROVED" or approval["decision_id"] != decision
                or key not in approval["parameters"].split() or memberships != 1):
            raise ValueError(f"{key} approval mismatch")
        ref = unique(sources, source_id=source)
        if ("1981 172P D1192-13PH Rev 2 " not in ref["applicability"]
                or ref["sha256"] != "8dd9cfd6482430d2bee77625b3e5b8b3dc3e9be878b461c88ba4a80f8e7c7ee9"):
            raise ValueError(f"{source} handbook mismatch")
        stored = float(row["si_value"])
        converted = convert(row["original"], original, si)
        if not (math.isfinite(stored) and stored > 0 and
                abs(converted - stored) <= 1e-8 * abs(stored)):
            raise ValueError(f"{key} invalid SI conversion")
        values[key] = stored
        records[key] = row

    geometry = Geometry(values["T002-01"], values["T002-02"])
    mass = Mass(values["T003-13"], values["T003-14"], values["T003-01"],
                values["T003-02"], values["T003-03"])
    return Aircraft(geometry, mass), {k: values[k] for k in CHECKS}, records
