"""Generate a faceted STEP solid/surface model for Maxwell 3D.

The geometry is a simplified WS2024-scale TPC model. It does not contain the
field-cage rings or actual woven grid wires because those detailed dimensions
and divider voltages are not present in the source paper.
"""

from __future__ import annotations

import math
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "maxwell" / "LZ_TPC_WS2024_simplified.step"
N = 128
RADIUS_MM = 750.0
DRIFT_END_MM = 1456.0
LIQUID_LEVEL_MM = 1461.0
ANODE_MM = 1469.0
GAS_TOP_MM = 1500.0

entities: list[str] = []


def add(entity: str) -> int:
    entities.append(entity)
    return len(entities)


def fmt(value: float) -> str:
    if abs(value) < 5e-15:
        value = 0.0
    return f"{value:.12g}"


def point(x: float, y: float, z: float) -> int:
    return add(f"CARTESIAN_POINT('',({fmt(x)},{fmt(y)},{fmt(z)}))")


def direction(x: float, y: float, z: float) -> int:
    norm = math.sqrt(x * x + y * y + z * z)
    return add(f"DIRECTION('',({fmt(x/norm)},{fmt(y/norm)},{fmt(z/norm)}))")


def plane_for(poly: list[tuple[float, float, float]]) -> int:
    p0, p1, p2 = poly[:3]
    ax, ay, az = (p1[i] - p0[i] for i in range(3))
    bx, by, bz = (p2[i] - p0[i] for i in range(3))
    nx, ny, nz = ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx
    origin = point(*p0)
    zaxis = direction(nx, ny, nz)
    xaxis = direction(ax, ay, az)
    placement = add(f"AXIS2_PLACEMENT_3D('',#{origin},#{zaxis},#{xaxis})")
    return add(f"PLANE('',#{placement})")


def face(poly: list[tuple[float, float, float]], name: str = "") -> int:
    coords = ",".join(f"#{point(*p)}" for p in poly)
    loop = add(f"POLY_LOOP('{name}',({coords}))")
    bound = add(f"FACE_OUTER_BOUND('',#{loop},.T.)")
    surface = plane_for(poly)
    return add(f"FACE_SURFACE('{name}',(#{bound}),#{surface},.T.)")


def cylinder_faces(radius: float, z0: float, z1: float, label: str) -> list[int]:
    angles = [2.0 * math.pi * k / N for k in range(N)]
    lower = [(radius * math.cos(a), radius * math.sin(a), z0) for a in angles]
    upper = [(radius * math.cos(a), radius * math.sin(a), z1) for a in angles]
    result: list[int] = []
    result.append(face(list(reversed(lower)), label + "_bottom"))
    result.append(face(upper, label + "_top"))
    for k in range(N):
        j = (k + 1) % N
        result.append(face([lower[k], lower[j], upper[j], upper[k]], label + "_side"))
    return result


def annular_prism_faces(
    r_outer: float, r_inner: float, z0: float, z1: float, label: str
) -> list[int]:
    angles = [2.0 * math.pi * k / N for k in range(N)]
    outer0 = [(r_outer * math.cos(a), r_outer * math.sin(a), z0) for a in angles]
    outer1 = [(r_outer * math.cos(a), r_outer * math.sin(a), z1) for a in angles]
    inner0 = [(r_inner * math.cos(a), r_inner * math.sin(a), z0) for a in angles]
    inner1 = [(r_inner * math.cos(a), r_inner * math.sin(a), z1) for a in angles]
    result: list[int] = []
    for k in range(N):
        j = (k + 1) % N
        # Outer wall points outward.
        result.append(face([outer0[k], outer0[j], outer1[j], outer1[k]], label + "_outer"))
        # Inner wall points toward the bore.
        result.append(face([inner0[j], inner0[k], inner1[k], inner1[j]], label + "_inner"))
        # Top and bottom annular facets.
        result.append(face([outer1[k], outer1[j], inner1[j], inner1[k]], label + "_top"))
        result.append(face([inner0[k], inner0[j], outer0[j], outer0[k]], label + "_bottom"))
    return result


def solid_brep(label: str, face_ids: list[int]) -> int:
    shell = add(f"CLOSED_SHELL('{label}_shell',({','.join('#'+str(i) for i in face_ids)}))")
    return add(f"FACETED_BREP('{label}',#{shell})")


