"""D006 and D007 synthetic references shared with the verification table."""
import math
import unittest
from pathlib import Path
import sys

# Share the notebook's module even when runpy starts in notebooks/.
src_dir = str(Path(__file__).resolve().parents[2] / "src")
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)
from morphing import frames as f

ZERO = (0, 0, 0)
RTOL, ATOL = 1e-10, 1e-12


def checks():
    """Yield name, analytical reference and observed scalar in SI."""
    up = (0, 0, -100)
    for label, x, load, expected in [
        ("Through CG", 0, up, 0), ("Forward", .5, up, 50),
        ("Aft", -.5, up, -50), ("Reversed", -.5, (0, 0, 100), 50),
        ("Balance load", -4, (0, 0, 12.5), 50)
    ]:
        yield label+" (N m)", expected, f.cross((x, 0, 0), load)[1]

    for name, left, expected in [("Roll couple", up, (200, 0, 0)),
                                 ("Symmetric", (0, 0, 100), ZERO)]:
        a = f.cross((0, -1, 0), left)
        b = f.cross((0, 1, 0), (0, 0, 100))
        for axis, ref, u, v in zip("xyz", expected, a, b):
            yield name+" "+axis+" (N m)", ref, u+v

    angle = math.radians(5)
    yield "5 degrees (rad)", math.pi/36, angle
    yield "pi/36 (deg)", 5, math.degrees(math.pi/36)
    wind = f.wind_to_body(angle)
    section = f.incidence_basis(math.pi/6)
    for name, matrix in [("Wind", wind), ("Section", section)]:
        a, b, c = matrix
        det = sum(a[j]*(b[j-2]*c[j-1]-b[j-1]*c[j-2]) for j in range(3))
        yield name+" determinant", 1, det
        yield name+" max Gram error", 0, max(
            abs(math.sumprod(r, t)-int(j == k))
            for j, r in enumerate(matrix) for k, t in enumerate(matrix))

    arm = f.station_point((3, 0, .3), (1, 0, 0))
    fw = (-50, 0, -500)
    force = f.rotate(wind, fw)
    local = (2, 1, 0)
    origin = (1, 2, 3)
    point = f.section_point(origin, section, local)
    for label, ref, value in [
        ("Station (m)", (-2, 0, -.3), arm),
        ("Zero alpha (N)", fw, f.rotate(f.wind_to_body(0), fw)),
        ("Body (N)", (-6.231863530758197, 0, -502.45513618325566), force),
        ("Wind inverse (N)", fw, f.rotate(f.body_to_wind(angle), force)),
        ("30 deg section (m)", (1-math.sqrt(3), 3, 4), point),
        ("Section inverse (m)", local, f.rotate(f.transpose(section),
            tuple(p-o for p, o in zip(point, origin)))),
        ("Free couple (N m)", (0, 7, 0), f.rotate(section, (0, 7, 0)))
    ]:
        for axis, target, actual in zip("xyz", ref, value):
            yield label+" "+axis, target, actual

    yield "Force norm (N)", math.sqrt(252500), math.hypot(*force)
    pitch = -1003.0407133072839
    x, _, z = arm
    X, _, Z = force
    yield "Scalar pitch (N m)", pitch, z*X-x*Z
    yield "Body cross (N m)", pitch, f.cross(arm, force)[1]
    aw = f.rotate(f.body_to_wind(angle), arm)
    yield "Wind pitch (N m)", pitch, 500*aw[0]-50*aw[2]
    datum = (0, -.3*X+3*Z, 0)
    yield "Datum to CG (N m)", pitch, f.transfer(datum, (1, 0, 0), force)[1]
    total = f.transfer((0, 7, 0), arm, force)
    yield "With couple (N m)", pitch+7, total[1]
    yield "Return to P (N m)", 7, f.transfer(total, (2, 0, .3), force)[1]


class FrameTests(unittest.TestCase):
    def test_fixtures(self):
        for label, expected, actual in checks():
            with self.subTest(label=label):
                self.assertTrue(math.isclose(actual, expected, rel_tol=RTOL, abs_tol=ATOL),
                                (expected, actual))

    def test_invalid_basis(self):
        for z in [(0, 0, -1), (0, 0, 2), (1, 0, 0)]:
            with self.assertRaises(ValueError):
                f.section_basis((1, 0, 0), (0, 1, 0), z)


