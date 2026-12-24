"""D014 dry-air verification and stock handbook screens."""
from importlib.metadata import version
from math import sqrt, isfinite, isclose

import aerosandbox as asb
from scipy.optimize import brentq

from .geometry import rows, approved, reference
from .loading import si

if version("aerosandbox") != "4.2.10":
    raise RuntimeError("Install requirements-nb005.txt")

g = si(1, "standard_gravity", "m/s^2")

def model(h, delta=0):
    return asb.Atmosphere(altitude=h, method="isa", temperature_deviation=delta)

def state(h, delta=0):
    if not (0 <= h <= 3048 and -20 <= delta <= 20):
        raise ValueError("Outside D014 envelope")
    a = model(h, delta)
    rho = float(a.density())
    da = brentq(lambda x: float(model(x).density())-rho, -2000, 6000)
    return dict(H_m=h, delta_K=delta, T_K=float(a.temperature()), p_Pa=float(a.pressure()),
                rho=rho, mu=float(a.dynamic_viscosity()), nu=float(a.kinematic_viscosity()),
                a_ms=float(a.speed_of_sound()), density_alt_m=da)

sea = state(0)
def impact(M, p):
    if not (0 <= M < 1 and isfinite(p) and p > 0):
        raise ValueError("Invalid subsonic state")
    return p*((1+M*M/5)**3.5-1)

def speed(qc, p, a):
    if not (isfinite(qc) and qc >= 0 and all(isfinite(x) and x > 0 for x in (p,a))):
        raise ValueError("Invalid pressure or sound speed")
    return a*sqrt(5*((1+qc/p)**(2/7)-1))

def lift(m, q, S):
    if not all(isfinite(x) and x > 0 for x in (m,q,S)):
        raise ValueError("Positive finite mass and q required")
    return m*g/(q*S)

def flight(s, v, chord):
    if not isfinite(chord) or chord <= 0 or not 0 < v < s["a_ms"]:
        raise ValueError("Positive subsonic TAS required")
    M = v/s["a_ms"]
    q = s["rho"]*v*v/2
    qc = impact(M, s["p_Pa"])
    cas = speed(qc, sea["p_Pa"], sea["a_ms"])
    return dict(TAS_ms=v, EAS_ms=v*sqrt(s["rho"]/sea["rho"]), CAS_ms=cas,
                Mach=M, q_Pa=q, impact_Pa=qc, Re=s["rho"]*v*chord/s["mu"])

def verification():
    errors = []
    for h,T,p,rho,a in [(0,288.15,101325,1.2250,340.29),
                        (1500,278.40,84556,1.0581,334.49),
                        (3000,268.65,70108,.9091,328.58)]:
        s = state(h)
        for k,ref,tol in [("T_K",T,.005),("p_Pa",p,2),("rho",rho,.0001),("a_ms",a,.015)]:
            e = abs(s[k]-ref)
            errors.append(dict(source="ISA 2.3", H_m=h, field=k, reference=ref, computed=s[k],
                               absolute=e, relative=e/ref, tolerance=tol, passed=e<=tol))
    for h,T,p,rho,a,mu,nu in [(0,288.15,101325,1.225,340.29,1.7894e-5,1.4607e-5),
                              (1500,278.4,84555,1.0581,334.49,1.7419e-5,1.6463e-5),
                              (3000,268.65,70108,.90912,328.58,1.6937e-5,1.8630e-5)]:
        s = state(h)
        for k,ref,tol in [("T_K",T,.0005),("p_Pa",p,2),("rho",rho,.0001),
                          ("a_ms",a,.015),("mu",mu,1e-9),("nu",nu,1e-9)]:
            e = abs(s[k]-ref)
            errors.append(dict(source="USSA76 I/III", H_m=h, field=k, reference=ref,
                               computed=s[k], absolute=e, relative=e/ref, tolerance=tol, passed=e<=tol))
    if not all(r["passed"] for r in errors):
        raise ValueError("D014 atmosphere tolerance exceeded")
    return errors


# Printed units, SI ledger units and exact conversion factors.
UNITS = {
    "M": ("lb", "kg", si(1, "lb", "kg")),
    "H": ("ft", "m", si(1, "ft", "m")),
    "N": ("rpm", "rad/s", si(1, "rpm", "rad/s")),
    "B": ("%", "1", .01),
    "V": ("kt", "m/s", si(1, "knot", "m/s")),
    "F": ("US gal/h", "m3/s", si(1, "gallon/hour", "m^3/s")),
}


