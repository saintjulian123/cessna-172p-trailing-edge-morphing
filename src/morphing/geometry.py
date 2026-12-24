"""D002 reference geometry and symmetric projected panel integrals."""
import csv
from math import isfinite


def rows(root, path):
    with (root / path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def approved(root, number, unit):
    key = f"T002-{number:02}"
    path = "data/approved/parameters.csv"
    ledger, = [r for r in rows(root, path) if r["parameter_id"] == key]
    locator, = [r for r in rows(root, "knowledge/parameter-locator.csv")
                if r["parameter_id"] == key and r["path"] == path and
                (r["decision_id"], r["approval"], r["verdict"]) == ("D002", "APPROVED", "PASS")]
    if any(locator[k] != v for k, v in ledger.items()) or ledger["si_units"] != unit:
        raise ValueError(f"Inconsistent ledger for {key}")
    approval, = [r for r in rows(root, "management/approvals.csv")
                 if key in r["parameters"].split() and r["status"] == "APPROVED"
                 and r["decision_id"] == "D002" and r["item"] == ledger["item"]]
    return ledger


def reference(span, area):
    if not all(isfinite(v) and v > 0 for v in (span, area)):
        raise ValueError("Positive finite span and area required")
    return span**2 / area, area / span


def panels(stations, chords):
    """Full area and MAC for a mirrored piecewise-linear semiplanform, SI."""
    if (len(stations) != len(chords) or len(chords) < 2 or stations[0] != 0
            or any(not isfinite(x) for x in stations)
            or any(not isfinite(c) or c < 0 for c in chords)):
        raise ValueError("Invalid projected coordinates")
    area = second = 0.0
    for left, right, a, d in zip(stations, stations[1:], chords, chords[1:]):
        h = right - left
        if h <= 0:
            raise ValueError("Stations must increase")
        area += h * (a + d)
        second += 2 * h * (a*a + a*d + d*d) / 3
    if area == 0:
        raise ValueError("Zero area")
    return area, second / area


def linear_change(db_over_b, dS_over_S):
    return 2 * db_over_b - dS_over_S, dS_over_S - db_over_b
