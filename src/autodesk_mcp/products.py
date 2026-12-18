# SPDX-License-Identifier: MIT
"""Product tool implementations. Author: Abu Samet Ibna Haque.
All outputs are interchange artifacts (DXF/CSV/JSON/scripts) generated
offline — no live Autodesk application or API key is required or claimed."""
from __future__ import annotations
import csv, io, json, math
from .core import PRODUCTS, MATERIALS, unit_convert, rebar_weight

def _csv(rows: list[dict]) -> str:
    if not rows: return ""
    buf = io.StringIO(); w = csv.DictWriter(buf, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows); return buf.getvalue()

# ---------- AutoCAD ----------
def _dxf(entities: list[tuple]) -> str:
    out = ["0","SECTION","2","HEADER","9","$ACADVER","1","AC1009","0","ENDSEC",
           "0","SECTION","2","ENTITIES"]
    for e in entities:
        kind = e[0]
        if kind == "LINE":
            _,layer,x1,y1,x2,y2 = e
            out += ["0","LINE","8",layer,"10",str(x1),"20",str(y1),"11",str(x2),"21",str(y2)]
        elif kind == "TEXT":
            _,layer,x,y,h,text = e
            out += ["0","TEXT","8",layer,"10",str(x),"20",str(y),"40",str(h),"1",text]
        elif kind == "CIRCLE":
            _,layer,x,y,r = e
            out += ["0","CIRCLE","8",layer,"10",str(x),"20",str(y),"40",str(r)]
    out += ["0","ENDSEC","0","EOF"]
    return "\n".join(out) + "\n"

def _rect(ents, layer, x, y, w, h):
    pts = [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
    for i in range(4):
        a,b = pts[i], pts[(i+1)%4]
        ents.append(("LINE",layer,a[0],a[1],b[0],b[1]))

def autocad_floor_plan(width_ft=36, depth_ft=50, bedrooms=2, baths=2) -> dict:
    if width_ft <= 0 or depth_ft <= 0: raise ValueError("width/depth must be positive")
    ents = []; _rect(ents,"A-WALL",0,0,width_ft,depth_ft)
    rooms = [("Living",0,0,width_ft*0.55,depth_ft*0.4),("Kitchen",width_ft*0.55,0,width_ft*0.45,depth_ft*0.3)]
    y = depth_ft*0.4; rh = (depth_ft-y)/max(bedrooms,1)
    for i in range(bedrooms):
        rooms.append((f"Bed {i+1}",0,y+i*rh,width_ft*0.6,rh))
    for i in range(baths):
        rooms.append((f"Bath {i+1}",width_ft*0.6,y+i*(depth_ft-y)/max(baths,1),width_ft*0.4,(depth_ft-y)/max(baths,1)))
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width_ft*10} {depth_ft*10}">',
           f'<rect width="{width_ft*10}" height="{depth_ft*10}" fill="#0A1F44"/>']
    for name,x,ry,w,h in rooms:
        _rect(ents,"A-WALL-INT",round(x,2),round(ry,2),round(w,2),round(h,2))
        ents.append(("TEXT","A-TEXT",round(x+w/2-2,2),round(ry+h/2,2),1.2,name))
        svg.append(f'<rect x="{x*10}" y="{ry*10}" width="{w*10}" height="{h*10}" fill="none" stroke="#C9A227"/>'
                   f'<text x="{(x+w/2)*10}" y="{(ry+h/2)*10}" fill="#fff" font-size="11" text-anchor="middle">{name}</text>')
    svg.append("</svg>")
    area = width_ft*depth_ft
    return {"product":"AutoCAD","width_ft":width_ft,"depth_ft":depth_ft,"area_sqft":area,
            "area_katha":round(area/720,3),"rooms":[{"name":r[0],"w_ft":round(r[3],2),"h_ft":round(r[4],2)} for r in rooms],
            "dxf":_dxf(ents),"svg":"".join(svg),"note":"Concept plan; verify setbacks/FAR with authority before approval drawing."}

def autocad_plot_layout(katha=3, road_ft=20, setback_ft=3) -> dict:
    area = katha*720; side = math.sqrt(area)
    buildable = max(side-2*setback_ft,0)**2
    ents=[]; _rect(ents,"PLOT",0,0,round(side,2),round(side,2))
    _rect(ents,"SETBACK",setback_ft,setback_ft,round(side-2*setback_ft,2),round(side-2*setback_ft,2))
    ents.append(("TEXT","A-TEXT",2,round(side+2,2),1.5,f"{katha} katha plot, road {road_ft} ft"))
    return {"katha":katha,"area_sqft":area,"side_ft":round(side,2),"road_ft":road_ft,"setback_ft":setback_ft,
            "buildable_sqft":round(buildable,1),"coverage_pct":round(buildable/area*100,1) if area else 0,
            "dxf":_dxf(ents),"note":"Square-plot assumption; actual shape/setback per mouza map + authority rules."}

