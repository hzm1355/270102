# Maxwell 3D electrostatic model specification

## Design type

The attached Maxwell 3D design is the correct application. Its current
solution type is Magnetostatic. Change it before drawing:

`Maxwell 3D design -> right-click -> Solution Type -> Electrostatic`

The field model solves

`div(epsilon * grad(V)) = 0`, with `E = -grad(V)`

in each dielectric region, subject to electrode voltages and outer boundary
conditions.

## Candidate physical configuration

The LZ event is dated June 16, 2023. Use the WS2024 operating configuration as
the initial candidate because that run spans the event date. Confirm the exact
conditions used by the high-energy-event analysis before treating this as the
final detector configuration. The local theory paper does not specify the
electrode operating point.

Published LZ detector dimensions and WS2024 parameters used for this candidate
are:

| Quantity | Value | Model role |
|---|---:|---|
| TPC diameter | 1.5 m | Cylindrical outer radius 0.75 m |
| Cathode-to-gate drift length | 1.456 m | Liquid xenon drift region |
| Cathode voltage, WS2024 | -18 kV | Lower drift boundary |
| Gate voltage, WS2024 | -4 kV | Upper drift boundary |
| Anode voltage, WS2024 | +3.5 kV | Extraction-region boundary |
| Nominal drift field | 97 V/cm | Validate central drift field |
| Gate-to-anode spacing | 13 mm | Extraction-region geometry |
| Liquid level | 5 mm above gate | LXe/GXe interface position |

The cathode-gate voltage difference divided by the drift length gives
approximately 96.2 V/cm for ideal parallel plates, consistent with the
published nominal 97 V/cm. A full model should include the field-shaping rings
and electrode meshes to reproduce field nonuniformity.

## First Maxwell model

An initial geometry file is available at
`LZ_TPC_WS2024_simplified.step`. It contains faceted dielectric volumes for
the liquid and gas, plus separate zero-thickness cathode, gate, and anode
surfaces. `step_body_assignments.csv` maps the imported object names to the
starting material and voltage assignments.

The gate and anode are homogenized planar surfaces. This allows a first bulk
field setup without pretending that the wire meshes are solid disks. Use a
full 3D design as selected in the screenshot. The field cage and actual woven
wire geometry are not included because their verified dimensions and voltage
divider settings are still missing.

This model is for a first bulk-field import test. It does not resolve the field
cage or local enhancement at individual woven wires. A separate detailed model
using actual wire diameters, pitches, and mesh geometry is needed for local
peak fields or grid transparency studies.

## Materials and boundary conditions

- Assign liquid xenon below the liquid level and xenon gas above it.
- Use dielectric properties at the detector operating temperature and pressure.
- Assign conductor material to the four wire grids and field-shaping rings.
- Apply the WS2024 cathode, gate, and anode potentials above as the initial
  candidate configuration.
- Add actual field-cage divider voltages from detector documentation. Do not
  assume a linear divider unless verified.
- Add the cathode-to-bottom and top-boundary structures if they affect the
  modeled field region.
- Set outer dielectric and open/reference boundaries from the physical
  cryostat/field-cage geometry, rather than grounding an arbitrary box close to
  the active volume.

## Solve and validate

1. Set geometry units to millimeters.
2. Create the active liquid region, gas region, electrodes, field-shaping
   rings, support/insulator regions, and surrounding dielectric domains.
3. Verify that conductor faces meet the intended dielectric regions without
   unintended gaps or overlaps.
4. Refine the mesh near the liquid-gas interface, electrode edges, ring gaps,
   and wire grids if explicitly modeled.
5. Create an Electrostatic setup with adaptive refinement.
6. Compare the central drift field to 97 V/cm and compare the spatial spread
   over the fiducial region with the published field-uniformity result for the
   exact run configuration.
7. Repeat with tighter mesh settings. Record changes to center field, volume
   average, RMS spread, and peak field.
8. Plot potential and electric-field magnitude, then export a regular field
   map with `x,y,z,Ex,Ey,Ez,V` and explicit units.

## Inputs still required

Before claiming a close LZ reproduction, obtain the exact high-energy analysis
run configuration, detailed electrode and field-cage geometry, field-cage
resistor-divider voltages, xenon dielectric data at operating conditions, and
the source CAD/mesh dimensions. The physics paper's PDF does not contain these
engineering inputs.

## Connection to the dark-matter paper

Maxwell calculates the detector's electrostatic field. The paper's dark-matter
relic abundance, scattering cross section, xenon nuclear response, detector
efficiency, and LZ likelihood remain separate calculations. A Maxwell field
map can feed a detector-response simulation, but does not by itself produce the
paper's 96-bin response templates or its 61 accepted parameter points.

