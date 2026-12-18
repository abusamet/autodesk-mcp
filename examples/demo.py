"""Demo: route a Bangla command and generate artifacts."""
import sys; sys.path.insert(0,"src")
from autodesk_mcp.tools import call_tool
print(call_tool("route_command",{"text":"3 katha plot e 2 bed room floor plan"}))
plan=call_tool("autocad_floor_plan",{"bedrooms":2,"baths":2})
print(plan["area_sqft"],"sqft",plan["area_katha"],"katha",len(plan["rooms"]),"rooms")
print(call_tool("civil_earthwork",{}))
print(call_tool("quantity_takeoff",{"floor_area_sqft":1500,"floors":2})["csv"])