def sheet_disk(label: str, z: float, radius: float) -> int:
    pts = [(radius * math.cos(2 * math.pi * k / N),
            radius * math.sin(2 * math.pi * k / N), z) for k in range(N)]
    f = face(pts, label)
    shell = add(f"OPEN_SHELL('{label}_shell',(#{f}))")
    return add(f"SHELL_BASED_SURFACE_MODEL('{label}',(#{shell}))")


def build() -> None:
    bodies: list[int] = []
    bodies.append(solid_brep("LXe_Drift_Volume", cylinder_faces(
        RADIUS_MM, 0.0, DRIFT_END_MM, "LXe_Drift")))
    bodies.append(solid_brep("LXe_Above_Gate_Volume", cylinder_faces(
        RADIUS_MM, DRIFT_END_MM, LIQUID_LEVEL_MM, "LXe_Above_Gate")))
    bodies.append(solid_brep("GXe_Volume", cylinder_faces(
        RADIUS_MM, LIQUID_LEVEL_MM, GAS_TOP_MM, "GXe")))

    # Zero-thickness sheet surfaces are intentional so the gate is not modeled
    # as a solid disk that would suppress the extraction field.
    bodies.append(sheet_disk("Cathode_Surface_z0mm", 0.0, RADIUS_MM))
    bodies.append(sheet_disk("Gate_Surface_z1456mm", DRIFT_END_MM, RADIUS_MM))
    bodies.append(sheet_disk("Anode_Surface_z1469mm", ANODE_MM, RADIUS_MM))

    # Add product and representation context after the geometry entities.
    app_context = add("APPLICATION_CONTEXT('automotive design')")
    add(f"APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,#{app_context})")
    product_context = add(f"PRODUCT_CONTEXT('',#{app_context},'mechanical')")
    product = add(f"PRODUCT('LZ_TPC_WS2024_Simplified','LZ TPC WS2024 simplified field geometry','', (#{product_context}))")
    formation = add(f"PRODUCT_DEFINITION_FORMATION_WITH_SPECIFIED_SOURCE('1','',#{product},.NOT_KNOWN.)")
    definition_context = add(f"PRODUCT_DEFINITION_CONTEXT('part definition',#{app_context},'design')")
    definition = add(f"PRODUCT_DEFINITION('design','',#{formation},#{definition_context})")
    shape = add(f"PRODUCT_DEFINITION_SHAPE('','',#{definition})")
    length_unit = add("(LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.))")
    angle_unit = add("(NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.))")
    solid_angle_unit = add("(NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT())")
    uncertainty = add(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(0.01),#{length_unit},'distance_accuracy_value','maximum model uncertainty')")
    context = add(
        f"(GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNIT_ASSIGNED_CONTEXT((#{length_unit},#{angle_unit},#{solid_angle_unit})) REPRESENTATION_CONTEXT('LZ TPC model','millimeter units'))"
    )
    rep = add(f"SHAPE_REPRESENTATION('LZ TPC simplified field geometry',({','.join('#'+str(i) for i in bodies)}),#{context})")
    add(f"SHAPE_DEFINITION_REPRESENTATION(#{shape},#{rep})")
    add(f"PRODUCT_RELATED_PRODUCT_CATEGORY('part','', (#{product}))")

    header = """ISO-10303-21;
HEADER;
FILE_DESCRIPTION(('Simplified LZ-scale liquid xenon TPC electrostatic geometry; faceted solids and voltage sheet surfaces'),'2;1');
FILE_NAME('LZ_TPC_WS2024_simplified.step','2026-12-26T00:00:00',('OpenAI Codex'),('OpenAI'),'Python standard-library STEP generator','','');
FILE_SCHEMA(('AUTOMOTIVE_DESIGN'));
ENDSEC;
DATA;
"""
    data = "\n".join(f"#{i}={e};" for i, e in enumerate(entities, 1))
    OUT.write_text(header + data + "\nENDSEC;\nEND-ISO-10303-21;\n", encoding="ascii")
    print(f"Wrote {OUT} ({OUT.stat().st_size:,} bytes)")
    print(f"faceted solids: {sum('FACETED_BREP(' in e for e in entities)}")
    print(f"surface models: {sum('SHELL_BASED_SURFACE_MODEL(' in e for e in entities)}")
    print(f"STEP entities: {len(entities)}")


if __name__ == "__main__":
    build()

