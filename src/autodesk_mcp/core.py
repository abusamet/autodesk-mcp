# SPDX-License-Identifier: MIT
"""Core data: product catalog, units, materials. Author: Abu Samet Ibna Haque."""
from __future__ import annotations
import math

PRODUCTS = {
 "autocad": {"name":"AutoCAD","family":"AEC","formats":["DWG","DXF","PDF"],"script":"AutoLISP","use":"2D drafting, floor plans, plot layouts"},
 "revit": {"name":"Revit","family":"AEC/BIM","formats":["RVT","IFC","CSV"],"script":"Revit Python (pyRevit)","use":"BIM modelling, schedules, quantities"},
 "civil3d": {"name":"Civil 3D","family":"AEC/Infrastructure","formats":["DWG","LandXML","IFC"],"script":"AutoLISP/.NET","use":"Alignments, profiles, earthwork"},
 "navisworks": {"name":"Navisworks Manage","family":"AEC/Coordination","formats":["NWD","NWF","IFC"],"script":"Navisworks API","use":"Clash detection, 4D/5D coordination"},
 "acc": {"name":"Autodesk Construction Cloud / BIM 360","family":"AEC/Cloud","formats":["Cloud","CSV","PDF"],"script":"APS API","use":"Issues, RFIs, submittals, docs"},
 "fusion": {"name":"Fusion (Fusion 360)","family":"Manufacturing","formats":["F3D","STEP","STL","DXF"],"script":"Fusion Python API","use":"Parametric parts, assemblies, CAM"},
 "inventor": {"name":"Inventor","family":"Manufacturing","formats":["IPT","IAM","STEP","DWG"],"script":"iLogic (VB.NET)","use":"Mechanical parts/assemblies, BOM"},
 "max": {"name":"3ds Max","family":"Media & Entertainment","formats":["MAX","FBX","OBJ"],"script":"MAXScript","use":"Arch-viz, modelling, animation"},
 "maya": {"name":"Maya","family":"Media & Entertainment","formats":["MA","MB","FBX","USD"],"script":"MEL / Maya Python","use":"Animation, VFX, rigging"},
 "arnold": {"name":"Arnold","family":"Media & Entertainment","formats":["ASS","EXR","USD"],"script":"Arnold Python","use":"Production rendering"},
 "shotgrid": {"name":"ShotGrid (Flow Production Tracking)","family":"Media & Entertainment","formats":["Cloud","CSV"],"script":"ShotGrid Python API","use":"Pipeline tracking, shots, tasks"},
 "alias": {"name":"Alias","family":"Design","formats":["WIRE","STEP","IGES"],"script":"Alias Python","use":"Automotive / industrial surface design"},
 "vred": {"name":"VRED","family":"Design","formats":["VRED","FBX","USD"],"script":"VRED Python","use":"Automotive visualization"},
 "infraworks": {"name":"InfraWorks","family":"AEC/Infrastructure","formats":["SQLITE","FBX","IMX"],"script":"InfraWorks API","use":"Conceptual infrastructure models"},
 "advance_steel": {"name":"Advance Steel","family":"AEC/Steel","formats":["DWG","IFC","NC"],"script":"Advance Steel API","use":"Steel detailing, fabrication"},
 "plant3d": {"name":"AutoCAD Plant 3D","family":"AEC/Plant","formats":["DWG","PCF","IFC"],"script":"AutoLISP/.NET","use":"Piping, P&ID, plant design"},
 "electrical": {"name":"AutoCAD Electrical","family":"AEC/Electrical","formats":["DWG","CSV"],"script":"AutoLISP","use":"Control schematics, panel layout"},
 "mechanical": {"name":"AutoCAD Mechanical","family":"AEC/Mechanical","formats":["DWG","DXF"],"script":"AutoLISP","use":"Mechanical drafting, BOM"},
 "vault": {"name":"Vault","family":"Data Management","formats":["Cloud","CSV"],"script":"Vault API","use":"PDM, version control, BOM"},
 "tinkercad": {"name":"Tinkercad","family":"Education","formats":["STL","OBJ","SVG"],"script":"—","use":"Beginner 3D, circuits, codeblocks"},
}

UNITS_TO_M = {"mm":0.001,"cm":0.01,"m":1.0,"km":1000.0,"inch":0.0254,"in":0.0254,"ft":0.3048,"feet":0.3048,"yd":0.9144}
AREA_TO_SQFT = {"sqft":1.0,"sqm":10.7639,"katha":720.0,"decimal":435.6,"acre":43560.0,"bigha":14400.0,"hectare":107639.0,"shotangsho":435.6}

