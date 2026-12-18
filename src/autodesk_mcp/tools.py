# SPDX-License-Identifier: MIT
"""MCP tool registry. Author: Abu Samet Ibna Haque."""
from __future__ import annotations
from .core import PRODUCTS, unit_convert, material_library, rebar_weight, route_command
from . import products as P

def _t(name, desc, fn, props=None):
    return {"name":name,"description":desc,"fn":fn,
            "inputSchema":{"type":"object","properties":props or {}}}

def _s(**kw): return {k:{"type":v} for k,v in kw.items()}

TOOLS = [
 _t("list_products","List all Autodesk products covered with family/formats/script",lambda:{"products":PRODUCTS,"count":len(PRODUCTS)}),
 _t("product_info","Info for one product key (autocad, revit, fusion, civil3d, maya...)",lambda product="autocad": {"key":product,**PRODUCTS[product]},_s(product="string")),
 _t("route_command","Bangla/English command router to product + tool",route_command,_s(text="string")),
 _t("autocad_floor_plan","AutoCAD concept floor plan: rooms, DXF + SVG",P.autocad_floor_plan,_s(width_ft="number",depth_ft="number",bedrooms="integer",baths="integer")),
 _t("autocad_plot_layout","Katha plot layout with setback + DXF",P.autocad_plot_layout,_s(katha="number",road_ft="number",setback_ft="number")),
 _t("revit_schedule","Revit door/window/column/beam/room schedule CSV",P.revit_schedule,_s(category="string",count="integer")),
 _t("revit_family_params","Revit family parameter sheet",P.revit_family_params,_s(family="string",width_mm="number",height_mm="number")),
 _t("revit_ifc_json","Simplified IFC4 JSON preview of BIM elements",P.revit_ifc_json),
 _t("quantity_takeoff","Concept quantity takeoff (concrete/cement/rebar/brick/tiles/paint)",P.quantity_takeoff,_s(floor_area_sqft="number",floors="integer")),
 _t("fusion_part_spec","Fusion parametric part spec with volume/mass",P.fusion_part_spec,_s(name="string",length_mm="number",width_mm="number",thickness_mm="number",material="string")),
 _t("fusion_bom","Fusion assembly BOM CSV + total mass",lambda: P.fusion_bom()),
 _t("fusion_cam_summary","Fusion CAM toolpath/feeds summary",P.fusion_cam_summary,_s(tool_diameter_mm="number",spindle_rpm="number",feed_mm_min="number",passes="integer")),
 _t("inventor_bom","Inventor assembly BOM CSV",lambda: P.inventor_bom()),
 _t("civil_alignment","Civil 3D alignment curve/tangent/stations",P.civil_alignment,_s(length_m="number",curve_radius_m="number",deflection_deg="number")),
 _t("civil_profile","Civil 3D profile grade + elevation points",P.civil_profile,_s(start_elev_m="number",end_elev_m="number",length_m="number")),
 _t("civil_earthwork","Civil 3D earthwork cut/fill balance",P.civil_earthwork,_s(length_m="number",width_m="number",cut_depth_m="number",fill_depth_m="number")),
 _t("navis_clash_parse","Parse Navisworks clash report text",P.navis_clash_parse,_s(report_text="string")),
 _t("acc_issue_log","ACC/BIM 360 issue log CSV",lambda: P.acc_issue_log()),
 _t("shotgrid_pipeline","ShotGrid shot/task pipeline CSV",lambda: P.shotgrid_pipeline()),
 _t("scene_manifest","3ds Max/Maya scene manifest CSV",P.scene_manifest,_s(product="string")),
 _t("arnold_render_settings","Arnold render settings + AOVs",P.arnold_render_settings,_s(width="integer",height="integer",samples="integer",denoise="boolean")),
 _t("render_settings","Host render settings (max/maya + Arnold)",P.render_settings,_s(product="string",width="integer",height="integer")),
 _t("inspect_file","Inspect DXF/IFC/STEP/STL/FBX/MA/RVT etc by extension + header",P.inspect_file,_s(filename="string",content_head="string")),
 _t("project_template","Project folder template per product",P.project_template,_s(product="string",project_name="string")),
 _t("script_generate","Generate AutoLISP/Revit/Fusion/MAXScript/MEL/Dynamo/iLogic script",P.script_generate,_s(language="string",task="string")),
 _t("boq_export","BOQ export CSV from takeoff items",lambda: P.boq_export()),
 _t("unit_convert","Convert length (mm/cm/m/inch/ft) and area (sqft/sqm/katha/decimal/acre)",unit_convert,_s(value="number",from_unit="string",to_unit="string")),
 _t("material_library","Material density/unit library (BD construction + manufacturing)",material_library,_s(name="string")),
 _t("rebar_weight","Rebar weight d^2/162 calculator",rebar_weight,_s(diameter_mm="number",length_m="number")),
]
TOOL_MAP = {t["name"]:t for t in TOOLS}

def call_tool(name: str, arguments: dict | None = None) -> dict:
    if name not in TOOL_MAP: raise ValueError(f"Unknown tool {name}. Available: {sorted(TOOL_MAP)}")
    return TOOL_MAP[name]["fn"](**(arguments or {}))