def ned_checks():
    """D008 synthetic fixtures. Vector errors use the largest component."""
    def residual(actual, reference):
        return max(abs(x-y) for x, y in zip(actual, reference, strict=True))

    right = math.pi/2
    a = math.pi/6
    k = math.sqrt(3)/2
    combined = f.body_to_ned(a, a, right)
    identity = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    for name, matrix, reference in [
        ("Identity", f.body_to_ned(0, 0, 0), identity),
        ("Roll", f.body_to_ned(right, 0, 0), ((1, 0, 0), (0, 0, -1), (0, 1, 0))),
        ("Pitch", f.body_to_ned(0, a, 0), ((k, 0, .5), (0, 1, 0), (-.5, 0, k))),
        ("Heading", f.body_to_ned(0, 0, right), ((0, -1, 0), (1, 0, 0), (0, 0, 1))),
        ("Combined", combined, ((0, -k, .5), (k, .25, k/2), (-.5, k/2, .75)))
    ]:
        yield name+" entries", 0, max(map(residual, matrix, reference))
        yield name+" orthogonality", 0, max(
            abs(math.sumprod(x, y)-int(i == j))
            for i, x in enumerate(matrix) for j, y in enumerate(matrix))
        x, y, z = matrix
        yield name+" determinant", 1, math.sumprod(x, f.cross(y, z))

    inv = f.transpose(combined)
    v = (3, -2, 1)
    yield "Round trip (m/s)", 0, residual(f.rotate(inv, f.rotate(combined, v)), v)
    weight = f.rotate(inv, (0, 0, 8))
    yield "Gravity components (N)", 0, residual(weight, (-4, 4*k, 6))
    yield "Gravity norm (N)", 8, math.hypot(*weight)
    rates = (.2, -.3, .4)
    yield "Rate identity (rad/s)", 0, residual(f.euler_rates(0, 0, rates), rates)
    body = (.2-.5*.4, -k*.3+.5*k*.4, .5*.3+.75*.4)
    yield "Rate inverse (rad/s)", 0, residual(f.euler_rates(a, a, body), rates)

    angle = math.pi/36
    rotation = f.body_to_ned(0, angle, 0)
    air = f.rotate(f.wind_to_body(angle), (55, 0, 0))
    wind = (-10, 4, 2)
    calm = f.ground_velocity(rotation, air, ZERO)
    ground = f.ground_velocity(rotation, air, wind)
    yield "Calm (m/s)", 0, residual(calm, (55, 0, 0))
    yield "Level path (rad)", 0, f.flight_path(calm)
    yield "Wind case (m/s)", 0, residual(ground, (45, 4, 2))
    yield "Climb (m/s)", -2, -ground[2]
    yield "Ground path (rad)", -math.atan(2/math.sqrt(2041)), f.flight_path(ground)
    c, s = math.cos(angle), math.sin(angle)
    uvw = (45*c-2*s, 4, 45*s+2*c)
    yield "State path (m/s)", 0, residual(f.rotate(rotation, uvw), ground)
    wb = f.rotate(f.transpose(rotation), wind)
    yield "Wind body (m/s)", 0, residual(wb, (-10*c-2*s, 4, -10*s+2*c))
    yield "Recovered TAS (m/s)", 55, math.dist(uvw, wb)


class NedTests(unittest.TestCase):
    def test_kinematics(self):
        for name, expected, actual in ned_checks():
            with self.subTest(name=name):
                self.assertTrue(math.isclose(expected, actual, rel_tol=RTOL, abs_tol=ATOL),
                                (expected, actual))

    def test_singularities(self):
        with self.assertRaises(ValueError):
            f.flight_path(ZERO)
        for sign in (-1, 1):
            for offset in (0, 1e-9):
                pitch = sign*(math.pi/2-offset)
                with self.assertRaises(ValueError):
                    f.euler_rates(0, pitch, ZERO)
                self.assertAlmostEqual(f.body_to_ned(0, pitch, 0)[2][0], -sign)
            self.assertEqual(f.euler_rates(0, sign*(math.pi/2-2e-8), ZERO), ZERO)
