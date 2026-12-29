---
name: scientific-figure
description: >-
  Export native engineering figures and results tables from source projects.
  Set consistent scales, units, panel labels and captions in the original workflow.
---

# Scientific Figure Skill

## Role

Follow [the native output rules](../../../layout.md). Use the original project to make and export all figures and tables it supports. Automation may drive the original application. Do not reconstruct the same output in another renderer.

## Design Principles (Nature / IEEE lab standard)

1. **Claim-first** — Each figure answers one engineering question
2. **Consistent visual system** — Same colormap family across a paper series
3. **Calibrated color** — Colorbar min/max stated; symmetric diverging only when justified
4. **Readable at print size** — Set dimensions and resolution in the source application according to the target template or layout.md.
5. **No chartjunk** — No 3D extrusion, no heavy shadows, no default COMSOL rainbow without audit

## Figure Types for Thermal–Fluidics

| Panel | Variable | Recommended display |
|-------|----------|---------------------|
| A | Geometry / mesh | Outline or slice, neutral gray |
| B | Velocity | `spf.U` magnitude on fluid domains only |
| C | Temperature | `T` on fluid or cut plane through solid |
| D | Streamlines / arrows | Seed on inlet; limit density |
| E | Line plots | ΔP, T along centerline |
| F | Validation | Sim vs paper bar/parity plot |

## Colormap Rules

| Field | Recommended | Avoid |
|-------|-------------|-------|
| Temperature | Sequential: Viridis, Inferno, or COMSOL Thermal | Jet/rainbow as default |
| Velocity | Sequential, zero at inlet shade | Full-green saturation |
| Pressure | Diverging if ΔP small relative to mean | Unbounded autoscale hiding gradients |
| Mesh quality | Discrete bands | Continuous rainbow on bad cells |

**Always set manual color range** when comparing cases (same `T_min`, `T_max` across subplots).

## Layout Template (multi-panel)

```text
┌─────────────┬─────────────┐
│  (a) Geom   │  (b) Mesh   │
├─────────────┼─────────────┤
│  (c) |U|    │  (d) T      │
└─────────────┴─────────────┘
```

- Panel labels: **bold lowercase** `(a)`, `(b)` — top-left, 8–10 pt offset
- Shared colorbars where possible; otherwise annotate ranges in caption
- Scale bar or axis labels with units (mm, m/s, K)

## COMSOL Export Workflow

1. Inspect available datasets, plot groups, derived values and tables. Reuse them or create the required native objects in a working copy of the model.
2. Select the correct solution, case, time, domain and units. For fluid velocity select only fluid domains. Configure scales and legends in the model.
3. Export figures directly from the plot group and values from the results table. Retain the `.mph` and the dataset, plot group or table identifiers. Use native export settings for the intended size.
4. Compare the export with the source, including axes, extrema, units and table precision. Assemble intact panels and add captions in the manuscript. Do not trace, repaint or replot them.

## Caption Hierarchy

Use `templates/figure-caption-template.md`:

```text
Figure X. [One-sentence main claim]. (a) ... (b) ... 
Conditions: u_in = ..., q'' = ..., material = ....
Scale bars / color ranges stated.
```

## Anti-Patterns

| PPT style | Lab style |
|-----------|-----------|
| Neon rainbow, no colorbar | Colorbar + units + range |
| Velocity on solid block | Fluid domain mask |
| Screenshot with UI chrome | Direct export of the native view |
| "Pretty" without ΔP number | Panel (e) quantifies claim |

## Agent Behavior

When asked to "make figures":

1. Match each requested item to its source and actual validation status. Geometry and mesh exports can precede the solve.
2. Use native views for CAD and mesh, plot groups for fields and curves, and native tables for derived quantities.
3. If the source cannot be opened, check for existing exports. Report any missing output. Lack of access does not justify drawing a replacement.
4. Apply the exceptions in layout.md only to the item that requires them. Keep the other native exports intact.
5. Draft captions with the relevant conditions and uncertainty. Claim export only for files actually produced.

