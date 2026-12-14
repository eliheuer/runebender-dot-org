"""Runebender R. Planar measurements in a 512-unit square, y down."""

from math import pi, sin, cos
from cmath import exp, phase

pitch = 80
base = pitch / (2 * pi)
width = pitch / 4  # radius of circular section
radius = 156  # curvature radius on the left ray
lead = 138  # length of Euler transition
center = complex(286, 26 + radius)
edge = 486
tip_angle = 5 * pi  # horizontal tangent, vertical end face
finish = 4.25 * pi
ease_angle = pi / 12
sweep = tip_angle - finish - ease_angle
tip_length = 6
sides = 64  # samples per circle
turn_steps = 960


def cross(u, v):
    return (u.conjugate() * v).imag


def coil(theta):
    # Circle involute. P'(theta)=rho*T and P(theta+2pi)-P(theta)=pitch*i*T.
    # The gap measured normal to the stroke is independent of the angle.
    rho = radius - (theta - 1.5 * pi) * base
    unit = exp(1j * theta)
    return center - (base + 1j * rho) * unit, unit, 1 / rho


def transition(join, s):
    # Integrate the Euler spiral backwards from the point of contact.
    # Its tangent angle is quadratic in distance, so curvature grows linearly.
    z, tangent, k = coil(join)

    def unit(x):
        return tangent * exp(0.5j * k * (x * x / lead - lead))

    # 32-panel Simpson integration
    h = (lead - s) / 32
    integral = (
        unit(s)
        + tangent
        + sum((2 if i % 2 == 0 else 4) * unit(s + i * h) for i in range(1, 32))
    )
    return z - h * integral / 3, unit(s), k * s / lead


def foot(tangent):
    # Full-radius foot, flush with the bottom and the outermost turn.
    return complex(422 + width * tangent.imag, edge + width * tangent.real)


lo, hi = pi, 1.5 * pi
for _ in range(55):
    join = (lo + hi) / 2
    z, tangent, _ = transition(join, 0)
    if cross(foot(tangent) - z, tangent) < 0:
        hi = join
    else:
        lo = join


# Roll off the rate of radius change to zero before the final ease. Match the
# involute's radius and its derivative at entry, keeping both offsets smooth.
def exit_curve(a):
    p, t, k = coil(finish)

    def rho(x):
        return 1 / k - base * x * (1 - x / (2 * sweep))

    def velocity(x):
        return rho(x) * t * exp(1j * x)

    h = a / 64
    integral = (
        velocity(0)
        + velocity(a)
        + sum((2 if i % 2 == 0 else 4) * velocity(i * h) for i in range(1, 64))
    )
    return p + h * integral / 3, t * exp(1j * a), 1 / rho(a)


# Smoothstep curvature has zero slope at both joins. Its mean is k/2.
def ease(u):
    p, t, k = exit_curve(sweep)
    length = 2 * ease_angle / k

    def unit(x):
        return t * exp(2j * ease_angle * (x - x**3 + x**4 / 2))

    h = u / 32
    integral = (
        t + unit(u) + sum((2 if i % 2 == 0 else 4) * unit(i * h) for i in range(1, 32))
    )
    return p + length * h * integral / 3, unit(u), k * (1 - u) ** 2 * (1 + 2 * u)


def axis():
    # The first and last rings are also the rims of the plane end faces.
    yield foot(tangent), tangent
    for i in range(80):
        p, t, k = transition(join, lead * i / 80)
        yield p, t
    for i in range(turn_steps + 1):
        p, t, k = coil(join + (finish - join) * i / turn_steps)
        yield p, t
    for i in range(1, 241):
        p, t, k = exit_curve(sweep * i / 240)
        yield p, t

    for i in range(1, 65):
        p, t, k = ease(i / 64)
        yield p, t
    yield p + tip_length * t, t


def tests():
    p, t, k = transition(join, 0)
    assert abs(k) < 1e-14 and abs(phase((p - foot(t)) / t)) < 1e-12
    for a, b in zip(transition(join, lead), coil(join)):
        assert abs(a - b) < 1e-10
    for a, b in zip(exit_curve(0), coil(finish)):
        assert abs(a - b) < 1e-10
    p, t, k = exit_curve(sweep)
    assert 1 / k > width
    for a, b in zip(ease(0), exit_curve(sweep)):
        assert abs(a - b) < 1e-10
    p, t, k = ease(1)
    assert abs(t + 1) < 1e-12 and k == 0
    # Both parallel offsets must stay regular through the final cut.
    assert 1 / coil(finish)[2] > width
    for i in range(1001):
        theta = join + (finish - join - 2 * pi) * i / 1000
        p, t, k = coil(theta)
        q, u, _ = coil(theta + 2 * pi)
        assert abs((q - p) - pitch * 1j * t) < 1e-10
        assert abs(t - u) < 1e-12


tests()


def make_surface():
    import bpy

    mesh = bpy.data.meshes.new("Constant diameter • Euler and involute")
    vertices = []
    faces = []
    n = sides
    for i, (p, t) in enumerate(axis()):
        # A circle in the plane normal to the spine. One radius everywhere.
        for j in range(n):
            a = j * 2 * pi / n
            q = p - 1j * t * width * cos(a)
            vertices.append(
                ((q.real - 256) / 100, (256 - q.imag) / 100, width * sin(a) / 100)
            )
            if i:
                v = (i - 1) * n + j
                w = (i - 1) * n + (j + 1) % n
                faces.append((v, w, w + n, v + n))
    # The scene's editable bevel modifier rounds just these two rims.
    faces.append(tuple(range(n - 1, -1, -1)))
    faces.append(tuple(range(i * n, (i + 1) * n)))
    mesh.from_pydata(vertices, [], faces)
    if mesh.validate():
        raise ValueError("Blender repaired an invalid spiral mesh")
    mesh.polygons.foreach_set("use_smooth", [True] * (len(faces) - 2) + [False, False])
    mesh.update()
    return mesh


# Run manually to refresh this model after changing the parameters above.
def rebuild():
    import bpy

    obj = bpy.data.objects["Spiral"]
    mat = obj.active_material
    obj.data = make_surface()
    obj.data.materials.append(mat)
