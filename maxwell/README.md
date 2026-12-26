# Ansys Maxwell field-model work package

## Purpose

Use Maxwell's Electrostatic solver to calculate the electric potential and
field map for a liquid-xenon time projection chamber (TPC). The field map can
then be supplied to a detector-response simulation. Maxwell does not replace
the paper's relic-density, nuclear-response, recoil-rate, or likelihood code.

## Current status

The active Ansys Electronics Desktop window is Maxwell 3D Design, Ansys 2024
R1. The generated STEP file is in `maxwell/LZ_TPC_WS2024_simplified.step`.
Its STEP entity references and file framing were checked. It has not yet been
imported into Maxwell, so CAD-kernel import and solver validation remain open.

## Model selection

- Do not use an `Electronics Desktop Mechanical` design for the electric-field
  map. That design type provides modal, thermal, and structural analyses.
- Create a `Maxwell 3D` design and set its solver type to `Electrostatic` for
  the field map. Select the field solver before building geometry, since
  changing solver type later invalidates setups and removes solutions.
- Start with a 2D axisymmetric Electrostatic design only if the chosen geometry
  and electrode potentials are rotationally symmetric.
- Use a 3D Electrostatic design for field-cage rings, supports, nonuniform
  electrode segmentation, or other azimuthal structure that affects the field.
- Assign actual electrode potentials and dielectric properties from the chosen
  LZ detector configuration. Do not infer them from the recoil spectrum.

## Maxwell workflow

1. Insert a Maxwell 2D or 3D design and select the Electrostatic solution type.
2. Build or import the detector cross-section/solid geometry, including the
   active liquid xenon, gas region if modeled, electrodes, field cage, and
   surrounding dielectric/insulation.
3. Assign material permittivities and conductor properties from traceable
   detector documentation.
4. Assign voltage boundaries to electrodes, ground/reference boundaries, and
   appropriate outer/open boundaries. Record the source of every voltage.
5. Add local mesh refinement at electrode edges, grid wires, liquid-gas
   interfaces, and narrow gaps.
6. Solve adaptively. Repeat with tighter mesh settings and compare the field
   values in the active volume and peak field near critical boundaries.
7. Export coordinates and electric-field components to CSV or a field-map
   format accepted by the downstream detector simulation.
8. Keep the exported field map, Maxwell project, solver version, material
   sources, and mesh/convergence report under version control or alongside the
   reproduction artifacts.

## Inputs required before a physical model can be built

See `inputs_template.csv`. In particular, the model needs detector dimensions,
electrode layout, applied voltages, dielectric properties at operating
conditions, and a decision about symmetry. The paper PDF does not specify these
engineering inputs.

## Boundaries of this work package

The paper takes the detector efficiency as an input. A Maxwell field solution
can support a more detailed detector-response study, but it does not by itself
produce the LZ 96-bin S1/log(S2) templates, nuclear recoil yields, or the
Feldman-Cousins acceptance test. Those still require detector-response data or
a validated downstream simulation.

