# SPDX-License-Identifier: MIT
import json, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from autodesk_mcp.tools import TOOLS, call_tool
from autodesk_mcp.server import handle
from autodesk_mcp.core import PRODUCTS

class CatalogTests(unittest.TestCase):
    def test_tool_count(self): self.assertGreaterEqual(len(TOOLS), 28)
    def test_products_cover_line(self):
        for k in ["autocad","revit","fusion","civil3d","inventor","navisworks","acc","maya","max","arnold","shotgrid"]:
            self.assertIn(k, PRODUCTS)
    def test_list_products(self): self.assertEqual(call_tool("list_products")["count"], len(PRODUCTS))
    def test_product_info(self): self.assertEqual(call_tool("product_info",{"product":"revit"})["name"],"Revit")
    def test_route_bangla(self):
        r=call_tool("route_command",{"text":"mati kata earthwork hisab"}); self.assertEqual(r["product"],"civil3d")
    def test_route_render(self):
        self.assertEqual(call_tool("route_command",{"text":"arnold render settings"})["product"],"arnold")
    def test_route_fallback(self):
        self.assertEqual(call_tool("route_command",{"text":"hello"})["confidence"],"fallback")
    def test_unknown_tool(self):
        with self.assertRaises(ValueError): call_tool("nope")

class AutoCADTests(unittest.TestCase):
    def test_floor_plan_area(self):
        r=call_tool("autocad_floor_plan",{"width_ft":36,"depth_ft":50}); self.assertEqual(r["area_sqft"],1800)
    def test_floor_plan_dxf(self):
        r=call_tool("autocad_floor_plan",{}); self.assertIn("AC1009",r["dxf"]); self.assertIn("EOF",r["dxf"])
    def test_floor_plan_svg(self): self.assertIn("<svg",call_tool("autocad_floor_plan",{})["svg"])
    def test_floor_plan_rooms(self):
        r=call_tool("autocad_floor_plan",{"bedrooms":3,"baths":2}); self.assertEqual(len(r["rooms"]),7)
    def test_floor_plan_bad(self):
        with self.assertRaises(ValueError): call_tool("autocad_floor_plan",{"width_ft":0})
    def test_plot_katha(self):
        r=call_tool("autocad_plot_layout",{"katha":5}); self.assertEqual(r["area_sqft"],3600)
    def test_plot_coverage(self):
        r=call_tool("autocad_plot_layout",{}); self.assertLess(r["coverage_pct"],100)

class RevitTests(unittest.TestCase):
    def test_schedule_csv(self):
        r=call_tool("revit_schedule",{"category":"window","count":4}); self.assertIn("W1",r["csv"]); self.assertEqual(r["total"],4)
    def test_schedule_bad(self):
        with self.assertRaises(ValueError): call_tool("revit_schedule",{"category":"roof"})
    def test_family_params(self):
        r=call_tool("revit_family_params",{}); self.assertEqual(r["parameters"][0]["value"],900)
    def test_ifc_json(self):
        r=call_tool("revit_ifc_json",{}); self.assertEqual(r["element_count"],3)
    def test_takeoff(self):
        r=call_tool("quantity_takeoff",{"floor_area_sqft":1000,"floors":3}); self.assertEqual(r["total_sqft"],3000)
    def test_boq(self): self.assertIn("sl",call_tool("boq_export",{})["csv"])

class ManufacturingTests(unittest.TestCase):
    def test_fusion_part_mass(self):
        r=call_tool("fusion_part_spec",{}); self.assertGreater(r["mass_kg"],0)
    def test_fusion_bom_total(self):
        r=call_tool("fusion_bom",{}); self.assertAlmostEqual(r["total_mass_kg"],3.76,places=2)
    def test_cam_speed(self):
        r=call_tool("fusion_cam_summary",{}); self.assertGreater(r["surface_speed_m_min"],200)
    def test_inventor_bom(self): self.assertEqual(call_tool("inventor_bom",{})["product"],"Inventor")

class CivilTests(unittest.TestCase):
    def test_alignment(self):
        r=call_tool("civil_alignment",{}); self.assertGreater(r["curve_length_m"],0)
    def test_profile_grade(self):
        r=call_tool("civil_profile",{}); self.assertEqual(r["grade_pct"],0.5)
    def test_earthwork(self):
        r=call_tool("civil_earthwork",{}); self.assertEqual(r["net_m3"],800.0)
    def test_earthwork_borrow(self):
        r=call_tool("civil_earthwork",{"cut_depth_m":0.1,"fill_depth_m":2}); self.assertEqual(r["balance"],"needs borrow")

