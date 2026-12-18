# Research — Autodesk MCP landscape (Dec 2026)

## Official Autodesk MCP servers
Autodesk now documents official MCP servers (help.autodesk.com/view/ADSKMCP): AutoCAD+Civil 3D (local, tech preview, Autodesk Assistant client), Revit (local tech preview, Revit 2027.2+), Fusion (local GA + Fusion Data/Compute cloud), Inventor (public beta 2027.2+), Alias, VRED, Product Help (remote docs). Sources:
- https://help.autodesk.com/view/ADSKMCP/ENU/
- https://techdrawai.com/blog/autodesk-mcp (10 servers compared, 1 Dec 2026)
- https://oceanear.engineering/en/mcp-for-cad/ (17 CAD systems, 17 Nov 2026)
- https://tresca.app/guides/autodesk-mcp-servers/
- https://borisinventor.com/our-blog/tpost/does-autodesk-have-an-mcp?amp=true

## Gap this repo fills
Official servers need the licensed desktop app running (mostly Windows, newest versions) or Autodesk cloud sign-in, and each covers one product. There is no single zero-dependency, offline, cross-product MCP that generates interchange artifacts (DXF, schedules, BOM, BOQ, scripts) for the whole line — especially with Bangladesh units (katha/decimal), Bangla command routing, and concept estimates. That is this repo. It complements, not replaces, official servers: generate here, import/open in the real product.

## Product line covered
AEC: AutoCAD (+Architecture/Electrical/Mechanical/Plant 3D), Revit, Civil 3D, Navisworks, ACC/BIM 360, InfraWorks, Advance Steel. Manufacturing: Fusion, Inventor, Vault. M&E: Maya, 3ds Max, Arnold, ShotGrid/Flow Production Tracking. Design: Alias, VRED. Education: Tinkercad. (Autodesk product list, styleguide.autodesk.com; autodesk.com/products.)

## Honest limits
No live COM/API control, no DWG/RVT binary writing, no APS cloud calls without user keys. DXF is R12 ASCII; IFC output is a simplified JSON preview; estimates are rule-of-thumb.