# ---------- Revit / BIM ----------
def revit_schedule(category="door", count=6) -> dict:
    cats = {"door":("D","900x2100"),"window":("W","1200x1500"),"column":("C","300x300"),"beam":("B","250x450"),"room":("R","-")}
    if category not in cats: raise ValueError(f"category must be one of {sorted(cats)}")
    prefix,size = cats[category]
    rows=[{"mark":f"{prefix}{i+1}","category":category,"type":f"{category.title()} Type {chr(65+i%3)}","size_mm":size,
           "level":"Level 1","count":1} for i in range(count)]
    return {"product":"Revit","category":category,"rows":rows,"csv":_csv(rows),"total":count}

def revit_family_params(family="Door-Single", width_mm=900, height_mm=2100) -> dict:
    params=[{"parameter":"Width","value":width_mm,"unit":"mm","type":"Length"},
            {"parameter":"Height","value":height_mm,"unit":"mm","type":"Length"},
            {"parameter":"Fire Rating","value":"FD30","unit":"-","type":"Text"},
            {"parameter":"Material","value":"Timber","unit":"-","type":"Material"}]
    return {"family":family,"parameters":params,"csv":_csv(params),
            "shared_param_hint":"Export via Manage > Shared Parameters for cross-family schedules."}

def revit_ifc_json(elements=None) -> dict:
    elements = elements or [{"type":"IfcWall","name":"Wall-01","level":"Level 1"},
                            {"type":"IfcDoor","name":"D1","level":"Level 1"},
                            {"type":"IfcSlab","name":"Slab-01","level":"Level 1"}]
    doc={"schema":"IFC4 (simplified JSON preview)","project":"True North Sample",
         "elements":[{"global_id":f"TN-{i+1:04d}",**e} for i,e in enumerate(elements)]}
    return {"ifc_json":doc,"element_count":len(elements),
            "note":"Simplified preview structure, not a certified IFC file; export real IFC from Revit."}

def quantity_takeoff(floor_area_sqft=1500, floors=2, wall_height_ft=10) -> dict:
    total = floor_area_sqft*floors
    concrete_m3 = total*0.045  # rule-of-thumb slab+beam+column per sqft
    rows=[
      {"item":"RCC concrete","qty":round(concrete_m3,2),"unit":"m3","basis":"0.045 m3/sqft rule of thumb"},
      {"item":"Cement","qty":round(concrete_m3*7.5,0),"unit":"bag","basis":"~7.5 bags/m3 M20"},
      {"item":"Rebar","qty":round(total*3.2,0),"unit":"kg","basis":"~3.2 kg/sqft residential frame"},
      {"item":"Brickwork","qty":round(total*0.9,0),"unit":"pcs","basis":"walls+partitions estimate"},
      {"item":"Floor tiles","qty":round(total*1.05,0),"unit":"sqft","basis":"area +5% wastage"},
      {"item":"Paint","qty":round(total*3.5,0),"unit":"sqft","basis":"wall+ceiling approx"},
    ]
    return {"floor_area_sqft":floor_area_sqft,"floors":floors,"total_sqft":total,"items":rows,"csv":_csv(rows),
            "note":"Concept estimate only; final BOQ needs structural drawing + site measurement."}

# ---------- Fusion / Inventor ----------
def fusion_part_spec(name="Bracket", length_mm=120, width_mm=60, thickness_mm=8, material="aluminium") -> dict:
    vol = length_mm*width_mm*thickness_mm/1e9  # m3
    density = MATERIALS.get(material,{}).get("density_kg_m3",2700)
    return {"product":"Fusion","part":name,"dims_mm":[length_mm,width_mm,thickness_mm],"material":material,
            "volume_cm3":round(vol*1e6,2),"mass_kg":round(vol*density,4),
            "sketch":"Rectangle on XY, extrude thickness; fillet corners R3 (suggested)",
            "export":["STEP","STL","F3D"]}

def fusion_bom(parts=None) -> dict:
    parts = parts or [{"part":"Base Plate","qty":1,"material":"steel","mass_kg":2.4},
                      {"part":"Side Wall","qty":2,"material":"aluminium","mass_kg":0.6},
                      {"part":"M6 Bolt","qty":8,"material":"steel","mass_kg":0.02}]
    rows=[{**p,"total_kg":round(p["qty"]*p["mass_kg"],3)} for p in parts]
    return {"bom":rows,"csv":_csv(rows),"total_mass_kg":round(sum(r["total_kg"] for r in rows),3),"line_items":len(rows)}

