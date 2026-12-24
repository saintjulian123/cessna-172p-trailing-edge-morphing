"""Historical normal-category loading. SI, aft positive from firewall."""
from dataclasses import dataclass
from math import fsum, isfinite
from .inputs import units
from .geometry import rows


def si(value, source, target):
    result = units.Quantity(value, source).to(target).magnitude
    if not isfinite(result):
        raise ValueError("Nonfinite quantity")
    return result


def printed(lb, index):
    return si(lb, "lb", "kg"), si(1000*index, "lb*inch", "kg*m")


def change(mass, moment, items):
    """Return final mass, first moment and independent station shift."""
    items = tuple(items)
    if not all(isfinite(v) for v in (mass, moment)) or mass <= 0:
        raise ValueError("Invalid initial pair")
    for dm, station in items:
        if station is None or not isfinite(dm) or not isfinite(station):
            raise ValueError("Missing or invalid load")
    final = fsum([mass] + [dm for dm, s in items])
    if final <= 0:
        raise ValueError("Nonpositive final mass")
    total = fsum([moment] + [dm*s for dm, s in items])
    shift = fsum(dm*(s-moment/mass) for dm, s in items)/final
    if not all(map(isfinite, (final, total, shift))):
        raise ValueError("Nonfinite result")
    return final, total, shift


@dataclass(frozen=True)
class Limits:
    ramp: float
    takeoff: float
    knee: float
    low: float
    high: float
    aft: float

    def margins(self, phase, mass, cg):
        if not isfinite(mass) or mass <= 0 or not isfinite(cg):
            raise ValueError("Invalid state")
        if phase == "ramp":
            return self.ramp-mass, None, None
        if phase != "takeoff":
            raise ValueError("Unsupported phase")
        remaining = self.takeoff-mass
        if remaining < 0:
            return remaining, None, None
        fraction = max(0, (mass-self.knee)/(self.takeoff-self.knee))
        forward = self.low + fraction*(self.high-self.low)
        return remaining, cg-forward, self.aft-cg


def limits(root):
    register = rows(root, "management/approvals.csv")
    approval, = [r for r in register if (r["task"], r["item"], r["decision_id"],
                 r["status"]) == ("T003", "M01", "D003", "APPROVED")]
    data = rows(root, "data/approved/parameters.csv")
    values = []
    for n in (1, 2, 7, 8, 9, 10):
        key = f"T003-{n:02}"
        r, = [row for row in data if row["parameter_id"] == key]
        expected = ("lb", "kg") if n <= 7 else ("in", "m")
        if (key not in approval["parameters"].split() or
            (r["source_id"], r["decision_id"], r["approval"], r["verdict"],
             r["task"], r["item"]) != ("T003-P","D003","APPROVED","PASS","T003","M01")
            or (r["units"],r["si_units"]) != expected):
            raise ValueError(key)
        values.append(float(r["si_value"]))
    return Limits(*values)
