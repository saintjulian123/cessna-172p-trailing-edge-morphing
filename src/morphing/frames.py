"""D006-D008. SI triples, angles in radians, matrices stored by row."""
from math import atan2, hypot, cos, sin, isclose, sumprod


def cross(a, b):
    """Right-handed vector product. An arm crossed with force gives N m."""
    x, y, z = a
    u, v, w = b
    return y*w-z*v, z*u-x*w, x*v-y*u


def transfer(moment, arm, force):
    """Moment at new reference given arm from new to old reference."""
    return tuple(m+d for m, d in zip(moment, cross(arm, force), strict=True))


def station_point(point, cg):
    """Common aft/right/up stations in metres to loaded-CG body point."""
    s, y, h = point
    g, lateral, height = cg
    return g-s, y-lateral, height-h


def transpose(matrix):
    """Inverse for an orthonormal basis."""
    return tuple(zip(*matrix, strict=True))


def rotate(matrix, vector):
    """Change components of a vector, force or free couple."""
    return tuple(sumprod(row, vector) for row in matrix)


def wind_to_body(alpha):
    """Wind basis in body axes at zero sideslip."""
    c, s = cos(alpha), sin(alpha)
    return ((c, 0, -s), (0, 1, 0), (s, 0, c))


def body_to_wind(alpha):
    """Body basis in wind axes at zero sideslip."""
    return transpose(wind_to_body(alpha))


def section_basis(x, y, z):
    """Build a rotation from three local unit directions in body axes."""
    axes = (x, y, z)
    for j, a in enumerate(axes):
        for k, b in enumerate(axes):
            if not isclose(sumprod(a, b), float(j == k), rel_tol=0, abs_tol=1e-12):
                raise ValueError("Expected orthonormal section axes")
    if not isclose(sumprod(cross(x, y), z), 1, rel_tol=0, abs_tol=1e-12):
        raise ValueError("Expected a right-handed section basis")
    return transpose(axes)


def incidence_basis(i):
    """Section to body for incidence alone, with section y to the right."""
    c, s = cos(i), sin(i)
    return section_basis((-c, 0, s), (0, 1, 0), (-s, 0, -c))


def section_point(origin, basis, point):
    """Body point given body position of section origin and local point."""
    return tuple(o+d for o, d in zip(origin, rotate(basis, point), strict=True))


def body_to_ned(phi, theta, psi):
    """Intrinsic 3-2-1 attitude, arguments in roll, pitch, yaw order."""
    cr, sr = cos(phi), sin(phi)
    ct, st = cos(theta), sin(theta)
    cy, sy = cos(psi), sin(psi)
    return ((cy*ct, cy*st*sr-sy*cr, cy*st*cr+sy*sr),
            (sy*ct, sy*st*sr+cy*cr, sy*st*cr-cy*sr),
            (-st, ct*sr, ct*cr))


def ground_velocity(rotation, air_body, wind_ned):
    """NED velocity from air-relative body velocity and wind toward destination."""
    return tuple(a+w for a, w in zip(rotate(rotation, air_body), wind_ned, strict=True))


def flight_path(velocity_ned):
    """Climb-positive path angle of a nonzero NED velocity in radians."""
    north, east, down = velocity_ned
    horizontal = hypot(north, east)
    if horizontal == 0 and down == 0:
        raise ValueError("Flight path undefined at zero speed")
    return atan2(-down, horizontal)


def euler_rates(phi, theta, rates):
    """Body to Euler rates (rad/s). Reject secant amplification >= 1e8."""
    ct = cos(theta)
    if abs(ct) <= 1e-8:
        raise ValueError("Singular or ill-conditioned 3-2-1 Euler rate mapping")
    p, q, r = rates
    sr, cr = sin(phi), cos(phi)
    yaw_rate = (q*sr+r*cr)/ct
    return p+sin(theta)*yaw_rate, q*cr-r*sr, yaw_rate