def unit_convert(value: float, from_unit: str, to_unit: str) -> dict:
    f, t = from_unit.lower(), to_unit.lower()
    if f in UNITS_TO_M and t in UNITS_TO_M:
        result = value * UNITS_TO_M[f] / UNITS_TO_M[t]; kind="length"
    elif f in AREA_TO_SQFT and t in AREA_TO_SQFT:
        result = value * AREA_TO_SQFT[f] / AREA_TO_SQFT[t]; kind="area"
    else:
        raise ValueError(f"Unsupported conversion {from_unit}->{to_unit}. Length: {sorted(UNITS_TO_M)} Area: {sorted(AREA_TO_SQFT)}")
    return {"value":value,"from":from_unit,"to":to_unit,"result":round(result,6),"kind":kind}

MATERIALS = {
 "concrete_m20":{"name":"Concrete M20 (1:1.5:3)","density_kg_m3":2400,"unit":"m3","note":"RCC slabs/beams/columns, estimate only"},
 "brick":{"name":"Burnt clay brick (BD standard)","density_kg_m3":1800,"unit":"pcs","per_m3_wall":500,"note":"~500 bricks per m3 of brickwork incl. mortar"},
 "cement":{"name":"OPC Cement 50kg bag","density_kg_m3":1440,"unit":"bag","note":"1 bag = 0.0347 m3"},
 "sand":{"name":"Sand ( Sylhet / local )","density_kg_m3":1600,"unit":"m3","note":"Fine aggregate"},
 "aggregate":{"name":"Stone chips 20mm","density_kg_m3":1550,"unit":"m3","note":"Coarse aggregate"},
 "rebar":{"name":"MS Rebar Fe-500","density_kg_m3":7850,"unit":"kg","note":"Weight = d^2/162 kg per metre"},
 "steel":{"name":"Structural steel","density_kg_m3":7850,"unit":"kg","note":"Sections/plates"},
 "aluminium":{"name":"Aluminium","density_kg_m3":2700,"unit":"kg","note":"Windows, curtain wall"},
 "glass":{"name":"Float glass","density_kg_m3":2500,"unit":"sqm","note":"5-12mm typical"},
 "timber":{"name":"Timber (teak/segun class)","density_kg_m3":650,"unit":"cft","note":"Doors/furniture"},
 "abs":{"name":"ABS plastic","density_kg_m3":1050,"unit":"kg","note":"3D print / injection"},
 "pla":{"name":"PLA filament","density_kg_m3":1240,"unit":"kg","note":"FDM printing"},
}

def material_library(name: str | None = None) -> dict:
    if name:
        key = name.lower().replace(" ","_").replace("-","_")
        if key not in MATERIALS: raise ValueError(f"Unknown material {name}. Available: {sorted(MATERIALS)}")
        return {"material":key, **MATERIALS[key]}
    return {"materials":MATERIALS,"count":len(MATERIALS)}

def rebar_weight(diameter_mm: float, length_m: float) -> dict:
    kg_per_m = diameter_mm**2/162.0
    return {"diameter_mm":diameter_mm,"length_m":length_m,"kg_per_m":round(kg_per_m,4),"total_kg":round(kg_per_m*length_m,3)}

def route_command(text: str) -> dict:
    """Bangla/English natural-language router to product + tool."""
    t = text.lower()
    rules = [
        (["floor plan","flat plan","2 bed","3 bed","room plan","basha","bari plan","drawing"],"autocad","autocad_floor_plan"),
        (["plot","katha","jomi","land layout"],"autocad","autocad_plot_layout"),
        (["revit","bim","schedule","door schedule","window schedule","family"],"revit","revit_schedule"),
        (["fusion","cam","cnc","toolpath","3d print","part design"],"fusion","fusion_part_spec"),
        (["civil","road","alignment","earthwork","mati kata","profile"],"civil3d","civil_earthwork"),
        (["clash","navisworks","coordination"],"navisworks","navis_clash_parse"),
        (["inventor","assembly bom","machine part"],"inventor","inventor_bom"),
        (["maya","animation","rig"],"maya","scene_manifest"),
        (["3ds max","max scene","arch viz","archviz"],"max","scene_manifest"),
        (["arnold","render"],"arnold","arnold_render_settings"),
        (["shotgrid","shot","pipeline","vfx task"],"shotgrid","shotgrid_pipeline"),
        (["issue","rfi","acc","bim 360","construction cloud"],"acc","acc_issue_log"),
        (["boq","estimate","khoroch","quantity","takeoff"],"revit","quantity_takeoff"),
        (["script","lisp","autolisp","mel","maxscript"],"autocad","script_generate"),
    ]
    for keys, product, tool in rules:
        if any(k in t for k in keys):
            return {"input":text,"product":product,"product_name":PRODUCTS[product]["name"],"suggested_tool":tool,"confidence":"keyword"}
    return {"input":text,"product":"autocad","product_name":"AutoCAD","suggested_tool":"list_products","confidence":"fallback",
            "hint":"No keyword matched; try mentioning product or task (floor plan, clash, render, BOM...)"}