class CoordinationTests(unittest.TestCase):
    def test_clash_parse(self):
        r=call_tool("navis_clash_parse",{"report_text":"Clash 1 hard\nClash 2 resolved\nhello"})
        self.assertEqual(r["total_clashes"],2); self.assertEqual(r["active"],1)
    def test_acc_issues(self): self.assertEqual(call_tool("acc_issue_log",{})["open"],1)
    def test_shotgrid(self): self.assertEqual(call_tool("shotgrid_pipeline",{})["done"],1)

class MediaTests(unittest.TestCase):
    def test_scene_maya(self):
        r=call_tool("scene_manifest",{"product":"maya"}); self.assertEqual(r["total_polys"],12500)
    def test_scene_bad(self):
        with self.assertRaises(ValueError): call_tool("scene_manifest",{"product":"blender"})
    def test_arnold(self):
        r=call_tool("arnold_render_settings",{}); self.assertIn("beauty",r["aovs"])
    def test_render_host(self):
        self.assertEqual(call_tool("render_settings",{"product":"max"})["host"],"3ds Max")

class AdvancedTests(unittest.TestCase):
    def test_inspect_dxf(self):
        r=call_tool("inspect_file",{"filename":"plan.dxf","content_head":"AC1009\nLINE\nCIRCLE"})
        self.assertEqual(r["format"],"AutoCAD DXF")
    def test_inspect_ifc(self):
        r=call_tool("inspect_file",{"filename":"m.ifc","content_head":"FILE_SCHEMA(('IFC4')) #1 #2"})
        self.assertEqual(r["schema"],"IFC4")
    def test_inspect_step(self):
        r=call_tool("inspect_file",{"filename":"p.step","content_head":"FILE_SCHEMA(('AP214'))"})
        self.assertIn("AP214",r["schema_line"])
    def test_inspect_unknown(self):
        self.assertEqual(call_tool("inspect_file",{"filename":"x.xyz"})["format"],"Unknown")
    def test_template(self):
        r=call_tool("project_template",{"product":"maya"}); self.assertTrue(any("scenes" in f for f in r["folders"]))
    def test_script_autolisp(self):
        self.assertIn("defun",call_tool("script_generate",{"language":"autolisp"})["script"])
    def test_script_mel(self):
        self.assertIn("polyCube",call_tool("script_generate",{"language":"mel"})["script"])
    def test_script_bad(self):
        with self.assertRaises(ValueError): call_tool("script_generate",{"language":"cobol"})
    def test_unit_katha(self):
        self.assertEqual(call_tool("unit_convert",{"value":1,"from_unit":"katha","to_unit":"sqft"})["result"],720.0)
    def test_unit_ft_m(self):
        self.assertAlmostEqual(call_tool("unit_convert",{"value":10,"from_unit":"ft","to_unit":"m"})["result"],3.048,places=3)
    def test_unit_bad(self):
        with self.assertRaises(ValueError): call_tool("unit_convert",{"value":1,"from_unit":"ft","to_unit":"kg"})
    def test_material(self):
        self.assertEqual(call_tool("material_library",{"name":"rebar"})["density_kg_m3"],7850)
    def test_material_all(self): self.assertGreaterEqual(call_tool("material_library",{})["count"],10)
    def test_rebar(self):
        r=call_tool("rebar_weight",{"diameter_mm":16,"length_m":12}); self.assertAlmostEqual(r["total_kg"],18.96,places=1)

class ServerTests(unittest.TestCase):
    def test_initialize(self):
        r=handle({"jsonrpc":"2.0","id":1,"method":"initialize","params":{}})
        self.assertEqual(r["result"]["serverInfo"]["name"],"autodesk-mcp")
    def test_tools_list(self):
        r=handle({"jsonrpc":"2.0","id":2,"method":"tools/list"})
        self.assertGreaterEqual(len(r["result"]["tools"]),28)
    def test_tools_call(self):
        r=handle({"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"list_products","arguments":{}}})
        self.assertFalse(r["result"]["isError"])
        json.loads(r["result"]["content"][0]["text"])
    def test_tools_call_error(self):
        r=handle({"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"unit_convert","arguments":{"value":1,"from_unit":"ft","to_unit":"kg"}}})
        self.assertTrue(r["result"]["isError"])
    def test_ping(self): self.assertEqual(handle({"jsonrpc":"2.0","id":5,"method":"ping"})["result"],{})
    def test_unknown_method(self):
        self.assertEqual(handle({"jsonrpc":"2.0","id":6,"method":"nope"})["error"]["code"],-32601)
    def test_notification_none(self):
        self.assertIsNone(handle({"jsonrpc":"2.0","method":"notifications/initialized"}))

if __name__ == "__main__":
    unittest.main()
