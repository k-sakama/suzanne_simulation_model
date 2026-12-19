"""AeroSandbox model of the Suzanne paper airplane.

The wing was rebuilt from spanwise sections read from an STL model of the folded Suzanne
(211 mm long, 140 mm wide). Each section gives the leading-edge position, chord, height of
the leading edge and local twist. The upward fold of the wingtips appears as the height and
negative twist of the outer sections. The keel is not included.

The airplane used in the experiment was 194 mm long and 133 mm wide, so the sections are
scaled in the x direction (length) and in the y and z directions (width).
"""
import aerosandbox as asb

# (y, x_LE, chord, z_LE, twist) in mm and degrees, read from the STL model
SECTIONS_STL = [
    (0.0, 15.4, 183.9, 0.00, 0.0),
    (30.0, 59.0, 147.0, 0.00, 0.0),
    (40.0, 75.8, 132.3, 0.10, -0.8),
    (50.0, 90.9, 119.8, 0.15, -2.8),
    (60.0, 107.6, 66.5, 2.70, -3.1),
    (69.0, 122.6, 13.0, 4.60, -3.1),
]
STL_LENGTH_MM = 210.714
STL_WIDTH_MM = 140.493

MASS_KG = 4.00e-3


def make_wing(length_mm=194.0, width_mm=133.0):
    sx = length_mm / STL_LENGTH_MM
    sy = width_mm / STL_WIDTH_MM
    airfoil = asb.Airfoil("naca0002")  # thin plate of paper
    xsecs = [
        asb.WingXSec(xyz_le=[x * sx / 1e3, y * sy / 1e3, z * sy / 1e3],
                     chord=c * sx / 1e3, twist=tw, airfoil=airfoil)
        for y, x, c, z, tw in SECTIONS_STL
    ]
    return asb.Wing(name="Suzanne wing", symmetric=True, xsecs=xsecs)


def make_airplane(x_cg_m, wing=None):
    """Airplane whose moment reference point is the center of gravity at x_cg_m from the nose."""
    wing = wing or make_wing()
    return asb.Airplane(name="Suzanne", xyz_ref=[x_cg_m, 0, 0], wings=[wing],
                        s_ref=wing.area(), c_ref=wing.mean_aerodynamic_chord(), b_ref=wing.span())


if __name__ == "__main__":
    w = make_wing()
    print(f"wing area: {w.area() * 1e4:.1f} cm^2")
    print(f"mean aerodynamic chord: {w.mean_aerodynamic_chord() * 1e3:.1f} mm")
    print(f"span: {w.span() * 1e3:.1f} mm")
