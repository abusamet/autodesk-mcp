<p align="center"><img src="assets/banner.svg" alt="Autodesk MCP" width="100%"></p>

<h1 align="center">Autodesk MCP</h1>
<p align="center"><b>One MCP server for the whole Autodesk line — AutoCAD, Revit, Fusion, Civil 3D, Inventor, Navisworks, ACC, Maya, 3ds Max, Arnold, ShotGrid.</b></p>

<p align="center">
<img src="https://img.shields.io/badge/license-MIT-C9A227" alt="License">
<img src="https://img.shields.io/badge/tools-29-0A1F44" alt="Tools">
<img src="https://img.shields.io/badge/tests-57%20passing-0A1F44" alt="Tests">
<img src="https://img.shields.io/badge/python-3.11%2B-0A1F44" alt="Python">
<img src="https://img.shields.io/badge/PRs-welcome-C9A227" alt="PRs Welcome">
</p>

## Why this exists

Autodesk's official MCP servers are excellent but each needs the licensed desktop app running (mostly Windows, newest versions) or a cloud sign-in, and each covers one product. **autodesk-mcp** is the offline companion: zero-dependency, cross-product, and Bangladesh-first (katha/decimal units, Bangla command routing). It generates interchange artifacts — DXF drawings, BIM schedules, BOM/BOQ CSVs, clash/issue logs, render settings, and host scripts (AutoLISP, Revit Python, Fusion Python, MAXScript, MEL) — that you import into the real product.

## Key features

- **29 MCP tools, 20 products** — AEC, manufacturing, media & entertainment, design
- **Bangla/English router** — `"3 katha plot e 2 bed room floor plan"` → AutoCAD floor plan; `"mati kata earthwork"` → Civil 3D
- **AutoCAD** — concept floor plan (DXF + SVG), katha plot layout with setbacks
- **Revit/BIM** — door/window/column schedules, family parameters, IFC-JSON preview, quantity takeoff, BOQ export
- **Fusion/Inventor** — parametric part spec with mass, assembly BOM, CAM feeds summary
- **Civil 3D** — alignment curve math, profile grade, earthwork cut/fill balance
- **Coordination** — Navisworks clash-report parser, ACC/BIM 360 issue log
- **M&E** — Maya/3ds Max scene manifest, Arnold render settings + AOVs, ShotGrid pipeline
- **Advanced** — unit converter (ft/m/katha/decimal/acre), material library, rebar calculator, file inspectors (DXF/IFC/STEP/STL/FBX/MA/RVT…), project templates, 7 script generators

<p align="center"><img src="assets/architecture.svg" alt="Architecture" width="100%"></p>

## Quick start

```bash
git clone https://github.com/abusamet/autodesk-mcp.git
cd autodesk-mcp
PYTHONPATH=src python3 examples/demo.py
PYTHONPATH=src python3 -m autodesk_mcp.cli --list
PYTHONPATH=src python3 -m autodesk_mcp.cli --call autocad_plot_layout --args '{"katha": 3}'
```

Not on PyPI — install from git as above. Python 3.11+, standard library only.

### MCP client config (Claude Desktop / Cursor)

```json
{
  "mcpServers": {
    "autodesk-mcp": {
      "command": "python3",
      "args": ["-m", "autodesk_mcp"],
      "env": { "PYTHONPATH": "/path/to/autodesk-mcp/src" }
    }
  }
}
```

## Tools

| Area | Tools |
|---|---|
| Catalog | `list_products`, `product_info`, `route_command` |
| AutoCAD | `autocad_floor_plan`, `autocad_plot_layout` |
| Revit/BIM | `revit_schedule`, `revit_family_params`, `revit_ifc_json`, `quantity_takeoff`, `boq_export` |
| Fusion/Inventor | `fusion_part_spec`, `fusion_bom`, `fusion_cam_summary`, `inventor_bom` |
| Civil 3D | `civil_alignment`, `civil_profile`, `civil_earthwork` |
| Coordination | `navis_clash_parse`, `acc_issue_log`, `shotgrid_pipeline` |
| Media | `scene_manifest`, `arnold_render_settings`, `render_settings` |
| Advanced | `inspect_file`, `project_template`, `script_generate`, `unit_convert`, `material_library`, `rebar_weight` |

## Agentic prompts & automation

See [`prompts/system_agent.md`](prompts/system_agent.md) and [`prompts/automation_workflow.md`](prompts/automation_workflow.md) — plot-to-plan, BIM package, manufacturing, civil, and M&E pipelines. Research notes: [`docs/research.md`](docs/research.md).

## Honest limitations

- **No live control** of Autodesk apps and no APS cloud calls — outputs are DXF/CSV/JSON/scripts for import. For live sessions use Autodesk's official MCP servers.
- DXF is R12 ASCII; IFC output is a simplified JSON preview, not a certified IFC file.
- Quantities/BOQ/earthwork are concept estimates — verify with structural drawings, survey, and authority rules before construction or tender.
- Generated scripts must be reviewed before running inside host applications.

## Roadmap

- APS (Autodesk Platform Services) adapter with user-supplied keys
- DXF R2000 LWPOLYLINE + dimension entities
- Dynamo graph JSON generator, Advance Steel NC data, Plant 3D line list

## Contributing

PRs welcome — stdlib only, tests required, fictional sample data. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT © 2026 Abu Samet Ibna Haque. Autodesk, AutoCAD, Revit, Fusion, Maya and other product names are trademarks of Autodesk, Inc. This is an independent open-source project, not affiliated with or endorsed by Autodesk.