def fusion_cam_summary(tool_diameter_mm=6, spindle_rpm=12000, feed_mm_min=800, passes=3) -> dict:
    surface_speed = math.pi*tool_diameter_mm*spindle_rpm/1000
    return {"tool_mm":tool_diameter_mm,"spindle_rpm":spindle_rpm,"feed_mm_min":feed_mm_min,"passes":passes,
            "surface_speed_m_min":round(surface_speed,1),
            "operations":["Facing","2D Contour","Drilling","Chamfer"],
            "note":"Verify feeds/speeds against tool vendor data + machine limits before cutting."}

def inventor_bom(parts=None) -> dict:
    result = fusion_bom(parts); result["product"]="Inventor"
    result["note"]="Assembly BOM; map columns to Inventor iProperties (Part Number, Material, Mass)."
    return result

# ---------- Civil 3D ----------
def civil_alignment(length_m=500, curve_radius_m=120, deflection_deg=35) -> dict:
    curve_len = 2*math.pi*curve_radius_m*deflection_deg/360
    tangent = curve_radius_m*math.tan(math.radians(deflection_deg/2))
    return {"length_m":length_m,"radius_m":curve_radius_m,"deflection_deg":deflection_deg,
            "curve_length_m":round(curve_len,2),"tangent_m":round(tangent,2),
            "stations":[f"0+{int(s):03d}" for s in range(0,int(length_m)+1,100)]}

def civil_profile(start_elev_m=10.0, end_elev_m=12.5, length_m=500) -> dict:
    grade = (end_elev_m-start_elev_m)/length_m*100
    pts=[{"station_m":s,"elev_m":round(start_elev_m+(end_elev_m-start_elev_m)*s/length_m,3)}
         for s in range(0,int(length_m)+1,100)]
    return {"grade_pct":round(grade,3),"points":pts}

def civil_earthwork(length_m=100, width_m=10, cut_depth_m=1.2, fill_depth_m=0.4) -> dict:
    cut = length_m*width_m*cut_depth_m; fill = length_m*width_m*fill_depth_m
    return {"cut_m3":round(cut,1),"fill_m3":round(fill,1),"net_m3":round(cut-fill,1),
            "balance":"surplus cut" if cut>fill else "needs borrow",
            "truck_loads_10m3":math.ceil(abs(cut-fill)/10),
            "note":"Prism method; Civil 3D surface-to-surface volume is authoritative."}

# ---------- Navisworks / ACC / ShotGrid ----------
def navis_clash_parse(report_text: str) -> dict:
    lines=[l.strip() for l in report_text.splitlines() if l.strip()]
    clashes=[]
    for l in lines:
        low=l.lower()
        if "clash" in low or "hard" in low or "clearance" in low:
            status = "resolved" if "resolved" in low or "approved" in low else "active"
            clashes.append({"line":l[:160],"status":status})
    active=sum(1 for c in clashes if c["status"]=="active")
    return {"total_clashes":len(clashes),"active":active,"resolved":len(clashes)-active,"clashes":clashes,
            "note":"Paste Navisworks clash report text; counts keyword lines."}

def acc_issue_log(issues=None) -> dict:
    issues = issues or [{"id":"ISS-001","title":"Column rebar mismatch","status":"open","assignee":"Site Engineer","due":"2026-12-25"},
                        {"id":"ISS-002","title":"Tile shade approval","status":"closed","assignee":"Architect","due":"2026-12-20"}]
    rows=[dict(i) for i in issues]
    return {"issues":rows,"csv":_csv(rows),"open":sum(1 for i in rows if i["status"]=="open"),"total":len(rows)}

def shotgrid_pipeline(shots=None) -> dict:
    shots = shots or [{"shot":"SH010","task":"Layout","status":"done","artist":"A"},
                      {"shot":"SH020","task":"Animation","status":"in_progress","artist":"B"},
                      {"shot":"SH030","task":"Lighting","status":"waiting","artist":"C"}]
    return {"shots":shots,"csv":_csv(shots),
            "done":sum(1 for s in shots if s["status"]=="done"),"total":len(shots)}

# ---------- Media: Max/Maya/Arnold ----------
def scene_manifest(product="maya", objects=None) -> dict:
    if product not in ("maya","max"): raise ValueError("product must be maya or max")
    objects = objects or [{"name":"Building","type":"mesh","polys":12500},
                          {"name":"Sun","type":"light","polys":0},
                          {"name":"Camera01","type":"camera","polys":0}]
    return {"product":PRODUCTS[product]["name"],"objects":objects,"csv":_csv(objects),
            "total_polys":sum(o.get("polys",0) for o in objects),
            "naming_hint":"Prefix GEO_/LGT_/CAM_ for pipeline clarity."}