def inputs(root):
    data = [r for r in rows(root, "data/approved/parameters.csv") if r["task"] == "NB005"]
    grants = [r for r in rows(root, "management/approvals.csv") if r["task"] == "NB005"]
    keys = ["NB005-M"] + [f"NB005-ISA-{h}-{n}-{k}" for h in range(2000, 10001, 2000)
                         for n in (2300, 2400, 2500) for k in "HNBVF"]
    if (sorted(r["parameter_id"] for r in data) != sorted(keys)
            or sorted((r["item"], r["decision_id"], r["status"], sorted(r["parameters"].split()))
                      for r in grants) != [("ATMOSPHERE", "D014", "APPROVED", ["NONE"]),
                                           ("CRUISE", "D014", "APPROVED", sorted(keys))]):
        raise ValueError("D014 membership mismatch")
    result = {}
    for r in data:
        key = r["parameter_id"]
        unit, target, factor = UNITS[key[-1]]
        expected = dict(units=unit, si_units=target, decision_id="D014", item="CRUISE",
                        approval="APPROVED", verdict="PASS", source_id="T001-POH",
                        locator="5-16 Fig 5-7", variant="D001 historical 1981 172P")
        x, y = float(r["original"]), float(r["si_value"])
        if (any(r[k] != v for k, v in expected.items()) or not (isfinite(x) and x > 0)
                or not isclose(x*factor, y, rel_tol=1e-12)):
            raise ValueError(f"Invalid approved record {key}")
        result[key[6:]] = x, y
    return result


def classification(bhp):
    if bhp is None:
        return dict(normal_power="unknown", mixture="unknown")
    if not 0 < bhp <= 100:
        raise ValueError("Invalid percent BHP")
    return dict(normal_power="below" if bhp < 55 else "above" if bhp > 75 else "normal",
                mixture="no leaner than peak RPM" if bhp > 75 else "recommended lean")


def conditions(root):
    ledger = inputs(root)
    area = float(approved(root, 2, "m2")["si_value"])
    _, chord = reference(float(approved(root, 1, "m")["si_value"]), area)
    mass = ledger["M"][1]
    matrix, sensitivity = [], []
    # L2 documentary exceptions only (independent-check.md, POH 5-16).
    # Other available cells are in band. No off-standard performance inputs.
    exceptions = {(-20, 2000, 2500): None, (-20, 4000, 2500): 77,
                  (20, 8000, 2300): 53, (20, 10000, 2300): 51}
    for key in sorted((k[:-2] for k in ledger if k.endswith("-H")),
                      key=lambda k: tuple(map(int, k.split("-")[1:]))):
        (ft, h), (rpm, omega), (b, fraction), (kt, v), (flow, rate) = (
            ledger[f"{key}-{k}"] for k in "HNBVF")
        if key != f"ISA-{ft:g}-{rpm:g}":
            raise ValueError(f"Coordinate mismatch {key}")
        s = state(h)
        f = flight(s, v, chord)
        role = "supplementary" if key == "ISA-2000-2500" else "primary"
        matrix.append(dict(case=key, pressure_ft=ft, rpm=rpm, rad_s=omega, percent_BHP=b,
                           fraction=fraction, KTAS=kt, USgal_h=flow, flow_m3_s=rate,
                           kg=mass, **s, **f, CL_required=lift(mass, f["q_Pa"], area),
                           research=role, **classification(b), evidence="T001-POH 5-7",
                           feasibility="unverified"))
        for d in (-20, 20):
            coord = (d, ft, rpm)
            flags = (classification(exceptions[coord]) if coord in exceptions else
                     dict(normal_power="normal", mixture="recommended lean"))
            missing = flags["normal_power"] == "unknown"
            sensitivity.append(dict(pressure_ft=ft, rpm=rpm, **state(h, d), research="sensitivity",
                                    **flags, evidence="MISSING EVIDENCE" if missing else "POH band only",
                                    feasibility="unknown" if missing else "unverified"))
    hist = state(si(6500, "ft", "m"))
    return matrix, sensitivity, dict(**hist, **flight(hist, 55, chord))