def arnold_render_settings(width=1920, height=1080, samples=6, denoise=True) -> dict:
    return {"renderer":"Arnold","resolution":[width,height],"camera_aa_samples":samples,
            "denoise":denoise,"aovs":["beauty","diffuse","specular","shadow_matte","Z"],
            "output":"EXR 16-bit","note":"Raise AA for final; use adaptive sampling for interiors."}

def render_settings(product="max", width=1920, height=1080) -> dict:
    base = arnold_render_settings(width,height); base["host"]=PRODUCTS.get(product,{}).get("name",product)
    return base

# ---------- Inspectors / templates / scripts ----------
def inspect_file(filename: str, content_head: str = "") -> dict:
    ext = filename.rsplit(".",1)[-1].lower() if "." in filename else ""
    kinds={"dxf":("AutoCAD DXF","text"),"dwg":("AutoCAD DWG","binary"),"rvt":("Revit","binary"),
           "ifc":("IFC BIM","text"),"step":("STEP CAD","text"),"stp":("STEP CAD","text"),
           "stl":("STL mesh","binary/text"),"fbx":("FBX scene","binary"),"ma":("Maya ASCII","text"),
           "max":("3ds Max","binary"),"f3d":("Fusion","binary"),"ipt":("Inventor Part","binary"),
           "nwd":("Navisworks","binary"),"landxml":("LandXML","text"),"usd":("USD scene","text/binary")}
    kind,mode = kinds.get(ext,("Unknown","unknown"))
    info={"filename":filename,"extension":ext,"format":kind,"mode":mode}
    head=content_head or ""
    if ext=="dxf" and head:
        info["entities"]=head.count("\nLINE")+head.count("\nCIRCLE")+head.count("\nTEXT")
        info["acad_version"]="AC1009 (R12)" if "AC1009" in head else "see $ACADVER in header"
    if ext=="ifc" and head:
        info["schema"]="IFC4" if "IFC4" in head else "IFC2X3" if "IFC2X3" in head else "unknown"
        info["entity_lines"]=head.count("#")
    if ext in ("step","stp") and head:
        info["schema_line"]=next((l.strip() for l in head.splitlines() if "FILE_SCHEMA" in l),"")[:120]
    return info

def project_template(product="revit", project_name="True North Tower") -> dict:
    folders={"revit":["01_Models","02_Families","03_Sheets","04_Exports_IFC","05_Schedules"],
             "autocad":["01_DWG","02_Xref","03_Plot_PDF","04_Blocks"],
             "fusion":["01_Parts","02_Assemblies","03_CAM","04_Exports_STEP"],
             "maya":["scenes","sourceimages","cache","images","movies"],
             "max":["scenes","maps","renderoutput","proxies"],
             "civil3d":["01_Survey","02_Alignments","03_Surfaces","04_Plan_Production"]}
    key=product if product in folders else "autocad"
    return {"product":PRODUCTS.get(key,{}).get("name",key),"project":project_name,
            "folders":[f"{project_name}/{f}" for f in folders[key]],
            "naming":"YYYYMMDD_Project_Discipline_v01"}

def script_generate(language="autolisp", task="draw rectangle 36x50") -> dict:
    lang=language.lower()
    scripts={
     "autolisp":'(defun c:TNPLAN ()\n  (command "_.RECTANGLE" "0,0" "36,50")\n  (command "_.TEXT" "2,2" 1.5 0 "True North Plan")\n  (princ)) ; task: '+task,
     "revit_python":'# pyRevit / Revit Python Shell\nfrom Autodesk.Revit.DB import *\ndoc = __revit__.ActiveUIDocument.Document\n# task: '+task+'\nprint(doc.Title)',
     "fusion_python":'# Fusion 360 Python API\nimport adsk.core, adsk.fusion\napp = adsk.core.Application.get()\ndesign = app.activeProduct\n# task: '+task,
     "maxscript":'-- MAXScript\nbox length:50 width:36 height:10 name:"TN_Building" -- task: '+task,
     "mel":'// MEL\npolyCube -w 36 -h 10 -d 50 -n TN_Building; // task: '+task,
     "dynamo":'# Dynamo Python node\nimport clr\n# task: '+task+'\nOUT = "True North"',
     "il_logic":'\' Inventor iLogic (VB.NET)\nMessageBox.Show("True North") \' task: '+task,
    }
    if lang not in scripts: raise ValueError(f"language must be one of {sorted(scripts)}")
    return {"language":lang,"task":task,"script":scripts[lang],
            "note":"Review before running inside the host application."}

def boq_export(items=None) -> dict:
    items = items or quantity_takeoff()["items"]
    rows=[{"sl":i+1,**it} for i,it in enumerate(items)]
    return {"boq":rows,"csv":_csv(rows),"note":"Add rate column with current market rates before tender."}
